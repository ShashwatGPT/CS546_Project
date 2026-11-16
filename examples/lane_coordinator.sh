#!/bin/bash
# One coordinator pass over the ICRN lanes (lanes/README.md), run on Campus Cluster in the shashwat_runs checkout:
# fetch, print every lane's state, copy the finished and checked units from the lane branches (lane_tools.py harvest),
# commit and push them as "<Lane> units: ..." and mark them done in the pool. Allotting more (lane_tools.py allot) and
# taking units back (takeback) stay separate, deliberate steps; commit lanes/ after them.
#
#   bash examples/lane_coordinator.sh            (VGC_POOL overrides /scratch/sg129/vgc-pool)
set -u
cd "$(dirname "$0")/.."
POOL=${VGC_POOL:-/scratch/sg129/vgc-pool}
TRAILER=${VGC_TRAILER:-}
git fetch -q origin || { echo "fetch failed"; exit 1; }
python3 examples/lane_tools.py report
(
  flock 9
  out=$(python3 examples/lane_tools.py harvest "$POOL") || exit 1
  echo "$out" | grep -v '^ACCEPT' | grep .
  for lane in Atharva_ICRN Ishwar_ICRN Anushka_ICRN; do
    units=$(echo "$out" | awk -v l=$lane '$1 == "ACCEPT" && $2 == l {print $3}' | tr '\n' ' ')
    paths=$(echo "$out" | awk -v l=$lane '$1 == "ACCEPT" && $2 == l {for (i = 4; i <= NF; i++) print $i}')
    [ -z "$units" ] && continue
    if ! git diff --cached --quiet -- $paths; then
      git commit -q -m "$lane units: $units" -m "Copied from origin/$lane after the checks of lane_tools.py harvest (calibration passed, the tasks of none.jsonl in order, no failed requests).${TRAILER:+

$TRAILER}" -- $paths || { echo "commit failed for $lane"; continue; }
    fi
    [ -z "$(git ls-tree -r -l HEAD | awk '$4 > 95000000')" ] || { echo "a file over 95 MB is in HEAD; not pushing"; exit 1; }
    git push -q origin shashwat_runs || { git fetch -q origin && git merge -q --no-edit origin/shashwat_runs && git push -q origin shashwat_runs; } \
      || { echo "push failed for $lane; units stay not-done here and are tried again next pass"; continue; }
    for unit in $units; do python3 examples/campuscluster_pool.py "$POOL" done "$unit"; done
    echo "HARVESTED $lane: $units"
  done
) 9> .git/campuscluster.lock
