#!/bin/zsh
# Run one work unit of the Campus Cluster run of experiment 10 (noisy RoTBench), a separate setting recorded in
# environment.lock.campuscluster.json with every result under runs_campuscluster/. The units are the stages of
# examples/run_rotbench_noisy.sh split so that no two units write the same file (examples/campuscluster_worker.sbatch
# claims them):
#
#   drift_<m>          clean RoTBench, `none` (platform-drift check against runs/)
#   base_<m>_<cond>    one of the 11 baselines on rotbench_noisy
#   score_<m>          VGC scoring of the rotbench_noisy tools: regenerate, judge, compress, token counts
#   vgc_<m>_<cond>     one of the 13 VGC conditions (after score_<m>)
#   peak_<m>           name peakedness of the rotbench_noisy tools
#   rerun              drop failed rows and run them again, up to three times (after everything above)
#   check              tests, 48 complete files without failed rows, environment unchanged (after rerun)
#
# VGC scoring, compression, token counts and peakedness are limited to the rotbench_noisy tools (--datasets): the Mac
# had scored the clean tools in earlier experiments, and here every atom is scored fresh. Resumable: finished
# condition files and scored tools are skipped. <m> is `qwen` or `llama`.
#
#   zsh examples/campuscluster_unit.sh base_qwen_first@0.5
cd "$(dirname "$0")/.."
unit=$1
LOCK=environment.lock.campuscluster.json
export VGC_RUNS_ROOT=runs_campuscluster
R=$VGC_RUNS_ROOT
export VGC_OLLAMA_SETTINGS="ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache (Campus Cluster H100)"
export HF_HUB_OFFLINE=1
PY=/usr/bin/python3; VENV=.venv-baselines/bin/python
JUDGE=$($PY -c "import json; print(json.load(open('$LOCK'))['ollama']['judge'])")
typeset -A MODEL; MODEL=(qwen qwen2.5:7b-instruct-q8_0 llama llama3.1:8b-instruct-q8_0)
BASE=(none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc)
VGCC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
      drop_description drop_param_description drop_optional_property)
kind=${unit%%_*}; rest=${unit#*_}; key=${rest%%_*}; m=${MODEL[$key]}; cond=${rest#*_}
set -e -o pipefail
echo "=== $(date '+%F %T') unit $unit on $(hostname -s), job ${SLURM_JOB_ID:-none}," \
  "$(nvidia-smi --query-gpu=name,uuid --format=csv,noheader 2>/dev/null | head -1)"
case $kind in
  drift) $PY examples/run_baselines.py --model $m --datasets rotbench --conditions none ;;
  base|vgc) $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $cond ;;
  score)
    # Smoke test first, in a scratch folder: the judge must load on this GPU and give non-constant verdicts on the atoms
    # of 2 noisy tools, or no atom is judged (the judge must not change once scoring has started).
    echo "judge $JUDGE: smoke test"
    smoke=$(mktemp -d)
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy --limit 2 --out $smoke
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets rotbench_noisy --limit 2 --out $smoke
    $PY - $smoke/${m//:/_} <<'PYEOF'
import json, sys
regen = {r["fingerprint"]: {tuple(a["atom"]["path"]): a["regenerated"] for a in r["atoms"]}
         for r in map(json.loads, open(sys.argv[1] + "/regenerations.jsonl"))}
rows = [json.loads(line) for line in open(sys.argv[1] + "/scores.jsonl")]
for r in rows:
    print(f"{r['name']}: {len(r['scores'])} atoms, judge failures {r['judge_failures']}")
    for j in r["judgements"][:6]:
        print(f"  {j['score']:.2f} {'/'.join(map(str, j['path']))}: {regen[r['fingerprint']].get(tuple(j['path']), '')[:80]!r}"
              f" -- {j['reason'][:140]}")
scores = [s["score"] for r in rows for s in r["scores"]]
ok = len(rows) == 2 and scores and len(set(scores)) > 1
print("judge smoke test", "passed" if ok else "FAILED")
sys.exit(0 if ok else 1)
PYEOF
    rm -rf $smoke
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets rotbench_noisy
    $PY examples/score_vgc.py --phase compress --model $m --datasets rotbench_noisy
    $VENV examples/build_vgc.py --model $m --datasets rotbench_noisy ;;
  peak) $PY examples/run_peakedness.py --model $m --datasets rotbench_noisy ;;
  rerun)
    for attempt in 1 2 3; do  # a failed request (e.g. Ollama HTTP 500) is stored with an error; drop it, run it again
      echo "--- attempt $attempt"
      $PY examples/drop_failed_rows.py $R/baselines/*/rotbench_noisy/*.jsonl $R/baselines/*/rotbench/none.jsonl || break
      for m in ${(v)MODEL}; do
        $PY examples/run_baselines.py --model $m --datasets rotbench --conditions none
        $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE $VGCC
      done
    done ;;
  check)
    $PY -m unittest discover -s tests -t . 2>&1 | tail -1
    $PY examples/drop_failed_rows.py --check $R/baselines/*/rotbench_noisy/*.jsonl
    $PY examples/drop_failed_rows.py --check $R/baselines/*/rotbench/none.jsonl
    [ $(ls $R/baselines/*/rotbench_noisy/*.jsonl | wc -l) -eq 48 ] || { echo "expected 48 result files"; exit 1; }
    $PY examples/check_environment.py --lock $LOCK >/dev/null || { echo "environment changed during the run"; exit 1; } ;;
  *) echo "unknown unit $unit"; exit 2 ;;
esac
echo "=== $(date '+%F %T') unit $unit finished"
