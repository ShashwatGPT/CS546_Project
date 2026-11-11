#!/bin/bash
# Run Campus Cluster pool units on another machine (e.g. ICRN), one after another, with the same recipes
# (examples/campuscluster_unit.sh), and commit and push each unit's files to shashwat_runs as the pool workers do.
# The Campus Cluster session marks these units offloaded in its pool (so its workers skip them) and marks them done
# once their commits arrive. Needs: this repo on branch shashwat_runs, an Ollama server with the pinned version, models
# and settings (environment.lock.campuscluster.json, ollama section), python3 and zsh. No keys or tokens anywhere.
#
#   VGC_SITE=ICRN VGC_GPU="NVIDIA A100 80GB" bash examples/offload_worker.sh x10_q14_vgc@0.7 x10_q14_vgc@0.5 ...
#   (VGC_PY / VGC_VENV: the python3 and the baselines venv python, if not /usr/bin/python3 and .venv-baselines)
set -u
cd "$(dirname "$0")/.."
SITE=${VGC_SITE:?set VGC_SITE, e.g. ICRN}; export VGC_SITE VGC_GPU=${VGC_GPU:-unknown GPU}
PY=${VGC_PY:-/usr/bin/python3}
L=runs_offload/$SITE/logs/units; mkdir -p $L
[ "$(git rev-parse --abbrev-ref HEAD)" = shashwat_runs ] || { echo "not on shashwat_runs"; exit 1; }
paths_of() { $PY examples/campuscluster_pool.py "$(mktemp -d)" paths "$1"; }
push() {
  timeout 120 git push -q origin shashwat_runs && return 0
  git fetch -q origin && git merge -q --no-edit origin/shashwat_runs && timeout 120 git push -q origin shashwat_runs
}
for unit in "$@"; do
  echo "$(date '+%F %T') $SITE: start $unit"
  git fetch -q origin && git merge -q --no-edit origin/shashwat_runs || { echo "merge from origin failed; stop"; exit 1; }
  if zsh examples/campuscluster_unit.sh "$unit" > "$L/$unit.log" 2>&1; then
    files=(); for p in $(paths_of "$unit") "$L/$unit.log"; do [ -e "$p" ] && files+=("$p"); done
    if [ -n "$(git ls-tree -r -l HEAD | awk '$4 > 95000000')" ]; then echo "a tracked file is over 95 MB; not pushing"; exit 1; fi
    git add -- "${files[@]}" && git commit -q -m "$SITE units: $unit" -m "Unit $unit on $(hostname -s) ($SITE, $VGC_GPU)." \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- "${files[@]}" || echo "nothing to commit for $unit"
    push || echo "push failed for $unit (committed locally; the next unit pushes it)"
    echo "$(date '+%F %T') $SITE: done $unit"
  else
    echo "$(date '+%F %T') $SITE: FAILED $unit (status $?); see $L/$unit.log"
  fi
done
