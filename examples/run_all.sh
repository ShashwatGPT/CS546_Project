#!/bin/zsh
# Run every remaining experiment end to end; each step is resumable, so rerunning this script continues where it stopped.
#
#   1. wait for any running baseline job, then finish the baselines for both models
#   2. VGC per model: regenerate -> judge -> compress -> token counts -> downstream evaluation at every vgc@τ
#   3. name peakedness per model (RQ3)
#   4. summaries and the figure; results are committed and pushed after each milestone
#
# Start it detached so it survives the terminal:  nohup zsh examples/run_all.sh > runs/logs/run_all.log 2>&1 &
# Needs `ollama serve` running (see CODE_OVERVIEW.md) and .venv-baselines for token counts and the figure.
set -u
cd "${0:A:h}/.."
MODELS=(qwen2.5:7b-instruct-q8_0 llama3.1:8b-instruct-q8_0)
VGC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5)
PY=/usr/bin/python3
VENV=.venv-baselines/bin/python
export VGC_OLLAMA_SETTINGS="${VGC_OLLAMA_SETTINGS:-ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache}"

step() { print "\n=== $(date '+%F %T') $*"; }
push() {
  $PY examples/summarize_baselines.py > /dev/null 2>&1
  [ -x $VENV ] && $VENV examples/plot_baselines.py > /dev/null 2>&1
  [ -d runs/vgc ] && $PY examples/summarize_vgc.py > /dev/null 2>&1
  git add runs && git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q || print "push skipped"
}

while pgrep -f "examples/run_baselines.py" > /dev/null; do sleep 60; done

for m in $MODELS; do
  step "baselines $m"; $PY examples/run_baselines.py --model $m
done
push "Complete baseline results for both models"

for m in $MODELS; do
  step "VGC regenerate $m"; $PY examples/score_vgc.py --phase regenerate --model $m
  step "VGC judge $m";      $PY examples/score_vgc.py --phase judge --model $m
  step "VGC compress $m";   $PY examples/score_vgc.py --phase compress --model $m && $VENV examples/build_vgc.py --model $m
  push "Add VGC atom scores and compressed schemas for $m"
  step "VGC downstream $m"; $PY examples/run_baselines.py --model $m --conditions none $VGC
  push "Add VGC downstream results for $m"
done

for m in $MODELS; do
  step "peakedness $m"; $PY examples/run_peakedness.py --model $m
  push "Add tool-name peakedness for $m"
done

step "done"
