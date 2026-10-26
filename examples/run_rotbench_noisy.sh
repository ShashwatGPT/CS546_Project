#!/bin/zsh
# Experiment 10: RoTBench's noisy levels (dataset rotbench_noisy, 1,225 tasks) for both models, then push.
# This is the script that has been running since 2026-10-26 10:11, plus the environment check at the start and the
# rerun of failed requests and the final check at the end. It is resumable: finished condition files and scored tools
# are skipped, so rerunning it after an interruption continues where it stopped. See TODOs.md.
#
#   git pull --ff-only && python3 examples/check_environment.py
#   nohup caffeinate -is zsh examples/run_rotbench_noisy.sh > runs/logs/rotbench_noisy.log 2>&1 &
cd "$(dirname "$0")/.."
export VGC_OLLAMA_SETTINGS="ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache"
export HF_HUB_OFFLINE=1  # tokenizers from the cached revisions pinned in environment.lock.json
PY=/usr/bin/python3; VENV=.venv-baselines/bin/python
MODELS=(qwen2.5:7b-instruct-q8_0 llama3.1:8b-instruct-q8_0)
BASE=(none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc)
VGCC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
      drop_description drop_param_description drop_optional_property)
step() { echo "\n=== $(date '+%F %T') $*"; }
msg() { git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" "${@:2}" && git push -q || echo "push skipped"; }
push() {
  $PY examples/summarize_baselines.py >/dev/null || echo "summary failed: summarize_baselines"
  $VENV examples/plot_baselines.py >/dev/null || echo "summary failed: plot_baselines"
  $PY examples/summarize_vgc.py >/dev/null || echo "summary failed: summarize_vgc"
  git add runs/baselines runs/vgc runs/peakedness && msg "$1" -- runs/baselines runs/vgc runs/peakedness
}
set -e -o pipefail
$PY examples/check_environment.py
for m in $MODELS; do
  step "noisy RoTBench, baselines, $m"
  $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE
  push "Noisy RoTBench (1,225 tasks): baselines for $m"
done
for m in $MODELS; do
  step "VGC scoring, noisy RoTBench tools, $m"
  $PY examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy
  $PY examples/score_vgc.py --phase judge --model $m --datasets rotbench_noisy
  $PY examples/score_vgc.py --phase compress --model $m
  $VENV examples/build_vgc.py --model $m
  push "Score VGC atoms for the noisy RoTBench tools ($m)"
done
for m in $MODELS; do
  step "noisy RoTBench, VGC conditions, $m"
  $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $VGCC
  push "Noisy RoTBench (1,225 tasks): VGC conditions for $m"
done
for m in $MODELS; do
  step "peakedness, noisy tools, $m"; $PY examples/run_peakedness.py --model $m
done
push "Add name peakedness for the noisy RoTBench tools"
for attempt in 1 2 3; do  # a failed request (e.g. Ollama HTTP 500) is stored with an error; drop it and run it again
  step "rerun failed requests, attempt $attempt"
  $PY examples/drop_failed_rows.py runs/baselines/*/rotbench_noisy/*.jsonl || break  # exit 1: nothing to rerun
  for m in $MODELS; do
    $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE $VGCC
  done
done
push "Noisy RoTBench: rerun failed requests"
step "check"
$PY -m unittest discover -s tests -t . 2>&1 | tail -1
$PY examples/drop_failed_rows.py --check runs/baselines/*/rotbench_noisy/*.jsonl
[ $(ls runs/baselines/*/rotbench_noisy/*.jsonl | wc -l) -eq 48 ] || { echo "expected 48 result files"; exit 1; }
$PY examples/check_environment.py >/dev/null || { echo "environment changed during the run"; exit 1; }
step "done"
