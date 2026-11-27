#!/bin/zsh
# Run one work unit of experiment 10 (noisy RoTBench) on Campus Cluster. By the user's decision (2026-10-28) only what
# the Mac had not finished is run, into the normal runs/ root next to the Mac's rows, on any GPU of
# environment.lock.campuscluster.json (scoring on H100 only). Units, claimed by examples/campuscluster_worker.sbatch
# (examples/campuscluster_pool.py), with the commands of examples/run_rotbench_noisy.sh:
#
#   base_<m>_<cond>    a baseline on rotbench_noisy the Mac had not finished
#   score_<m>          VGC scoring of the new (noisy) tools into runs/vgc/<model>/, reusing every score already there;
#                      then compress and token counts over all datasets, whose clean outputs must stay byte-identical
#   vgc_<m>_<cond>     one of the 13 VGC conditions (after score_<m>)
#   peak_<m>           name peakedness of the tools not measured yet (the noisy ones)
#   rerun              drop failed rows and run them again, up to three times (after everything above)
#   check              tests, 48 complete files without failed rows, environment unchanged (after rerun)
#
# Then tier 1 of TODOs.md 3b (tables from examples/build_tier1.py; conditions in examples/campuscluster_pool.py):
#
#   t1_<m>_<cond>      a tier-1 condition on the clean datasets (metatool, bfcl, rotbench)
#   t1nbuild           tier-1 tables for rotbench_noisy (after both scoring units), appended to the clean ones
#   t1n_<m>_<cond>     a tier-1 condition on rotbench_noisy (after t1nbuild)
#   t1rerun            drop failed rows of the tier-1 files and run them again
#   e18stats           E18/E20 paired tests at matched savings (examples/e18_paired.py; CPU, after t1rerun)
#
# E15b (vgc_j70b@τ, vgc_text_j70b@τ: the clean atoms re-judged by Llama-3.3-70B) and E11 (vgc_k3@τ: mean of 3
# judgements at temperature 0.7), both on the clean datasets:
#
#   e15bjudge_<m>, e11judge_<m>   the judging (H100); e15bbuild, e11build   the tables (examples/build_tier1.py)
#   e15b_<m>_<cond>, e11_<m>_<cond>   the conditions
#
# Tier 3: E16 (opaque_none, opaque_vgc@τ: tool names replaced by tool_<k> in schemas and gold; BFCL, MetaTool) and
# E22 (bm25top<k>, bm25top<k>_vgc_text@0.8: the k tools BM25 ranks highest; MetaTool), after t3build (token counts);
# then opaque_scrub_* (names also replaced inside descriptions) and dense<k>* (bge-small-en-v1.5), after t3bbuild.
#
# E13 (vgc_contrast@τ, MetaTool): e13contrast_<m> the contrastive test (examples/score_contrast.py), e13build the
# tables, e13_<m>_<cond> the conditions.
#
# E24 (easytool, selective_context@r), on the clean datasets:
#
#   e24sc              Selective-Context tables (examples/build_selective_context.py, GPT-2 log-probs)
#   e24rewrite_<m>     EASYTOOL-style rewrites by the target model (examples/rewrite_easytool.py); e24build the tables
#   e24_<m>_<cond>     the conditions
#
# E14 (hist_vgc@τ, hist_vgc_text@τ: tools called in the history stay uncompressed), RoTBench:
#
#   e14_<m>_<cond>     on rotbench; e14n_<m>_<cond> on rotbench_noisy (after t1nbuild)
#
# E21, larger models (<m> = q14, q32, l70: Qwen2.5-14B/32B q8_0, Llama-3.3-70B q4_K_M), on the clean datasets:
#
#   e21score_<m>       VGC scoring of every clean tool (H100, same judge), compress and token counts
#   e21base_<m>_<cond> one of the 11 baselines; e21vgc_<m>_<cond> vgc@τ / vgc_text@τ (after e21score_<m>)
#   e21peak_<m>        name peakedness of the clean tools
#
# Extensions at scale (2026-11-09; <m> = q14, q32, l70):
#
#   x10score_<m>       VGC scoring of the noisy RoTBench tools (as score_<m>; the clean outputs must not change)
#   x10_<m>_<cond>     a baseline (any time) or vgc@τ / vgc_text@τ (after x10score_<m>) on rotbench_noisy
#   x18_<m>_<cond>     E18 random@τ_s<k> / inverse@τ; x12_<m>_<cond> E12 vgc_kind_a/b (tables built by build_tier1)
#   x24rewrite_<m>     EASYTOOL rewrites by the large model; x24build their tables; x24_<m>_<cond> easytool and
#                      selective_context@r, all on the clean datasets
#   x16_<m>_<cond>     E16 opaque names (BFCL, MetaTool); x22_<m>_<cond> E22 retrieval (MetaTool); x14_<m>_<cond>
#                      E14 hist_* on clean RoTBench (tables from x24build)
#   x18nbuild          the large models' rotbench_noisy tables (after x10score_*; committed entries must be kept)
#   x18n_<m>_<cond>    E18/E12 conditions on rotbench_noisy; x14n_<m>_<cond> E14 on rotbench_noisy (after x18nbuild)
#   x24nrewrite_<m>    EASYTOOL rewrites of the noisy tools (every model); x24nsc Selective-Context with rotbench_noisy;
#                      x24nbuild the 7B/8B easytool tables for it; x24n_<m>_<cond> E24 on rotbench_noisy
#
# Resumable: finished condition files, checkpointed rows (<cond>.rows.tmp), scored tools and measured tools are skipped.
# <m> is `qwen` or `llama`.
#
#   nr_<m>_<cond>      next round (2026-11-15): Exp 6-14 conditions, tables from build_next_round.py and
#                      build_light_baselines.py, on the datasets campuscluster_pool.py nr_datasets gives
#
#   zsh examples/campuscluster_unit.sh base_llama_first@0.5
cd "$(dirname "$0")/.."
unit=$1
LOCK=environment.lock.campuscluster.json
export VGC_OLLAMA_SETTINGS="ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache (${VGC_SITE:-Campus Cluster}, ${VGC_GPU:-unknown GPU})"
export HF_HUB_OFFLINE=1
PY=${VGC_PY:-/usr/bin/python3}; VENV=${VGC_VENV:-.venv-baselines/bin/python}  # overridable off the cluster (offload_worker.sh)
JUDGE=$($PY -c "import json; print(json.load(open('$LOCK'))['ollama']['judge'])")
typeset -A MODEL; MODEL=(qwen qwen2.5:7b-instruct-q8_0 llama llama3.1:8b-instruct-q8_0
                         q14 qwen2.5:14b-instruct-q8_0 q32 qwen2.5:32b-instruct-q8_0 l70 llama3.3:70b-instruct-q4_K_M)
CLEAN=(metatool bfcl rotbench)
# A reply Ollama aborts because the model repeats itself ("token repeat limit reached") fails the same way on every
# rerun at temperature 0: such rows are kept, scored as wrong answers, and not counted as failed by the check.
KEEP=(--keep "token repeat limit reached")
BASE=(none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc)
VGCC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
      drop_description drop_param_description drop_optional_property)
# Experiment 10's result files: its models and conditions only (MODEL also holds E21's; the tier-1 and E14 files in
# rotbench_noisy are t1rerun's)
E10DIRS=(runs/baselines/${MODEL[qwen]//:/_}/rotbench_noisy runs/baselines/${MODEL[llama]//:/_}/rotbench_noisy)
E10FILES=(${^E10DIRS}/${^BASE}.jsonl ${^E10DIRS}/${^VGCC}.jsonl)
kind=${unit%%_*}; rest=${unit#*_}; key=${rest%%_*}; m=${MODEL[$key]}; cond=${rest#*_}
set -e -o pipefail
smoke_test() {  # <model> <dataset>
  # Smoke test first, in a scratch folder: the judge must load on this GPU and give non-constant verdicts on the atoms
  # of 2 tools of dataset $2, or no atom is judged (the judge must not change once scoring has started).
  echo "judge $JUDGE: smoke test"
  smoke=$(mktemp -d)
  $PY examples/score_vgc.py --phase regenerate --model $1 --datasets $2 --limit 2 --out $smoke
  $PY examples/score_vgc.py --phase judge --model $1 --judge-model $JUDGE --datasets $2 --limit 2 --out $smoke
  $PY - $smoke/${1//:/_} <<'PYEOF'
import json, sys
regen = {r["fingerprint"]: {tuple(a["atom"]["path"]): a["regenerated"] for a in r["atoms"]}
       for r in map(json.loads, open(sys.argv[1] + "/regenerations.jsonl"))}
rows = [json.loads(line) for line in open(sys.argv[1] + "/scores.jsonl")]
for r in rows:
  print(f"{r['name']}: {len(r['scores'])} atoms, judge failures {r['judge_failures']}")
  for j in r["judgements"][:6]:
      print(f"  {j['score']:.2f} {'/'.join(map(str, j['path']))}: {(regen[r['fingerprint']].get(tuple(j['path'])) or '')[:80]!r}"
            f" -- {(j['reason'] or '')[:140]}")
scores = [s["score"] for r in rows for s in r["scores"]]
ok = len(rows) == 2 and scores and len(set(scores)) > 1
print("judge smoke test", "passed" if ok else "FAILED")
sys.exit(0 if ok else 1)
PYEOF
  rm -rf $smoke
}
echo "=== $(date '+%F %T') unit $unit on $(hostname -s), job ${SLURM_JOB_ID:-none} (${SLURM_JOB_PARTITION:-}), ${VGC_GPU:-}"
# Exp 26: the held-out catalogue has its own benchmark files and results root (examples/fetch_heldout.py)
if [[ $kind == ho* ]]; then export VGC_DATA_ROOT=data_heldout VGC_RUNS_ROOT=runs_heldout; fi
# ToolQA end to end: its own results root; the tool schemas are scored from data_toolqa (examples/fetch_toolqa.py)
if [[ $kind == tq* ]]; then export VGC_RUNS_ROOT=runs_toolqa TOOLQA_HOME=${TOOLQA_HOME:-/scratch/sg129/toolqa_src}; fi
if [[ $kind == tqscore ]]; then export VGC_DATA_ROOT=data_toolqa; fi
case $kind in
  tqprep)
    $TOOLQA_HOME/venv/bin/python examples/toolqa_prep.py --tables
    $VENV examples/toolqa_prep.py --embeddings ;;
  tqscore)
    smoke_test $m bfcl
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets bfcl
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets bfcl
    $PY examples/score_vgc.py --phase compress --model $m --datasets bfcl
    $VENV examples/build_toolqa.py --model $m ;;
  tq) $VENV examples/run_toolqa.py --model $m --catalogue $cond --questions pilot \
        --conditions none no_desc vgc@0.8 vgc@0.5 vgc_text@0.8 vgc_kind_b last@s random@s ;;
  tqr) $VENV examples/run_toolqa.py --agent react --model $m --catalogue $cond --questions pilot \
        --conditions none no_desc vgc@0.8 vgc@0.5 vgc_text@0.8 vgc_kind_b last@s random@s ;;
  tqf)  # full run, one condition per unit: $cond is <A|B>_<condition>; resumable (<condition>.rows.tmp)
    $VENV examples/run_toolqa.py --agent react --model $m --catalogue ${cond%%_*} --questions all --conditions ${cond#*_} ;;
  hobase) $VENV examples/build_baselines.py --datasets bfcl --device cuda ;;
  hoscore)
    smoke_test $m bfcl
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets bfcl
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets bfcl
    $PY examples/score_vgc.py --phase compress --model $m --datasets bfcl
    $VENV examples/build_vgc.py --model $m --datasets bfcl
    $VENV examples/build_rule_only.py --with-base --datasets bfcl --models $m ;;
  ho) $PY examples/run_baselines.py --model $m --datasets bfcl --conditions $cond ;;
  vlscore)  # Exp 34: expansion scores of the LLMLingua-2 candidates, shard $cond of 3 (resumable)
    $PY examples/score_vgc_compress.py --model $m --judge-model $JUDGE --shard $cond/3 ;;
  vlbuild) $VENV examples/build_vgc_compress.py --models ${MODEL[qwen]} ${MODEL[llama]} ;;
  vl) $PY examples/run_baselines.py --model $m --datasets metatool bfcl rotbench --conditions $cond ;;
  gdscore)  # Exp 33: greedy deletion paths with re-scoring, shard $cond of 6 (resumable)
    $PY examples/score_vgc_greedy.py --model $m --judge-model $JUDGE --dataset bfcl --shard $cond/6 ;;
  gdbuild) $VENV examples/build_greedy.py --models ${MODEL[qwen]} ${MODEL[llama]} ;;
  gd) $PY examples/run_baselines.py --model $m --datasets bfcl --conditions $cond ;;
  base|vgc) $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $cond ;;
  score|x10score)
    smoke_test $m rotbench_noisy
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets rotbench_noisy
    $PY examples/score_vgc.py --phase compress --model $m
    $VENV examples/build_vgc.py --model $m
    # The clean datasets' outputs must not change: same scores, same τ rule, same tokenizer revision.
    $PY - runs/vgc/${m//:/_} <<'PYEOF'
import json, subprocess, sys
folder = sys.argv[1]
def committed(name):
    return subprocess.run(["git", "show", f"HEAD:{folder}/{name}"], capture_output=True, text=True, check=True).stdout
changed = subprocess.run(["git", "diff", "--name-only", "--", folder], capture_output=True, text=True).stdout.split()
bad = [f for f in changed if "rotbench_noisy" not in f and not f.endswith(("compressed_tools.json", "token_counts.json",
                                                                         "regenerations.jsonl", "scores.jsonl"))]
old, new = json.loads(committed("compressed_tools.json")), json.load(open(f"{folder}/compressed_tools.json"))
bad += [f"compressed_tools.json {c}" for c in old if any(new.get(c, {}).get(k) != v for k, v in old[c].items())]
old, new = json.loads(committed("token_counts.json")), json.load(open(f"{folder}/token_counts.json"))
bad += [f"token_counts.json {d}" for d in old if new.get(d) != old[d]]
for name in ("regenerations.jsonl", "scores.jsonl"):
    before = committed(name)
    if not open(f"{folder}/{name}", encoding="utf-8").read().startswith(before):
        bad.append(f"{name} (rows already scored changed)")
print("clean VGC outputs unchanged" if not bad else f"CLEAN VGC OUTPUTS CHANGED: {bad}")
sys.exit(1 if bad else 0)
PYEOF
    ;;
  peak) $PY examples/run_peakedness.py --model $m ;;
  t1|t1n)
    $PY examples/run_baselines.py --model $m --conditions $cond \
      --datasets $($PY examples/campuscluster_pool.py ${VGC_POOL:-/scratch/sg129/vgc-pool} datasets $unit) ;;
  e15bjudge)  # the 70B judge on the stored regenerations; enum/default atoms stay exact-match
    $PY examples/score_vgc.py --phase judge --model $m --judge-model llama3.3:70b-instruct-q4_K_M --datasets $CLEAN \
      --scores-file scores_j70b.jsonl ;;
  e11judge) $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets $CLEAN \
      --scores-file scores_k3.jsonl --samples 3 --temperature 0.7 ;;
  e15bbuild|e11build) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench ;;
  t3build) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench ;;
  t3bbuild) $VENV examples/build_dense_retrieval.py && $VENV examples/build_tier1.py --datasets metatool bfcl rotbench ;;
  e16) $PY examples/run_baselines.py --model $m --datasets bfcl metatool --conditions $cond ;;
  e22) $PY examples/run_baselines.py --model $m --datasets metatool --conditions $cond ;;
  e13contrast) $PY examples/score_contrast.py --model $m ;;
  e13build) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench ;;
  e13) $PY examples/run_baselines.py --model $m --datasets metatool --conditions $cond ;;
  e24sc) $VENV examples/build_selective_context.py ;;
  e24rewrite) $PY examples/rewrite_easytool.py --model $m ;;
  e24build) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench ;;
  e15b|e11|e24) $PY examples/run_baselines.py --model $m --datasets $CLEAN --conditions $cond ;;
  e14) $PY examples/run_baselines.py --model $m --datasets rotbench --conditions $cond ;;
  e14n) $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $cond ;;
  e21base|e21vgc) $PY examples/run_baselines.py --model $m --datasets $CLEAN --conditions $cond ;;
  x10) $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $cond ;;
  x18|x12|x24) $PY examples/run_baselines.py --model $m --datasets $CLEAN --conditions $cond ;;
  x24rewrite) $PY examples/rewrite_easytool.py --model $m ;;
  x24build) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench --models ${MODEL[q14]} ${MODEL[q32]} ${MODEL[l70]} ;;
  x16) $PY examples/run_baselines.py --model $m --datasets bfcl metatool --conditions $cond ;;
  x22) $PY examples/run_baselines.py --model $m --datasets metatool --conditions $cond ;;
  x14) $PY examples/run_baselines.py --model $m --datasets rotbench --conditions $cond ;;
  x18n|x14n|x24n) $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $cond ;;
  x24nrewrite) $PY examples/rewrite_easytool.py --model $m --datasets rotbench_noisy ;;
  ceescore)  # Exp 16 (stage 2): VGC-CEE behavioural harm for one model and dataset (noisy RoTBench in 6 shards)
    if [[ $cond == *_s<-> ]]; then $PY examples/score_cee.py --model $m --datasets ${cond%_s*} --shard ${cond##*_s}/6
    else $PY examples/score_cee.py --model $m --datasets $cond; fi ;;
  ceebuild) $VENV examples/build_cee.py --models ${MODEL[qwen]} ${MODEL[llama]} ;;
  exp16gate) $PY examples/exp16_gate.py ;;
  rulebuild)  # Exp 18-19: VGC-CEE (rule-only) tables for all 5 models; no model calls
    $VENV examples/build_rule_only.py --models ${MODEL[qwen]} ${MODEL[llama]} ${MODEL[q14]} ${MODEL[q32]} ${MODEL[l70]} ;;
  exp22build)  # Exp 22: token counts of <retriever><k>_vgc_kind_b on MetaTool, all 5 models; no model calls
    $VENV examples/build_exp22_counts.py --models ${MODEL[qwen]} ${MODEL[llama]} ${MODEL[q14]} ${MODEL[q32]} ${MODEL[l70]} ;;
  exp32fam)  # Exp 32 (RQ3): the model writes each clean tool's description from its name; the judge scores it
    $PY examples/exp32_familiarity.py --phase generate --model $m
    $PY examples/exp32_familiarity.py --phase judge --model $m --judge-model $JUDGE ;;
  exp32stats) $PY examples/exp32_familiarity.py --phase analyse ;;
  nr15score)  # Exp 15: rebuild with the clean names put back, judge, then the vgc_cn@τ tables
    $PY examples/score_clean_names.py --phase regenerate --model $m
    $PY examples/score_clean_names.py --phase judge --model $m --judge-model $JUDGE
    $VENV examples/score_clean_names.py --phase build --model $m ;;
  nr)  # next round (AnalysisVGC 10.3, 2026-11-15): the datasets examples/campuscluster_pool.py nr_datasets gives
    $PY examples/run_baselines.py --model $m --conditions $cond \
      --datasets $($PY examples/campuscluster_pool.py ${VGC_POOL:-/scratch/sg129/vgc-pool} datasets $unit) ;;
  x24nsc)  # rebuilt with rotbench_noisy; every committed entry (the clean datasets') must be kept
    $VENV examples/build_selective_context.py --datasets metatool bfcl rotbench rotbench_noisy
    $PY examples/check_tables_kept.py runs/text_baselines ;;
  x24nbuild)  # the 7B/8B easytool tables for rotbench_noisy; every committed entry must be kept
    $VENV examples/build_tier1.py --datasets metatool bfcl rotbench rotbench_noisy
    $PY examples/check_tables_kept.py runs/vgc/${MODEL[qwen]//:/_} runs/vgc/${MODEL[llama]//:/_} ;;
  x18nbuild)  # the large models' rotbench_noisy tables; every entry already committed (clean tables) must be kept
    $VENV examples/build_tier1.py --datasets metatool bfcl rotbench rotbench_noisy \
      --models ${MODEL[q14]} ${MODEL[q32]} ${MODEL[l70]}
    $PY examples/check_tables_kept.py runs/vgc/${MODEL[q14]//:/_} runs/vgc/${MODEL[q32]//:/_} runs/vgc/${MODEL[l70]//:/_} ;;
  e21score)
    smoke_test $m bfcl
    $PY examples/score_vgc.py --phase regenerate --model $m --datasets $CLEAN
    $PY examples/score_vgc.py --phase judge --model $m --judge-model $JUDGE --datasets $CLEAN
    $PY examples/score_vgc.py --phase compress --model $m --datasets $CLEAN
    $VENV examples/build_vgc.py --model $m --datasets $CLEAN ;;
  e21peak) $PY examples/run_peakedness.py --model $m --datasets $CLEAN ;;
  e21kbuild) $VENV examples/build_e21_kinds.py --models ${MODEL[q14]} ${MODEL[q32]} ;;
  e21ksbuild) $VENV examples/build_e21_kinds.py --keepstruct-only --models ${MODEL[qwen]} ${MODEL[llama]} ${MODEL[l70]} ;;
  e21k|e21ks) $PY examples/run_baselines.py --model $m --datasets bfcl --conditions $cond ;;
  e18stats) $PY examples/e18_paired.py ;;
  t1nbuild) $VENV examples/build_tier1.py --datasets metatool bfcl rotbench rotbench_noisy ;;
  t1rerun)
    T1=($($PY -c "from examples.campuscluster_pool import TIER1; print(' '.join(TIER1))"))
    setopt null_glob  # a condition not run on some dataset has no file there
    files=(runs/baselines/*/{metatool,bfcl,rotbench,rotbench_noisy}/${^T1}.jsonl)
    for attempt in 1 2 3; do
      echo "--- attempt $attempt"
      $PY examples/drop_failed_rows.py $KEEP $files || break
      for m in ${(v)MODEL}; do
        for c in $T1; do  # a run whose only rows fail again exits 1; the next attempt (or the check) sees them
          $PY examples/run_baselines.py --model $m --conditions $c --datasets $($PY -c \
            "from examples.campuscluster_pool import tier1_datasets as t; print(' '.join(t('$c') + t('$c', True)))") || true
        done
      done
    done ;;
  rerun)
    # One condition per run: a run whose only rows fail again exits 1, and must not skip the other conditions
    for attempt in 1 2 3; do  # a failed request (e.g. Ollama HTTP 500) is stored with an error; drop it, run it again
      echo "--- attempt $attempt"
      $PY examples/drop_failed_rows.py $KEEP $E10FILES || true
      for m in ${MODEL[qwen]} ${MODEL[llama]}; do
        for c in $BASE $VGCC; do $PY examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $c || true; done
      done
      $PY examples/drop_failed_rows.py --check $KEEP $E10FILES && break
    done ;;
  check)
    $PY -m unittest discover -s tests -t . 2>&1 | tail -1
    $PY examples/drop_failed_rows.py --check $KEEP $E10FILES
    files=(${^E10FILES}(N))
    [ ${#files} -eq 48 ] || { echo "expected 48 result files, found ${#files}"; exit 1; }
    $PY examples/check_environment.py --lock $LOCK >/dev/null || { echo "environment changed during the run"; exit 1; } ;;
  *) echo "unknown unit $unit"; exit 2 ;;
esac
echo "=== $(date '+%F %T') unit $unit finished"
