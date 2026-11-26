#!/bin/bash
#SBATCH --account=ag175-ic
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --job-name=vgc-pool
#SBATCH --output=/scratch/sg129/vgc-pool/slurm/%j.out
#SBATCH --requeue
# One worker for the units of experiment 10 still missing after the Mac run (examples/campuscluster_pool.py): one GPU
# of at least 40 GB with its own `ollama serve` (the server settings of environment.lock.campuscluster.json, on a free
# port). It claims units whose dependencies are done, runs each with examples/campuscluster_unit.sh, commits the files
# that unit wrote, and stops claiming when less than 25 min of its 4 h remain. While units remain it keeps MIXED
# workers pending on any allowed GPU in IllinoisComputes-GPU or secondary (secondary only once IC_HOURS_CAP is used),
# plus SCORERS on secondary H100s (the only GPU that scoring units are given to) while scoring remains; the last worker
# cancels the pending rest. Units needing more GPU memory (E21) only go to workers that have it. Submit from the repo root:
#
#   mkdir -p /scratch/sg129/vgc-pool/slurm && bash examples/campuscluster_worker.sbatch --top-up
set -u
POOL=/scratch/sg129/vgc-pool
MIXED=10; SCORERS=3  # 2026-11-10: was 6 + 2; three scoring units run in parallel, secondary is congested
IC_HOURS_CAP=98  # 2026-11-15 (Shashwat, via cs546p_macpro): IllinoisComputes freely up to the 100 h cap, new submissions stop at 98 h. Before: 0 (secondary only), with IllinoisComputes at 32.3 h. Was 100: 2026-11-11 (Shashwat): IllinoisComputes-GPU too, up to 100 GPU-hours; was 0 (secondary only) from 2026-11-09
# AE7763_100g_512G_A100 (IllinoisComputes A100 nodes): on ccc0388 and ccc0390 the NVSwitch fabric manager had failed
# and cuInit found no device (2026-10-28), so Ollama ran on the CPU; those two are in $POOL/bad_nodes (excluded), and a
# worker that finds no CUDA GPU claims nothing. Added back 2026-11-11 for ccc0387 and ccc0389.
GPUS="H100|h100|h200|A100|A40|RTXA6000|AE7763_100g_512G_A100"
ic_hours() {  # GPU-hours this user's pool workers have used on IllinoisComputes-GPU
  sacct -n -X -P -u $USER --name=vgc-pool -r IllinoisComputes-GPU -S 2026-10-28 -o ElapsedRaw,AllocTRES 2>/dev/null \
    | awk -F'|' '{n = 1; if (match($2, /gres\/gpu=[0-9]+/)) n = substr($2, RSTART + 9, RLENGTH - 9); s += $1 * n}
                 END {printf "%d", s / 3600}'
}
if [ "$(ic_hours)" -lt $IC_HOURS_CAP ]; then
  ANY_GPU=(-p IllinoisComputes-GPU,secondary --gres=gpu:1 --constraint="$GPUS")
else
  ANY_GPU=(-p secondary --gres=gpu:1 --constraint="$GPUS")
fi
H100=(-p secondary --gres=gpu:H100:1)
BAD=$POOL/bad_nodes  # nodes where CUDA did not start (one per line); later workers are kept off them
if [ -s $BAD ]; then ANY_GPU+=(--exclude="$(sort -u $BAD | paste -sd,)"); H100+=(--exclude="$(sort -u $BAD | paste -sd,)"); fi
LOCK=environment.lock.campuscluster.json
pool() { /usr/bin/python3 examples/campuscluster_pool.py $POOL "$@"; }
top_up() {  # keep MIXED + SCORERS workers pending while units remain (H100 ones while units an A40 can't run remain)
  # one at a time: workers that start together each counted the pending jobs before the others submitted, and each
  # filled the gap (2026-10-29: 18 pending instead of 6)
  exec 8> $POOL/top_up.lock; flock 8
  pool status > /dev/null || { flock -u 8; return 0; }
  local mixed=$(squeue -h -u $USER -n vgc-pool -t PENDING -o "%b" | grep -vc "H100" || true)
  local scorers=$(squeue -h -u $USER -n vgc-pool -t PENDING -o "%b" | grep -c "H100" || true)
  local pack=$(cat $POOL/pack 2>/dev/null || echo 0)  # 1 once packing is rolled out (2026-11-15)
  for i in $(seq $((MIXED - mixed))); do
    sbatch --parsable --export=ALL,PACK=$pack "${ANY_GPU[@]}" examples/campuscluster_worker.sbatch; done
  if [ "$(pool large)" -gt 0 ]; then  # scoring, and E21/E15b/E11 with the 70B model (was: scoring units only)
    for i in $(seq $((SCORERS - scorers))); do
      sbatch --parsable --export=ALL,PACK=$pack "${H100[@]}" examples/campuscluster_worker.sbatch; done
  fi
  flock -u 8
}
if [ "${1:-}" = "--top-up" ]; then mkdir -p $POOL/slurm; top_up; exit 0; fi

cd "$SLURM_SUBMIT_DIR"
restarts=${SLURM_RESTART_COUNT:-0}
export VGC_GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
VGC_GPU_MEM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
log() { echo "$(date '+%F %T') job $SLURM_JOB_ID ($(hostname -s), $SLURM_JOB_PARTITION, $VGC_GPU): $*"; }
log "worker start, restarts $restarts, $(nvidia-smi --query-gpu=name,driver_version,memory.total,uuid --format=csv,noheader | head -1)"
log "pool: $(pool status)"
top_up
pool status > /dev/null || { log "nothing left to do"; exit 0; }
end=$(date -d "$(squeue -h -j $SLURM_JOB_ID -o %e)" +%s)

eval "$(/usr/bin/python3 - "$LOCK" <<'PYEOF'
import json, sys
lock = json.load(open(sys.argv[1]))
for key, value in lock["ollama"]["server_env"].items():
    print(f"unset {key}" if value is None else f"export {key}={value}")
for key, value in lock["paths"].items():
    print(f"export {key}={value}")
PYEOF
)"
port=$(/usr/bin/python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])")
export OLLAMA_HOST=127.0.0.1:$port OLLAMA_HOST_URL=http://127.0.0.1:$port
L=runs_campuscluster/logs
mkdir -p $L/ollama $L/units
$OLLAMA_BIN serve > $L/ollama/ollama-$SLURM_JOB_ID.log 2>&1 &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in $(seq 60); do curl -s $OLLAMA_HOST_URL/api/version > /dev/null && break; sleep 1; done
log "ollama serve $($OLLAMA_BIN --version 2>&1 | grep -o '[0-9][0-9.]*' | tail -1) on port $port"
for i in $(seq 60); do grep -q 'msg="inference compute"' $L/ollama/ollama-$SLURM_JOB_ID.log && break; sleep 1; done
if ! grep -qi 'msg="inference compute".*library=cuda' $L/ollama/ollama-$SLURM_JOB_ID.log; then
  # Ollama found no CUDA GPU and would run on the CPU: claim nothing, keep this and later workers off the node.
  log "no CUDA GPU found by ollama on $(hostname -s); no unit claimed"
  hostname -s >> $BAD
  for job in $(squeue -h -u $USER -n vgc-pool -t PENDING -o %i); do
    scontrol update jobid=$job ExcNodeList="$(sort -u $BAD | paste -sd,)" 2>/dev/null; done
  exit 1
fi
HF_HUB_OFFLINE=1 /usr/bin/python3 examples/check_environment.py --lock $LOCK || { log "environment check failed"; exit 1; }

oversize() {  # tracked files over 95 MB in HEAD: GitHub refuses a push with a file over 100 MB (vgc/shards.py)
  git ls-tree -r -l HEAD | awk '$4 > 95000000 {printf "%s (%d bytes) ", $5, $4}'
}

commit() {  # one job at a time commits the unit's own files, the summaries and its log, and pushes
  # A job killed at its time limit while it waits for the lock (the summaries hold it ~8 min) used to leave its
  # results uncommitted (2026-10-30, two units): the marker stays, and the next commit takes that unit's files too
  local unit=$1; mkdir -p $POOL/uncommitted; touch $POOL/uncommitted/$unit
  ( flock 9
    local units=($(ls $POOL/uncommitted)) paths=() u p
    for u in "${units[@]}"; do
      for p in $(pool paths $u) $L/units/$u.log; do [ -e "$p" ] && paths+=("$p"); done
    done
    # The summaries take about 8 min under this lock by now (2026-10-30), longer than most units, so they are rebuilt
    # at most hourly, and after the last unit (`pool done` comes first, so status then reports nothing left)
    local stamp=$POOL/summaries.stamp
    if [ ! -e $stamp ] || [ $(( $(date +%s) - $(stat -c %Y $stamp) )) -gt 3600 ] || ! pool status > /dev/null; then
      /usr/bin/python3 examples/summarize_baselines.py > /dev/null 2>&1 || echo "summary failed: summarize_baselines"
      .venv-baselines/bin/python examples/plot_baselines.py > /dev/null 2>&1 || echo "summary failed: plot_baselines"
      /usr/bin/python3 examples/summarize_vgc.py > /dev/null 2>&1 || echo "summary failed: summarize_vgc"
      touch $stamp
    fi
    local summaries=(runs/baselines/summary.md runs/baselines/summary.csv runs/baselines/summary.json
                     runs/baselines/accuracy_vs_savings.png runs/vgc/summary.md runs/vgc/rq3_tools.csv
                     runs/vgc/rq3_savings_at_accuracy.csv)
    git add -- "${paths[@]}" "${summaries[@]}" && git commit -q -m "Campus Cluster units: ${units[*]}" \
      -m "Unit $unit, job $SLURM_JOB_ID on $(hostname -s) ($SLURM_JOB_PARTITION, $VGC_GPU)." \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eRdBpe6yaZzioUX2R4Emf" -- "${paths[@]}" "${summaries[@]}" \
      || echo "nothing to commit"
    for u in "${units[@]}"; do  # a marker goes once all its unit's files are committed, so a failed commit keeps it
      local clean=1
      for p in $(pool paths $u) $L/units/$u.log; do
        [ -e "$p" ] || continue
        { git ls-files --error-unmatch -- "$p" && git diff --quiet HEAD -- "$p"; } > /dev/null 2>&1 || clean=0
      done
      [ $clean = 1 ] && rm -f $POOL/uncommitted/$u
    done
    local big=$(oversize)
    if [ -n "$big" ]; then
      echo "PUSH REFUSED: tracked files over 95 MB: $big"  # committed locally; not pushed until fixed
    elif ! timeout 120 git push -q origin shashwat_runs; then
      # origin got commits (e.g. docs from the Mac): merge them, never rebase or force-push. A merge leaves alone the
      # files other workers are still writing (a rebase refuses a dirty tree, and --autostash would stash them
      # mid-write), and it stops on any conflict. A failed push never fails the unit: the next commit pushes it all,
      # and the bundle lets the Mac fetch it meanwhile.
      { timeout 120 git fetch -q origin && git merge -q --no-edit origin/shashwat_runs \
          && { big=$(oversize); [ -z "$big" ] || { echo "PUSH REFUSED: tracked files over 95 MB: $big"; false; }; } \
          && timeout 120 git push -q origin shashwat_runs; } || {
        git merge --abort 2>/dev/null; echo "PUSH FAILED; retried after the next unit"
        git bundle create -q /scratch/sg129/cs546_cc.bundle origin/shashwat_runs..shashwat_runs; }
    fi
  ) 9> .git/campuscluster.lock
}

# PACK=1 (2026-11-15, Shashwat): a second lane runs a 7B/8B next-round unit next to lane A's unit, against the same
# server (the lock's OLLAMA_MAX_LOADED_MODELS=2 and OLLAMA_NUM_PARALLEL=4 unchanged). Lane B waits while lane A holds
# a model that leaves no room: Qwen 32B or Llama 70B on a GPU under 60 GB.
mkdir -p $POOL/lanes
lane() {  # lane NAME [small]
  local name=$1 only=${2:-} unit status held
  while :; do
    left=$(( end - $(date +%s) ))
    [ $left -lt 1500 ] && { log "lane $name: less than 25 min left; no new unit"; break; }
    if [ "$name" != A ]; then
      held=$(cat $POOL/lanes/$SLURM_JOB_ID.A 2>/dev/null)
      [ "$held" = stop ] && break
      if [ "$VGC_GPU_MEM" -lt 60000 ] && [[ "$held" == *_q32_* || "$held" == *_l70_* ]]; then sleep 60; continue; fi
    fi
    local mem=$VGC_GPU_MEM  # lane A next to a busy lane B on a 48 GB GPU: up to Qwen 14B
    if [ "$name" = A ] && [ "${PACK:-0}" = 1 ] && [ "$VGC_GPU_MEM" -lt 60000 ] && [ -n "$(cat $POOL/lanes/$SLURM_JOB_ID.[B-D] 2>/dev/null)" ]; then
      mem=40000; fi
    unit=$(pool claim $SLURM_JOB_ID $restarts "$VGC_GPU" "$mem" $name $only)
    if [ -z "$unit" ]; then
      [ "$name" != A ] && [ -n "$(cat $POOL/lanes/$SLURM_JOB_ID.A 2>/dev/null)" ] && { sleep 60; continue; }
      log "lane $name: no claimable unit"; break
    fi
    echo $unit > $POOL/lanes/$SLURM_JOB_ID.$name
    log "lane $name: claimed $unit"
    timeout $(( left - 600 )) zsh examples/campuscluster_unit.sh $unit >> $L/units/$unit.log 2>&1
    status=$?
    : > $POOL/lanes/$SLURM_JOB_ID.$name
    if [ $status -eq 0 ]; then
      pool done $unit; log "done $unit: $(grep -E 'rotbench_noisy/|clean VGC|tools|: [a-z]+=' $L/units/$unit.log | tail -1)"
      commit $unit
    elif [ $status -eq 124 ]; then
      pool release $unit; log "released $unit (time limit); a later worker resumes it"
    else
      pool fail $unit $SLURM_JOB_ID "status $status"; log "FAILED $unit (status $status), see $L/units/$unit.log"
    fi
  done
  [ "$name" = A ] && echo stop > $POOL/lanes/$SLURM_JOB_ID.A
}
# 2026-11-25 (Shashwat: fit several models on a GPU): every extra lane has its OWN `ollama serve` with the lock's
# settings on its own port, so each lane keeps a target model and the judge loaded (one shared server holds two models,
# and a scoring unit next to another model's unit kept evicting one). A 7B/8B target with 4 x 8,192 tokens of KV plus
# the judge is about 15 GB: three extra lanes on a GPU of 70 GB or more, one below that. Extra lanes take 7B/8B units
# only. Latency columns of packed runs are not comparable with unpacked ones.
extra_server() {  # extra_server NAME: sets OLLAMA_HOST and OLLAMA_HOST_URL for this lane, or fails
  local p=$(/usr/bin/python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])")
  export OLLAMA_HOST=127.0.0.1:$p OLLAMA_HOST_URL=http://127.0.0.1:$p
  $OLLAMA_BIN serve > $L/ollama/ollama-$SLURM_JOB_ID.$1.log 2>&1 &
  local pid=$!
  trap "kill $pid 2>/dev/null" EXIT
  for i in $(seq 60); do curl -s $OLLAMA_HOST_URL/api/version > /dev/null && break; sleep 1; done
  for i in $(seq 60); do grep -q 'msg="inference compute"' $L/ollama/ollama-$SLURM_JOB_ID.$1.log && break; sleep 1; done
  grep -qi 'msg="inference compute".*library=cuda' $L/ollama/ollama-$SLURM_JOB_ID.$1.log || return 1
  HF_HUB_OFFLINE=1 /usr/bin/python3 examples/check_environment.py --lock $LOCK
}
if [ "${PACK:-0}" = 1 ]; then
  extra=(B); [ "$VGC_GPU_MEM" -ge 70000 ] && extra=(B C D)
  log "packed: lanes A ${extra[*]}, one server each"
  pids=()
  for name in "${extra[@]}"; do
    ( extra_server $name || { log "lane $name: server or environment check failed; lane not started"; exit 1; }
      log "lane $name: ollama serve on $OLLAMA_HOST"
      lane $name small ) &
    pids+=($!)
    sleep 20  # stagger the model loads
  done
  lane A
  wait "${pids[@]}"
else
  lane A
fi
rm -f $POOL/lanes/$SLURM_JOB_ID.*
if pool status > /dev/null; then top_up; else
  log "all units finished: $(pool status)"; scancel -u $USER -n vgc-pool -t PENDING
fi
