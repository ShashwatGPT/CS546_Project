#!/bin/bash
# ICRN lane worker (lanes/README.md). Runs the units the coordinator allotted to this lane in lanes/<lane>/queue.txt, one
# after another, with the Campus Cluster recipes (examples/campuscluster_unit.sh), and commits and pushes each unit's
# files to the lane's own branch. When the queue is empty it waits and looks again, so new allotments start by themselves.
# Needs: this repo on the lane's branch, an Ollama server with the pinned version, models and settings (lanes/README.md,
# "Setup"), python3 >= 3.9, zsh. No keys or tokens anywhere; git uses the credential already stored on the machine.
#
#   VGC_LANE=Atharva_ICRN bash examples/lane_worker.sh        (in tmux; add ONCE=1 to stop when the queue is empty)
set -u
cd "$(dirname "$0")/.."
LANE=${VGC_LANE:?set VGC_LANE to your branch: Atharva_ICRN, Ishwar_ICRN or Anushka_ICRN}
case $LANE in Atharva_ICRN|Ishwar_ICRN|Anushka_ICRN) ;; *) echo "unknown lane $LANE"; exit 1 ;; esac
[ "$(git rev-parse --abbrev-ref HEAD)" = "$LANE" ] || { echo "check out branch $LANE first"; exit 1; }
exec 8> .git/lane_worker.lock; flock -n 8 || { echo "a lane worker is already running in this clone"; exit 1; }
# Git's background maintenance, started by every commit, merge and push, makes the next merge fail now and then on an
# NFS home folder ("fatal: stash failed"; found on Anushka_ICRN, 2026-11-16). Off in this clone only.
git config maintenance.auto false
git config core.checkStat minimal  # NFS can report other owner or inode data for an unchanged file; compare time and size only
git config core.trustctime false
export VGC_SITE=$LANE
smi() { nvidia-smi -L > /dev/null 2>&1 && nvidia-smi "$@" 2>/dev/null; }
export VGC_GPU=${VGC_GPU:-$(smi --query-gpu=name --format=csv,noheader | head -1)}
export VGC_PY=${VGC_PY:-$(command -v python3)}
export VGC_POOL=$(mktemp -d)  # campuscluster_pool.py wants a pool folder; off the cluster it is only a scratch folder
PY=$VGC_PY; D=lanes/$LANE; O=runs_offload/$LANE; mkdir -p $O/logs/units $O/meta
WAIT=${LANE_WAIT:-600}
SELF=$(md5sum examples/lane_worker.sh | cut -d" " -f1)  # a merge can bring a newer worker; the loop then restarts itself

now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
push() {  # only this lane writes its branch, so this is a fast-forward; the fallback is fetch + merge, never a force
  timeout 180 git push -q origin HEAD:$LANE && return 0
  git fetch -q origin && git merge -q --no-edit origin/$LANE && timeout 180 git push -q origin HEAD:$LANE
}
note() {  # <EVENT> <unit or key> [detail]: one line in progress.txt, committed and pushed
  echo "$(now) $*" | tee -a $D/progress.txt
  git add -- $D/progress.txt $D/status.md && git commit -q -m "$LANE: $1 ${2:-}" -- $D/progress.txt $D/status.md
  push || echo "push failed (committed locally; the next push carries it)"
}
merge_once() {  # prints git's message when it fails
  git merge -q --no-edit origin/shashwat_runs 2>&1 && return 0
  git merge --abort 2>/dev/null
  # `git merge` first runs `git stash create`, which fails now and then on an NFS home folder ("fatal: stash failed",
  # Anushka_ICRN, 2026-11-16) although nothing is modified. So: work the merge out without the working tree (stops
  # here on a real conflict), then fast-forward to it, which needs no stash.
  local tree commit
  tree=$(git merge-tree --write-tree HEAD origin/shashwat_runs 2>/dev/null) || { echo "real conflict, or git older than 2.38"; return 1; }
  commit=$(git commit-tree "$tree" -p HEAD -p origin/shashwat_runs -m "Merge remote-tracking branch 'origin/shashwat_runs' into $LANE") || return 1
  git merge -q --ff-only "$commit" 2>&1
}
sync() {  # the coordinator's allotments, instructions and code arrive by merging shashwat_runs
  # Tracked files under runs/ that a run rewrites but a lane never commits (run_meta.json, the summaries) are put back
  # first: left modified, they stop the merge as soon as shashwat_runs changes them.
  git checkout -q -- runs/ 2>/dev/null
  git fetch -q origin || { echo "fetch failed"; return 1; }
  local out try
  for try in 1 2 3; do
    out=$(merge_once) && return 0
    sleep 20
  done
  tail -1 $D/progress.txt | grep -q " BLOCKED merge " \
    || note BLOCKED merge "git merge origin/shashwat_runs failed; nothing was changed: $(echo "$out" | head -c 300 | tr '\n' ' ')"
  return 1
}

results() {  # the unit's result files that exist (not run_meta.json)
  for p in $($PY examples/campuscluster_pool.py $VGC_POOL paths "$1"); do
    case $p in */run_meta.json) ;; *) [ -e "$p" ] && echo "$p" ;; esac
  done
}
run_unit() {  # the recipe; then, as the Campus Cluster rerun units do, rows whose request failed (e.g. Ollama HTTP 500)
  local log=$O/logs/units/$1.log rc attempt  # are dropped and run again, up to twice
  zsh examples/campuscluster_unit.sh "$1" > "$log" 2>&1; rc=$?
  for attempt in 1 2; do
    case $1 in nr_*) ;; *) break ;; esac
    $PY examples/drop_failed_rows.py --keep "token repeat limit reached" $(results "$1") >> "$log" 2>&1 || break
    echo "--- failed rows dropped; rerun $attempt" >> "$log"
    zsh examples/campuscluster_unit.sh "$1" >> "$log" 2>&1; rc=$?
  done
  return $rc
}

grep -q " CHECKIN " $D/progress.txt 2>/dev/null || note CHECKIN "$(hostname -s)" \
  "gpu=[$(smi --query-gpu=name,memory.total,memory.used --format=csv,noheader | tr '\n' ';')] python=$($PY -V 2>&1 | cut -d' ' -f2) zsh=$(command -v zsh >/dev/null && echo yes || echo NO)"
idle=0
while :; do
  # A failed merge only means the queue and code are as of the last good merge: units already in the queue still run.
  sync || [ -n "$($PY examples/lane_tools.py next $LANE)" ] || { sleep $WAIT; continue; }
  [ "$(md5sum examples/lane_worker.sh | cut -d" " -f1)" = "$SELF" ] || { echo "the worker script changed; restarting it"; exec bash examples/lane_worker.sh; }
  unit=$($PY examples/lane_tools.py next $LANE)
  if [ -z "$unit" ]; then
    [ $idle = 0 ] && note IDLE queue "queue finished; waiting for the next allotment"
    idle=1; [ -n "${ONCE:-}" ] && exit 0
    sleep $WAIT; continue
  fi
  idle=0; key=$(echo "$unit" | cut -d_ -f2)
  if ! check=$($PY examples/lane_tools.py preflight "$unit" 2>&1); then
    note BLOCKED "$unit" "$check"; sleep $WAIT; continue
  fi
  if ! grep -q " CALIB $key .*ok" $D/progress.txt; then  # once per model: 50 `none` tasks against the committed rows
    model=$($PY -c "import sys; sys.path.insert(0, '.'); from examples.lane_tools import MODEL; print(MODEL['$key'])")
    if $PY examples/run_baselines.py --model "$model" --conditions none --datasets metatool bfcl --limit 25 \
         --out $O/calibration > $O/logs/calibration_$key.log 2>&1 && result=$($PY examples/lane_tools.py calibrate $LANE $key); then
      git add -- $O/calibration $O/logs/calibration_$key.log && git commit -q -m "$LANE: calibration $key" -- $O/calibration $O/logs/calibration_$key.log
      note CALIB $key "$result ok"
    else
      git add -- $O/logs/calibration_$key.log && git commit -q -m "$LANE: calibration $key failed" -- $O/logs/calibration_$key.log
      note BLOCKED $key "calibration failed (${result:-run error, see $O/logs/calibration_$key.log}); not running units of this model"
      sleep $WAIT; continue
    fi
  fi
  note START "$unit" "$(hostname -s)"
  start=$(date +%s)
  if run_unit "$unit"; then
    $PY examples/lane_tools.py meta $LANE "$unit"
    files=($(results "$unit")); for p in "$O/logs/units/$unit.log" "$O/meta/$unit.json"; do [ -e "$p" ] && files+=("$p"); done
    if [ -n "$(find "${files[@]}" -size +95M 2>/dev/null)" ]; then note BLOCKED "$unit" "a result file is over 95 MB; not committed"; exit 1; fi
    git add -- "${files[@]}" && git commit -q -m "$LANE units: $unit" -m "Unit $unit on $(hostname -s) ($LANE, $VGC_GPU)." -- "${files[@]}" \
      || echo "nothing to commit for $unit"
    note DONE "$unit" "$(( $(date +%s) - start )) s"
  else
    rc=$?
    git add -- "$O/logs/units/$unit.log" && git commit -q -m "$LANE: log of failed $unit" -- "$O/logs/units/$unit.log"
    note FAILED "$unit" "exit $rc after $(( $(date +%s) - start )) s; log tail: $(tail -c 300 "$O/logs/units/$unit.log" | tr '\n' ' ')"
    sleep 60
  fi
done
