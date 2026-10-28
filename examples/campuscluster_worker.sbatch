#!/bin/bash
#SBATCH --partition=secondary
#SBATCH --account=ag175-ic
#SBATCH --gres=gpu:H100:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=04:00:00
#SBATCH --job-name=vgc-pool
#SBATCH --output=/scratch/sg129/vgc-pool/slurm/%j.out
#SBATCH --requeue
# One worker of the Campus Cluster run of experiment 10 (noisy RoTBench): one H100 with its own `ollama serve` (the
# server settings of environment.lock.campuscluster.json, on a free port). It claims work units whose dependencies are
# done (examples/campuscluster_pool.py), runs each with examples/campuscluster_unit.sh, commits runs_campuscluster/,
# and stops claiming when less than 25 min of its 4 h remain. While work remains it keeps TARGET workers pending, so a
# freed H100 always finds one; the last worker cancels the pending rest. Submit from the repo root:
#
#   mkdir -p /scratch/sg129/vgc-pool/slurm && for i in $(seq 8); do sbatch examples/campuscluster_worker.sbatch; done
set -u
cd "$SLURM_SUBMIT_DIR"
POOL=/scratch/sg129/vgc-pool
TARGET=8
LOCK=environment.lock.campuscluster.json
R=runs_campuscluster
restarts=${SLURM_RESTART_COUNT:-0}
pool() { /usr/bin/python3 examples/campuscluster_pool.py $POOL "$@"; }
top_up() {  # keep TARGET workers pending while units remain
  pool status > /dev/null || return 0
  pending=$(squeue -h -u $USER -n vgc-pool -t PENDING | wc -l)
  for i in $(seq $((TARGET - pending))); do sbatch --parsable examples/campuscluster_worker.sbatch; done
}
log() { echo "$(date '+%F %T') job $SLURM_JOB_ID ($(hostname -s)): $*"; }

log "worker start, restarts $restarts, $(nvidia-smi --query-gpu=name,driver_version,uuid --format=csv,noheader)"
log "pool: $(pool status)"
top_up
pool status > /dev/null || { log "nothing left to do"; exit 0; }
end=$(date -d "$(squeue -h -j $SLURM_JOB_ID -o %e)" +%s)

# The first job records the GPU, driver and CUDA version (null in the lock until then); every later job must match.
( flock 9
  /usr/bin/python3 - "$LOCK" <<'PYEOF'
import json, sys
sys.path.insert(0, ".")
from examples.check_environment import gpu_info
path = sys.argv[1]
lock = json.load(open(path))
missing = [k for k in ("gpu", "driver", "cuda") if lock["machine"].get(k) is None]
if missing:
    lock["machine"].update({k: gpu_info()[k] for k in missing})
    open(path, "w").write(json.dumps(lock, indent=2) + "\n")
    print("recorded", {k: lock["machine"][k] for k in missing}, "in", path)
PYEOF
  git commit -q -m "environment.lock.campuscluster.json: record the GPU, driver and CUDA of the first job" \
    -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eRdBpe6yaZzioUX2R4Emf" -- $LOCK > /dev/null 2>&1 || true
) 9> .git/campuscluster.lock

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
mkdir -p $R/logs/ollama $R/logs/units
$OLLAMA_BIN serve > $R/logs/ollama/ollama-$SLURM_JOB_ID.log 2>&1 &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in $(seq 60); do curl -s $OLLAMA_HOST_URL/api/version > /dev/null && break; sleep 1; done
log "ollama serve $($OLLAMA_BIN --version 2>&1 | grep -o '[0-9][0-9.]*' | tail -1) on port $port"
HF_HUB_OFFLINE=1 /usr/bin/python3 examples/check_environment.py --lock $LOCK || { log "environment check failed"; exit 1; }

commit() {  # one job at a time commits this experiment's paths only; push when a credential exists
  ( flock 9
    export VGC_RUNS_ROOT=$R
    /usr/bin/python3 examples/summarize_baselines.py > /dev/null 2>&1 || echo "summary failed: summarize_baselines"
    .venv-baselines/bin/python examples/plot_baselines.py > /dev/null 2>&1 || echo "summary failed: plot_baselines"
    /usr/bin/python3 examples/summarize_vgc.py > /dev/null 2>&1 || echo "summary failed: summarize_vgc"
    git add $R && git commit -q -m "Campus Cluster: $1" \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eRdBpe6yaZzioUX2R4Emf" -- $R || echo "nothing to commit"
    GIT_TERMINAL_PROMPT=0 timeout 120 git push -q origin shashwat_baselines || echo "push skipped"
  ) 9> .git/campuscluster.lock
}

while :; do
  left=$(( end - $(date +%s) ))
  [ $left -lt 1500 ] && { log "less than 25 min left; no new unit"; break; }
  unit=$(pool claim $SLURM_JOB_ID $restarts)
  [ -n "$unit" ] || { log "no claimable unit"; break; }
  log "claimed $unit"
  timeout $(( left - 600 )) zsh examples/campuscluster_unit.sh $unit >> $R/logs/units/$unit.log 2>&1
  status=$?
  if [ $status -eq 0 ]; then
    pool done $unit; log "done $unit: $(grep -E 'rotbench(_noisy)?/|Wrote|tools' $R/logs/units/$unit.log | tail -1)"
    commit "$unit"
  elif [ $status -eq 124 ]; then
    pool release $unit; log "released $unit (time limit); a later worker resumes it"
  else
    pool fail $unit $SLURM_JOB_ID "status $status"; log "FAILED $unit (status $status), see $R/logs/units/$unit.log"
  fi
done
if pool status > /dev/null; then top_up; else
  log "all units finished: $(pool status)"; scancel -u $USER -n vgc-pool -t PENDING
fi
