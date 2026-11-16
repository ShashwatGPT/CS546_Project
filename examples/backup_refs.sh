#!/bin/bash
# Keep every branch tip the remote has ever had, so a rewritten or deleted branch can be put back.
#
#   bash examples/backup_refs.sh <mirror.git> [<repo url>]     (run it regularly; the first run creates the mirror)
#
# The mirror is a bare repo. Each run fetches every branch of the remote and, for every branch whose tip moved, adds a
# ref refs/snap/<branch>/<UTC time> at the new tip. Snapshot refs are never moved or deleted, so every commit that was
# ever a branch tip (and its whole history) stays in the mirror whatever happens on the remote. A tip that is not a
# descendant of the previous one is a rewritten history: the run prints "REWRITTEN <branch> <old> <new>" and exits 3.
# A branch that vanished prints "DELETED <branch> <last tip>" and exits 3.
#
# If VGC_BACKUP_REMOTE is set (an empty private repo of your own, e.g. git@github.com:<you>/CS546_backup.git), the
# snapshot refs are also pushed there (as refs/snap/*, plain pushes, never forced).
#
# Restore a branch (only on Shashwat's say-so; --force-with-lease only when the remote history was rewritten):
#   git --git-dir=<mirror.git> for-each-ref 'refs/snap/<branch>/*'          the snapshots, oldest first
#   git --git-dir=<mirror.git> push origin refs/snap/<branch>/<time>:refs/heads/<branch>
# No keys or tokens: git uses the credential already on the machine.
set -u
MIRROR=${1:?usage: backup_refs.sh <mirror.git> [<repo url>]}
URL=${2:-git@github.com:ShashwatGPT/CS546_Project.git}
if [ ! -d "$MIRROR" ]; then
  git init -q --bare "$MIRROR" && git --git-dir="$MIRROR" remote add origin "$URL" || exit 1
  git --git-dir="$MIRROR" config gc.auto 0
  git --git-dir="$MIRROR" config remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
fi
G="git --git-dir=$MIRROR"
$G fetch -q --prune origin || { echo "fetch failed"; exit 1; }
stamp=$(date -u +%Y%m%dT%H%M%SZ); status=0
latest() { $G for-each-ref --sort=refname --format='%(objectname)' "refs/snap/$1/" | tail -1; }
for ref in $($G for-each-ref --format='%(refname)' refs/remotes/origin/); do
  branch=${ref#refs/remotes/origin/}; [ "$branch" = HEAD ] && continue
  new=$($G rev-parse "$ref"); old=$(latest "$branch")
  [ "$new" = "$old" ] && continue
  if [ -n "$old" ] && ! $G merge-base --is-ancestor "$old" "$new"; then echo "REWRITTEN $branch $old $new"; status=3; fi
  $G update-ref "refs/snap/$branch/$stamp" "$new" && echo "snapshot $branch $new"
done
for branch in $($G for-each-ref --format='%(refname)' refs/snap/ | sed 's#^refs/snap/##; s#/[^/]*$##' | sort -u); do
  $G show-ref --verify -q "refs/remotes/origin/$branch" && continue
  $G show-ref --verify -q "refs/gone/$branch" && continue
  echo "DELETED $branch $(latest "$branch")"; $G update-ref "refs/gone/$branch" "$(latest "$branch")"; status=3
done
if [ -n "${VGC_BACKUP_REMOTE:-}" ]; then
  $G push -q "$VGC_BACKUP_REMOTE" 'refs/snap/*:refs/snap/*' || { echo "push to the backup remote failed"; status=1; }
fi
exit $status
