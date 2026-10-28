#!/bin/zsh
# Experiment 10 (noisy RoTBench, 1,225 tasks) on Campus Cluster, for ONE model: a separate setting (CUDA, not the
# Mac's Metal), recorded in environment.lock.campuscluster.json, with every result under runs_campuscluster/. Nothing
# here reads or writes runs/. Same stages and arguments as examples/run_rotbench_noisy.sh, except that VGC scoring,
# compression, token counts and peakedness are limited to the rotbench_noisy tools (the Mac had scored the clean tools
# in earlier experiments; here every atom is scored fresh), plus a platform-drift check: clean RoTBench, `none`.
# Resumable: finished condition files and scored tools are skipped. Started by examples/campuscluster.sbatch.
#
#   zsh examples/run_rotbench_noisy_campuscluster.sh qwen2.5:7b-instruct-q8_0
cd "$(dirname "$0")/.."
m=$1; [ -n "$m" ] || { echo "usage: $0 <model>"; exit 2; }
LOCK=environment.lock.campuscluster.json
export VGC_RUNS_ROOT=runs_campuscluster
R=$VGC_RUNS_ROOT
export VGC_OLLAMA_SETTINGS="ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache (Campus Cluster, $(hostname -s))"
export HF_HUB_OFFLINE=1
PY=/usr/bin/python3; VENV=.venv-baselines/bin/python
JUDGE=$($PY -c "import json; print(json.load(open('$LOCK'))['ollama']['judge'])")
s=${m//:/_}
BASE=(none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc)
VGCC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
      drop_description drop_param_description drop_optional_property)
step() { echo "\n=== $(date '+%F %T') $*"; }
# Commit only this experiment's paths, one job at a time (both models' jobs share the clone); push if a credential exists.
push() {
  ( flock 9
    $PY examples/summarize_baselines.py >/dev/null || echo "summary failed: summarize_baselines"
    $VENV examples/plot_baselines.py >/dev/null || echo "summary failed: plot_baselines"
    $PY examples/summarize_vgc.py >/dev/null || echo "summary failed: summarize_vgc"
    git add $R && git commit -q -m "Campus Cluster: $1" \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eRdBpe6yaZzioUX2R4Emf" -- $R || echo "nothing to commit"
    GIT_TERMINAL_PROMPT=0 timeout 120 git push -q origin shashwat_baselines || echo "push skipped"
  ) 9> .git/campuscluster.lock
}
set -e -o pipefail
$PY examples/check_environment.py --lock $LOCK
step "judge $JUDGE loads on this GPU"
curl -sf ${OLLAMA_HOST_URL}/api/generate -d "{\"model\":\"$JUDGE\",\"prompt\":\"Say OK.\",\"stream\":false,\"think\":false,\"options\":{\"num_predict\":4,\"temperature\":0}}" \
  | $PY -c "import json,sys; d=json.load(sys.stdin); print('judge reply:', repr(d['response']))" || echo "JUDGE FAILED TO LOAD"
curl -sf ${OLLAMA_HOST_URL}/api/ps | $PY -c "import json,sys; [print('loaded', x['name'], x['digest'][:12], 'vram', x['size_vram']) for x in json.load(sys.stdin)['models']]" || true

step "platform drift: clean RoTBench, none, $m"
$PY examples/run_baselines.py --model $m --datasets rotbench --conditions none
step "noisy RoTBench, baselines, $m"
$PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE
push "noisy RoTBench (1,225 tasks) baselines and clean RoTBench none for $m"

step "VGC scoring, noisy RoTBench tools, $m (judge $JUDGE)"
$PY examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy
$PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets rotbench_noisy
$PY examples/score_vgc.py --phase compress --model $m --datasets rotbench_noisy
$VENV examples/build_vgc.py --model $m --datasets rotbench_noisy
push "score VGC atoms for the noisy RoTBench tools ($m)"

step "noisy RoTBench, VGC conditions, $m"
$PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $VGCC
push "noisy RoTBench (1,225 tasks) VGC conditions for $m"

step "peakedness, noisy tools, $m"
$PY examples/run_peakedness.py --model $m --datasets rotbench_noisy
push "name peakedness for the noisy RoTBench tools ($m)"

for attempt in 1 2 3; do  # a failed request (e.g. Ollama HTTP 500) is stored with an error; drop it and run it again
  step "rerun failed requests, $m, attempt $attempt"
  $PY examples/drop_failed_rows.py $R/baselines/$s/rotbench_noisy/*.jsonl $R/baselines/$s/rotbench/*.jsonl || break
  $PY examples/run_baselines.py --model $m --datasets rotbench --conditions none
  $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE $VGCC
done
push "noisy RoTBench: rerun failed requests ($m)"

step "check, $m"
$PY -m unittest discover -s tests -t . 2>&1 | tail -1
$PY examples/drop_failed_rows.py --check $R/baselines/$s/rotbench_noisy/*.jsonl
$PY examples/drop_failed_rows.py --check $R/baselines/$s/rotbench/none.jsonl
[ $(ls $R/baselines/$s/rotbench_noisy/*.jsonl | wc -l) -eq 24 ] || { echo "expected 24 result files for $m"; exit 1; }
$PY examples/check_environment.py --lock $LOCK >/dev/null || { echo "environment changed during the run"; exit 1; }
touch $R/logs/done_$s
step "done, $m"
