# TODOs: what is left, and how to finish it

Written 2026-10-26 18:10 CDT. **The noisy RoTBench run (experiment 10, dataset `rotbench_noisy`) was stopped at
18:12 on 2026-10-26 at the user's request**, to free the Mac for another project; the Ollama server was stopped too.
Nothing is running for this project now. Resume it with section 0, then section 1.

Everything else is finished and pushed: MetaTool at 1,000 queries, BFCL at all 600 items, clean RoTBench at 175
tasks, every condition for both models, VGC scoring and peakedness, and the write-up. [PLAN.md](PLAN.md) summarises
what has been run.

## The rule: one experimental setting

Every committed result was produced with a single setting, recorded in [environment.lock.json](environment.lock.json):

| What | Pinned value |
|---|---|
| Machine | Apple M5 Pro, 24 GB (macOS 26.6.1) |
| Ollama | 0.40.8, served with `OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2 OLLAMA_KEEP_ALIVE=30m`, f16 KV cache (`OLLAMA_KV_CACHE_TYPE` unset) |
| Models (Ollama digests) | `qwen2.5:7b-instruct-q8_0` 2d9500c9…, `llama3.1:8b-instruct-q8_0` b158ded7…, judge `qwen3.5:4b` 7f3251fa… |
| Python | `/usr/bin/python3` 3.9.6 (standard library only) for the runs; `.venv-baselines` Python 3.12.15 with [requirements-baselines.txt](requirements-baselines.txt) (transformers 4.49.0, llmlingua 0.2.2, torch 2.14.1) for tokenizers and LLMLingua-2 |
| Tokenizers | Hugging Face revisions pinned in the lock file; loaded offline (`HF_HUB_OFFLINE=1`) |
| Decoding | temperature 0, seed 0, context 8,192, 4 concurrent requests, 64 / 512 output tokens (in `vgc/config.py`, committed) |
| Code and data | the committed branch `shashwat_baselines`, unmodified |

**A run may be started or resumed only where `python3 examples/check_environment.py` passes.** It compares the live
machine with the lock file (chip, Ollama version, server settings, model digests, Python and package versions,
tokenizer revisions, branch, no unpulled commits, no local changes to `vgc/`, `examples/`, `data/`) and exits with
status 1, naming each difference. `examples/run_rotbench_noisy.sh` runs it first and stops if it fails.

Why the machine is part of the setting: greedy decoding is deterministic on one machine and build, but the kernels
differ between chips and backends (the judge, for example, runs on Ollama's MLX runner, which exists only on Apple
silicon). Rows from another machine could differ from the rows already committed, and the two would be mixed in one
table. So do not resume elsewhere by loosening the check. If the Mac is not available, results from another machine
are a **new experiment**: write a new lock file, rerun every condition that is compared (at least `none` and the
baselines on the same dataset) on that machine, and report it separately.

Do not edit `environment.lock.json` to make the check pass.

## 0. Before you start: fetch, install, check

**Only one run at a time,** and only when the Mac is free: it is shared with other projects, which were given priority
on 2026-10-26. Check that no other job is using Ollama or the GPU (`pgrep -fl "ollama|python"`, Activity Monitor)
before starting.

### 0.1 Fetch the existing results first

Every result so far is on GitHub; start from them, never from an old local copy.

```sh
git clone https://github.com/ShashwatGPT/CS546_Project.git && cd CS546_Project    # or, in an existing clone:
git fetch origin && git checkout shashwat_baselines && git pull --ff-only
git log --oneline -15     # which stages are already pushed; the commit messages name them
```

### 0.2 Install (only on a fresh setup of the pinned Mac; the current Mac already has all of this)

No API keys or tokens are needed: the models, benchmarks and tokenizers are public and ungated. Do not put any key
in the repo.

| Tool | Version | How |
|---|---|---|
| Xcode Command Line Tools | provides `/usr/bin/python3` 3.9.6, `git`, `curl` | `xcode-select --install` |
| Homebrew | any | https://brew.sh |
| uv | any (0.13.5 used) | `brew install uv` |
| Ollama | **0.40.8 exactly** | `brew install ollama`, then `ollama --version`; if Homebrew gives another version, install the v0.40.8 release from github.com/ollama/ollama/releases instead |

```sh
# 1. The Ollama server, with the pinned settings (refuses another version or an already running server):
zsh examples/start_ollama.sh

# 2. The models. Section 0.3 checks their digests: a tag can move to a newer file.
ollama pull qwen2.5:7b-instruct-q8_0
ollama pull llama3.1:8b-instruct-q8_0
ollama pull qwen3.5:4b

# 3. The Python environment for tokenizers and LLMLingua-2, pinned package by package:
uv python install 3.12.15
uv venv --python 3.12.15 .venv-baselines
uv pip install --python .venv-baselines/bin/python -r requirements-baselines.txt

# 4. The tokenizers (and the LLMLingua-2 model) at the pinned revisions; runs then load them offline:
.venv-baselines/bin/python - <<'EOF'
import json
from pathlib import Path
from huggingface_hub import snapshot_download
for repo, rev in json.load(open("environment.lock.json"))["hf_revisions"].items():
    patterns = None if "llmlingua" in repo else ["*.json", "*.model", "*.txt"]  # tokenizer files only, except LLMLingua-2
    snapshot = Path(snapshot_download(repo, revision=rev, allow_patterns=patterns))
    (snapshot.parent.parent / "refs").mkdir(exist_ok=True)
    (snapshot.parent.parent / "refs/main").write_text(rev)  # offline loading by name reads refs/main
EOF
```

If a pulled model's digest differs from the lock file, stop: the file under that tag is no longer the one the results
were produced with, and using it would change the setting.

Pushing results needs your own GitHub login for the repo (for example `gh auth login`, or an SSH key). Keep it in your
git credential store, never in a file in the repo; `.gitignore` excludes `.env*`, `*.key`, `*.pem`, `*secret*` and
`*credentials*` as a safeguard.

### 0.3 Check

```sh
zsh examples/start_ollama.sh                   # if the server is not running yet
python3 -m unittest discover -s tests -t .     # 193 tests, offline
python3 examples/check_environment.py          # must end with "Environment matches environment.lock.json."
```

## 1. Experiment 10: noisy RoTBench (`rotbench_noisy`), running on Campus Cluster

**Since 2026-10-28 this runs on Campus Cluster, not the Mac** (user's decision). It runs only the work that is not
done; the Mac's 9 Qwen files are kept as final. Results go into the same `runs/` folder. This is a mixed setting:
Mac rows and cluster rows sit side by side, on several GPU types, and every cluster run records its node, partition
and GPU in `run_meta.json`. The noisy tools' atoms are judged by `qwen3.5:4b-nvfp4` on CUDA, while the clean tools'
atoms were judged by the Mac's `qwen3.5:4b` on Metal; each score row records the judge tag. Each model's scoring runs
on H100 only.

- **How it runs:** 45 work units (2 scoring, 13 baselines, 26 VGC conditions, 2 peakedness, failed-row rerun, final
  check), handed out by `examples/campuscluster_pool.py` to a pool of 1-GPU Slurm jobs
  (`examples/campuscluster_worker.sbatch`, account `ag175-ic`, partitions `IllinoisComputes-GPU,secondary`, any GPU of
  at least 40 GB). About 8 jobs are kept waiting in the queue. A preempted or timed-out unit is re-claimed and resumes
  per row and per tool. Each finished unit is committed and pushed (deploy key on the cluster).
- **Setting:** `environment.lock.campuscluster.json`, checked by `python3 examples/check_environment.py --lock
  environment.lock.campuscluster.json`. Notes and unit logs: `runs_campuscluster/README.md`,
  `runs_campuscluster/logs/units/`.
- **Scoring safety:** a scoring unit fails, and is not marked done, unless every clean-benchmark table stays
  byte-identical and the atom caches are only appended to.
- **Estimate:** 10–25 GPU-hours; first jobs expected about 22:10 CDT on Oct 28.

The rest of this section describes the Mac runner, which stays the way to finish the experiment on the Mac.


RoTBench's slight, medium, heavy and union levels, first and third turn: 1,225 tasks (735 first-turn, 490 third-turn),
24 conditions per model, a separate dataset so the clean results do not change. Data, loader, baseline tables and token
counts are committed (37b020e). One condition takes about 45–60 min per model: every noisy task has its own tool
list, so Ollama cannot reuse its prompt cache.

Everything is done by one resumable script, committed as
[examples/run_rotbench_noisy.sh](examples/run_rotbench_noisy.sh). To start or resume it, after section 0:

```sh
nohup caffeinate -is zsh examples/run_rotbench_noisy.sh > runs/logs/rotbench_noisy.log 2>&1 &
```

It skips finished condition files and already scored tools, so it continues where the last push stopped. It runs the
same commands, with the same arguments, as the run that was stopped.

Watching and stopping it:

```sh
grep -E "^===|rotbench_noisy/|Traceback|push skipped|summary failed" runs/logs/rotbench_noisy.log | tail   # progress
pkill -f run_rotbench_noisy.sh; pkill -f "examples/run_baselines.py|examples/score_vgc.py|examples/run_peakedness.py"
pkill -f "ollama serve"                                                         # stop, e.g. to free the Mac
```

Stopping loses at most the condition in progress (and, in stage 2, any scoring not yet pushed); resuming is the same
`nohup` command. Every line `qwen… rotbench_noisy/<condition>: cf=… errors=0 …s` is one finished condition.

Status when stopped (18:12, Oct 26): Qwen has 9 of its 11 baseline conditions, committed (2b227fb). Qwen's
`llmlingua2@0.25` was in progress and is lost (a condition file is written only when it finishes), so a resume starts
with Qwen's `llmlingua2@0.25` and `no_desc`. Nothing else has run.

- [x] **Stage 1: baselines.** `none`, first-k, last-k and LLMLingua-2 at r = 0.75, 0.5, 0.25, and `no_desc`; 11
      conditions per model, about 9–10 h per model. Pushed as "Noisy RoTBench (1,225 tasks): baselines for <model>".
- [x] **Stage 2: VGC scoring of the 5,718 new tool schemas** (about 49,600 atoms; about 16 h per model, the longest
      stage): regenerate, judge, compress, then token counts. Pushed as "Score VGC atoms for the noisy RoTBench tools
      (<model>)". Regenerations and judge scores are appended one tool per line and resumed per tool, but are only
      pushed when a model's scoring finishes; work after the last push is redone if the run moves.
- [x] **Stage 3: VGC conditions.** `vgc@τ` and `vgc_text@τ` for τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5}, and
      `drop_description`, `drop_param_description`, `drop_optional_property`; 13 per model, about 11–13 h per model.
      Pushed as "Noisy RoTBench (1,225 tasks): VGC conditions for <model>".
- [x] **Stage 4: name peakedness of the noisy tools** (about 4–5 h per model; only used for RQ3). Pushed as "Add name
      peakedness for the noisy RoTBench tools".
- [x] **Stage 5: rerun failed requests.** A request that failed (an Ollama HTTP 500, for example) is stored with an
      `error`, scores 0, and its file counts as finished. `examples/drop_failed_rows.py` removes such rows, and the
      tasks are run again, up to three times. Known so far: Qwen, `last@0.5`, task `rotbench_heavy_57`.
- [x] **Stage 6: check.** Tests pass; 48 result files with 1,225 rows each and no failed rows
      (`python3 examples/drop_failed_rows.py --check runs/baselines/*/rotbench_noisy/*.jsonl`); the environment still
      matches the lock file. The log then ends with `=== <time> done`.

Remaining time from the stopping point, run without interruption: about 3 days (stages 1–4 about 70 h, stage 5
minutes).

## 2. Analysis and write-up (after section 1)

Done 2026-11-12 (branch `noisy-by-level`), RQ3 included: `examples/rotbench_noise.py` writes
`runs/baselines/rotbench_noisy_by_level.csv` and `rotbench_noise_robustness.csv`; the findings are in README.md under
"Robustness: noisy RoTBench". Experiment 10 itself finished on Campus Cluster on 2026-10-29 (stages 1–6 below).

- [x] **Report noisy RoTBench by noise level and by turn.** `summarize_baselines.py` has `by_turn` for clean RoTBench
      only. Add the same table for `rotbench_noisy`, split by level (the category starts with the level, e.g.
      `heavy/TG`, `heavy/turn3/TG`) and by turn, each against `none` on the same subset, with paired bootstrap CIs and
      McNemar p-values.
- [x] **Answer the robustness question:** does compression cost more on noisy schemas than on clean ones? Compare each
      condition's Δ on `rotbench_noisy` with its Δ on `rotbench` (same turn), per model. Slight, medium and heavy hold
      two noisy copies of each clean item and union one, so noisy and clean tasks are related.
- [x] **RQ3 with the noisy tools:** (done 2026-11-12: reported separately, never pooled; README RQ3) say whether they are pooled with the clean tools or reported separately. Their
      names are deliberately perturbed, so peakedness is expected to fall.
- [x] **Update README.md, METRICS.md, runs/README.md** (add family 10, noisy RoTBench, with its dates; remove "noisy
      levels" from the future-work list), CODE_OVERVIEW.md (`rotbench_noisy`, `examples/extend_rotbench_noisy.py`,
      `examples/run_rotbench_noisy.sh`, `examples/check_environment.py`) and PLAN.md. Check every number against the
      tables, then commit and push.

## 3. Open questions (not started)

- [x] **Why does compression hurt on third-turn tasks whatever it removes?** (answered 2026-11-12: the higher
      accuracy under `none` on the third turn, not extra fragility; P(lost | right) is not higher on the third turn in
      any model or dataset. `examples/third_turn_failures.py`, `runs/baselines/third_turn_rates.csv`, README RQ2.) On clean third-turn tasks 44 of 46
      compressed conditions are below `none`, by about the same amount for light compression and for no descriptions
      (McNemar p 0.035–0.07). Look at the replies: does any change to the schema make the model repeat or abandon the
      earlier calls in the history? The noisy third-turn results (490 tasks) will give more data.
- [ ] Calibrate the semantic judge against human labels, and make it stricter on enum values and enumerations.
- [ ] The rest of the "To do" list in README.md (production `Compressor`/`SchemaCache`, more atom kinds, MCP and
      Anthropic schema keys, coarse-to-fine scoring, marker styles, pySBD, the joint beam).

Any new experiment from this section uses the same setting (section "The rule") unless it is reported as a separate
experiment with its own lock file.

## 3b. Experiment plan for the paper (updated 2026-10-28)

Goal: defend two claims. **C1**: what the target model can rebuild is safe to delete. **C2**: that redundancy depends on
the model. Then show generality (C3: model size) and usefulness (C4). Everything runs on Campus Cluster, in this order.
Novelty and the reviewer-style assessment are on the status page.

**Running**

| Id | What | Why it is needed |
|---|---|---|
| E18 | Random deletion (3 seeds) and lowest-score-first, at VGC's savings (±0.1 pp) | Without it, the BFCL win could come from which kinds VGC may delete, not from the verifier (C1) |
| E20 | Each model on the other model's VGC schemas, compared at matched savings | Tests C2, the most novel claim; free, since both models' scores exist |
| E12 | Kind-aware VGC (never enums or optional content) | Removes the losses that full VGC takes on BFCL; the practical operating point (C4) |
| E15 | 200 atoms labelled by two people; κ against the judge | The judge is the weakest link; reviewers will ask |
| E15b | Re-judge every clean atom with Llama-3.3-70B, then rerun `vgc@τ` on its scores | Shows the conclusions hold with a stronger judge from another model family (the current judge is a Qwen) |
| E21 | Qwen2.5-14B, Qwen2.5-32B, Llama-3.3-70B: scoring, baselines, VGC, clean datasets | Two 7-8B models are too narrow; tests whether larger models need less schema (C3) |
| E24 | EASYTOOL-style rewrite by the target model; Selective-Context | The prior methods reviewers will name, at matched savings |
| E11 | Judge scores averaged over 3 samples, then re-sweep τ | The τ grid collapses to three points; costs re-judging only |
| E13 | Contrastive verifier on MetaTool (keep an atom unless the model still picks the right tool among the 5 most similar) | VGC loses on MetaTool; a fix or an explained limit, not an unexplained loss |
| E14 | Leave the schemas of tools already called in the history uncompressed (RoTBench third turn, clean and noisy) | Tests the third-turn fragility; noisy RoTBench adds 490 third-turn tasks for power |
| E16 | Opaque tool names (`tool_k`) on BFCL and MetaTool | RQ3 is near-null; this either shows a causal effect or justifies cutting RQ3 to a paragraph |
| E22 | BM25 top-k tool retrieval (k = 5, 10) with and without `vgc_text@0.8` on MetaTool: tokens, latency, accuracy | Positions VGC as a complement to tool gating (70-97% savings elsewhere), not a competitor |
| exp 10 | Noisy RoTBench (running) | C5, robustness; more third-turn data |

**Not running, and why**

| What | Why not |
|---|---|
| E17 stacking with LLMLingua-2 | E22 already makes the complementarity point, with a more realistic partner |
| E19 single-atom interventions | E18's lowest-score-first control tests the same link at far lower cost |
| E23 embedding or exact-match verifier | E15b (stronger judge) answers "does it depend on the judge" more convincingly |
| API model (GPT-4.1-mini or others) | No keys or budget; the 70B open model covers scale; out of scope since Oct 25 |
| Real MCP catalogue | Needs data collection; E22 on MetaTool's 199 tools makes the point |
| Soft-token compression (Xu et al., ACL Findings 2024) | Needs a trained compressor and model internals; a different output type. Compare in related work |
| TSCG schema compilation | Format-level and model-agnostic, so it complements VGC; compare in related work |
| A fourth benchmark (API-Bank, τ-bench) | The three cover selection, arguments and multi-turn; spend compute on models instead |

**Analysis rules:** paired CIs with Holm correction across conditions; E18 and E20 compared at matched savings;
report prompt tokens and latency, not only schema tokens; release scores, compressed schemas and code.

- [ ] Tier 1 (E18, E20, E12 code merged in 2867bfc; E15 sheet ready): run on Campus Cluster.
- [ ] E15: two annotators label `runs/labels/e15_sheet.csv`.
- [ ] Tier 2, in order: E21, E15b, E24, E11, E13.
- [ ] Tier 3, in order: E14, E16, E22.

## 4. How every committed result was produced (for reference; do not rerun)

`data/` (samples, baseline tables, token counts) and the result files are committed and are part of the setting.
Do not regenerate them: LLMLingua-2 and a newer upstream file could give different tables, and every committed row was
computed from the committed tables. The order in which they were made, for provenance:

| Step | Command | Produced |
|---|---|---|
| 1 | `python3 examples/fetch_benchmarks.py` | first samples: 300 MetaTool queries, 300 BFCL items, 105 RoTBench first-turn tasks |
| 2 | `.venv-baselines/bin/python examples/build_baselines.py` | `data/baselines/` tables for those samples |
| 3 | `zsh examples/run_all.sh` | experiments 1–6 (baselines, VGC scoring and conditions, peakedness, text-only VGC, ablations) |
| 4 | `.venv-baselines/bin/python examples/extend_metatool.py`, then `run_baselines.py` for MetaTool | experiment 7 (1,000 queries) |
| 5 | `.venv-baselines/bin/python examples/extend_bfcl.py`, then VGC scoring, peakedness and the 26 BFCL conditions | experiment 8 (600 items) |
| 6 | `.venv-baselines/bin/python examples/extend_rotbench.py`, then the same for RoTBench | experiment 9 (175 tasks) |
| 7 | `.venv-baselines/bin/python examples/extend_rotbench_noisy.py`, then `examples/run_rotbench_noisy.sh` | experiment 10 (noisy, 1,225 tasks) |

Each `extend_*` script checks that the items and table entries already evaluated are unchanged. runs/README.md has
the dates and details of each experiment. Do not use `run_all.sh` to resume experiment 10: its plain
`run_baselines.py --model …` now also covers `rotbench_noisy`, in a different order from section 1.

## Out of scope (decided)

- GPT-4.1-mini: dropped by the user; conclusions cover 7–8B open models only (runs/README.md, "Scope decisions").
