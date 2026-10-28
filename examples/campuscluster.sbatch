#!/bin/bash
#SBATCH --partition=secondary
#SBATCH --account=ag175-ic
#SBATCH --gres=gpu:H100:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=04:00:00
#SBATCH --output=runs_campuscluster/logs/slurm-%j.out
# One model's share of the Campus Cluster run of experiment 10 (examples/run_rotbench_noisy_campuscluster.sh), on one
# H100 with its own `ollama serve` (the server settings of environment.lock.campuscluster.json, a free port). The
# partition allows 4 h, so each job first queues its successor (afterany) and cancels it once the model is done; the
# runner skips finished work. Submit from the repo root, one chain per model:
#
#   sbatch -J vgc-qwen examples/campuscluster.sbatch qwen2.5:7b-instruct-q8_0
#   sbatch -J vgc-llama examples/campuscluster.sbatch llama3.1:8b-instruct-q8_0
set -u
m=$1
cd "$SLURM_SUBMIT_DIR"
LOCK=environment.lock.campuscluster.json
s=${m//:/_}
[ -e runs_campuscluster/logs/done_$s ] && { echo "$m is done"; exit 0; }
[ -e runs_campuscluster/logs/failed_$s ] && { echo "$m stopped after a failure: runs_campuscluster/logs/failed_$s"; exit 1; }
next=$(sbatch --parsable -J "$SLURM_JOB_NAME" --dependency=afterany:$SLURM_JOB_ID examples/campuscluster.sbatch "$m")
echo "job $SLURM_JOB_ID on $(hostname) ($SLURM_JOB_PARTITION, $SLURM_JOB_ACCOUNT), model $m, successor $next, $(date '+%F %T')"
nvidia-smi --query-gpu=name,driver_version,memory.total,uuid --format=csv,noheader

eval "$(/usr/bin/python3 - "$LOCK" <<'EOF'
import json, sys
lock = json.load(open(sys.argv[1]))
for key, value in lock["ollama"]["server_env"].items():
    print(f"unset {key}" if value is None else f"export {key}={value}")
for key, value in lock["paths"].items():
    print(f"export {key}={value}")
EOF
)"
port=$(/usr/bin/python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])")
export OLLAMA_HOST=127.0.0.1:$port OLLAMA_HOST_URL=http://127.0.0.1:$port
mkdir -p runs_campuscluster/logs/ollama
$OLLAMA_BIN serve > runs_campuscluster/logs/ollama/ollama-$SLURM_JOB_ID.log 2>&1 &
server=$!
for i in $(seq 60); do curl -s $OLLAMA_HOST_URL/api/version > /dev/null && break; sleep 1; done
echo "ollama serve $($OLLAMA_BIN --version 2>&1 | grep -o '[0-9][0-9.]*' | tail -1) on port $port (pid $server)"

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

zsh examples/run_rotbench_noisy_campuscluster.sh "$m"
status=$?
kill $server; wait $server 2>/dev/null
if [ -e runs_campuscluster/logs/done_$s ]; then
  scancel $next; echo "done; cancelled successor $next"
elif [ $status -ne 0 ]; then  # an error, not the time limit (that kills this script before here): stop the chain
  echo "runner failed with status $status in job $SLURM_JOB_ID" > runs_campuscluster/logs/failed_$s
  scancel $next; echo "runner failed ($status); cancelled successor $next"
fi
exit $status
