#!/bin/bash
#SBATCH --partition=IllinoisComputes-GPU,scavenger
#SBATCH --constraint=AE7763_100g_512G_A100|h200|h100|H100|AE7763_100g_1T_L40S|rtx6000b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=24:00:00
#SBATCH --job-name=vgc-next
#SBATCH --output=/scratch/sg129/vgc-next/slurm/%j.out
#SBATCH --requeue
# HANDOFF 3c (Exp 43/44/45/49): several lanes on ONE GPU, each lane with its own `ollama serve` on its own port (the
# lock's server settings), so several 7B/8B models run side by side. A lane is one line of the file $LANES:
#
#   <model>|<datasets>|<conditions>|<pre-step>|<paths to commit after the pre-step>
#
# datasets and conditions are space separated (both empty: no run_baselines). The pre-step is `rewrite_nbr` (Exp 43)
# or any shell command, run with M=<model> (e.g. the ToolQA chain); its output files are committed from field 5 (globs).
#
# Each lane runs examples/run_baselines.py (resumes from partial files after a preemption or requeue), then commits
# exactly the result files it wrote under .git/campuscluster.lock and pushes (fetch + merge on rejection, never
# force). The account is chosen at submission (ag175-ic = Anushka's, ajangam2-ic = Ameya's allocation):
#
#   mkdir -p /scratch/sg129/vgc-next/slurm
#   sbatch -A ag175-ic --export=ALL,LANES=/scratch/sg129/vgc-next/lanes/a1.txt examples/next_lanes.sbatch
#
# Partitions: IllinoisComputes-GPU or scavenger, whichever starts first (scavenger is preemptible: --requeue, and the
# runners resume). GPUs of 40 GB or more only. Lanes run at once: 4 on a GPU of >= 70 GB, 2 on 40-70 GB; more lanes
# than that wait for a free slot. Lanes with a 32B/70B model need a GPU of >= 70 GB to themselves: put them in a
# file of their own.
# Claim every lane in CLAIMED.md before submitting.
set -u
cd "$SLURM_SUBMIT_DIR"
LOCK=environment.lock.campuscluster.json
eval "$(/usr/bin/python3 - "$LOCK" <<'PYEOF'
import json, sys
lock = json.load(open(sys.argv[1]))
for key, value in lock["ollama"]["server_env"].items():
    print(f"unset {key}" if value is None else f"export {key}={value}")
for key, value in lock["paths"].items():
    print(f"export {key}={value}")
PYEOF
)"
export OLLAMA_MAX_LOADED_MODELS=1   # one target per lane server (no judge needed to evaluate)
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
MEM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
SLOTS=${SLOTS:-$([ "$MEM" -ge 70000 ] && echo 4 || echo 2)}
L=runs_campuscluster/logs/next; mkdir -p $L
log() { echo "$(date '+%F %T') job $SLURM_JOB_ID ($(hostname -s), $SLURM_JOB_PARTITION, $SLURM_JOB_ACCOUNT, $GPU): $*"; }
log "start; lanes from $LANES"

commit() {  # commit PATHS... with message $MSG
  ( flock 9
    git add -- "$@" && git commit -q -m "$MSG" -m "Job $SLURM_JOB_ID on $(hostname -s) ($SLURM_JOB_PARTITION, account $SLURM_JOB_ACCOUNT, $GPU), packed lanes." \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012xkKjhayFgwrW5DJeu9tF2" -- "$@" || echo "nothing to commit"
    timeout 120 git push -q origin shashwat_runs || { timeout 120 git fetch -q origin && git merge -q --no-edit origin/shashwat_runs \
      && timeout 120 git push -q origin shashwat_runs; } || { git merge --abort 2>/dev/null; echo "PUSH FAILED; next commit retries"; }
  ) 9> .git/campuscluster.lock
}

lane() {  # lane INDEX LINE
  local i=$1 model datasets conds pre keep
  IFS='|' read -r model datasets conds pre keep <<< "$2"
  local p=$(/usr/bin/python3 -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])")
  export OLLAMA_HOST=127.0.0.1:$p OLLAMA_HOST_URL=http://127.0.0.1:$p
  [[ "$pre" == *score_vgc* ]] && export OLLAMA_MAX_LOADED_MODELS=2   # target + judge, set before the server starts
  $OLLAMA_BIN serve > $L/ollama-$SLURM_JOB_ID.$i.log 2>&1 &
  local srv=$!
  for k in $(seq 90); do curl -s $OLLAMA_HOST_URL/api/version > /dev/null && break; sleep 1; done
  for k in $(seq 60); do grep -q 'msg="inference compute"' $L/ollama-$SLURM_JOB_ID.$i.log && break; sleep 1; done
  if ! grep -qi 'msg="inference compute".*library=cuda' $L/ollama-$SLURM_JOB_ID.$i.log; then
    log "lane $i: ollama found no CUDA GPU; lane not run"; kill $srv; return 1; fi
  local slug=$(echo "$model" | tr ':' '_') lg=$L/lane-$SLURM_JOB_ID.$i.log
  log "lane $i: $model | $datasets | $conds | ${pre:-no pre-step} (port $p)"
  if [ "$pre" = rewrite_nbr ]; then
    /usr/bin/python3 examples/rewrite_nbr.py --model "$model" >> $lg 2>&1
    MSG="Exp 43: neighbour-conditioned rewrites, $model" commit runs/vgc/$slug/nbr_rewrite.jsonl
  elif [ -n "$pre" ]; then
    M="$model" bash -c "$pre" >> $lg 2>&1
    log "lane $i: pre-step status $?"
    local kp=($(compgen -G "$keep" 2>/dev/null; for g in $keep; do compgen -G "$g"; done | sort -u))
    [ ${#kp[@]} -gt 0 ] && MSG="HANDOFF 3b/3c: $model, ${pre:0:120}" commit "${kp[@]}"
  fi
  local st=0 paths=()
  [ -n "$conds" ] && { /usr/bin/python3 examples/run_baselines.py --model "$model" --datasets $datasets --conditions $conds >> $lg 2>&1; st=$?; }
  for d in $datasets; do for c in $conds; do
    [ -e runs/baselines/$slug/$d/$c.jsonl ] && paths+=(runs/baselines/$slug/$d/$c.jsonl); done; done
  [ ${#paths[@]} -gt 0 ] && MSG="HANDOFF 3c: $model $datasets: $conds (status $st)" commit "${paths[@]}"
  log "lane $i done, status $st, ${#paths[@]} result files"
  kill $srv 2>/dev/null
}

pids=(); i=0
while IFS= read -r line; do
  [ -z "$line" ] || [[ "$line" == \#* ]] && continue
  while [ $(jobs -rp | wc -l) -ge $SLOTS ]; do sleep 30; done   # at most SLOTS lanes at once
  i=$((i + 1)); lane $i "$line" < /dev/null & pids+=($!); sleep 30   # stagger the model loads
done < "$LANES"
wait
log "all lanes finished"
