# PLAN: what has been run, and how it is implemented

Status on 2026-10-26, 18:30 CDT, branch `shashwat_baselines` of github.com/ShashwatGPT/CS546_Project.

**To install, run or resume anything, follow [TODOs.md](TODOs.md).** It has the install steps, the exact commands and
what is left. Every result was produced with one setting, pinned in [environment.lock.json](environment.lock.json):
`python3 examples/check_environment.py` must pass before any run is started or resumed.

Other documents: results and the method in [README.md](README.md), metric definitions in [METRICS.md](METRICS.md),
a file-by-file map of the code in [CODE_OVERVIEW.md](CODE_OVERVIEW.md), and the record of each run (dates, sizes,
caveats, scope decisions) in [runs/README.md](runs/README.md).

## 1. The project

Agents resend every tool's JSON schema with every request, and the schemas take up a large share of the prompt.
Verifier-gated compression (VGC) deletes a piece of a schema only if the model can put it back. Each deletable piece
(an *atom*) is hidden, the target model regenerates it closed-book from the rest of the schema, a judge scores the
reconstruction from 0 to 1, and every atom whose score is at least the threshold τ is deleted. Lower τ deletes more.
Scores are computed once per model, so sweeping τ costs no further model calls.

| RQ | Question | Evidence |
|---|---|---|
| RQ1 | Which schema components can be removed with accuracy unchanged? | judge fidelity per atom kind; accuracy ablations `drop_<kind>` |
| RQ2 | How does accuracy change as compression gets more aggressive (lower τ), against the baselines? | VGC at five τ against first-k, last-k, LLMLingua-2 and no descriptions, on three benchmarks; paired CIs, matched savings, Pareto frontier |
| RQ3 | At a fixed accuracy, are a tool's achievable savings related to how familiar its name is? | name peakedness against per-tool savings@A |

## 2. Setup

| | |
|---|---|
| Target models | Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, Q8_0 GGUF, served by Ollama 0.40.8 |
| Judge | `qwen3.5:4b`, thinking off, direct JSON score |
| Machine | Apple M5 Pro, 24 GB, macOS 26.6.1 |
| Decoding | temperature 0, seed 0, context 8,192 tokens, at most 64 output tokens (MetaTool) or 512 (BFCL, RoTBench), 4 concurrent requests |
| Token counts | each target model's own Hugging Face tokenizer, at pinned revisions |
| Out of scope | GPT-4.1-mini (closed weights; dropped by decision) |

| Benchmark (dataset name in code) | Tasks | Tool schemas | Main metric |
|---|---|---|---|
| MetaTool (`metatool`) | 1,000 queries over one 199-tool catalog | 199 | tool selection |
| BFCL v3 (`bfcl`) | all 600 simple and multiple items | 753 | argument accuracy (BFCL's AST rules) |
| RoTBench Clean (`rotbench`) | 175 (105 first-turn, 70 third-turn) | 318 | content filling (CF), pooled and by turn |
| RoTBench noisy (`rotbench_noisy`) | 1,225 (slight, medium, heavy, union × first and third turn) | 5,718 more | content filling |

## 3. Conditions

| Group | Condition | What happens to the schemas |
|---|---|---|
| Reference | `none` | unchanged |
| | `no_desc` | every description removed (names and the call contract only); the floor of description compression |
| Baselines | `first@r`, `last@r` | keep the first or last share r of each description's tokens (Qwen2.5 tokenizer for every model, so all models see the same schemas) |
| | `llmlingua2@r` | LLMLingua-2 (`xlm-roberta-large-meetingbank`) at rate r |
| VGC | `vgc@τ` | delete every atom whose reconstruction scored ≥ τ (descriptions, sentences, enums, enum values, defaults, optional-property content) |
| | `vgc_text@τ` | the same scores, but only description text may be deleted, the content the baselines edit |
| RQ1 ablations | `drop_<kind>` | every atom of one kind deleted, no τ gate |

r ∈ {0.75, 0.5, 0.25}; τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5}. Ablation kinds: BFCL `description`, `param_description`,
`optional_property`, `enum`, `default`; RoTBench `description`, `param_description`, `optional_property`. Each model
runs 16 conditions on MetaTool (no `vgc_text` or ablations: its tools have descriptions only), 26 on BFCL and 24 on
each RoTBench dataset. No condition ever touches the call contract (tool name, property keys and types, `required`),
so every compressed schema still describes the same valid calls.

## 4. Implementation

The library `vgc/` uses only the Python standard library. Scripts in `examples/` drive the runs; the two that need
`transformers`/`llmlingua` (`build_baselines.py`, `build_vgc.py`, and the `extend_*.py` scripts) run in
`.venv-baselines`. All settings are in `vgc/config.py` (`HYPERPARAMETERS`).

### 4.1 Data (`data/`, committed)

- `examples/fetch_benchmarks.py` downloads each benchmark from a pinned upstream revision, checks its hash and writes
  the samples; `data/<benchmark>/provenance.json` records source URL, revision, hashes and sampling rule. The later
  extensions add to these without changing evaluated items (each script checks): `extend_metatool.py` (300 → 1,000
  queries, seed 1), `extend_bfcl.py` (300 → all 600), `extend_rotbench.py` (third turn), `extend_rotbench_noisy.py`
  (the noisy levels as a separate dataset).
- `vgc/benchmarks.py` turns each sample into `Task`s (id, tools, query, gold answer, and for RoTBench the system-prompt
  frame and the conversation history). RoTBench ids are `rotbench_<i>` and `rotbench_t3_<i>`; noisy ids add the level
  (`rotbench_heavy_<i>`, `rotbench_t3_heavy_<i>`), and the category starts with it (`heavy/TG`, `heavy/turn3/TG`).
- `examples/build_baselines.py` precomputes, once, every baseline-compressed description
  (`data/baselines/compressed_text.json`) and the schema and prompt token counts for every task and condition with
  each model's tokenizer (`data/baselines/token_counts.json`). LLMLingua-2 runs on MPS; inputs on which it fails are
  kept unchanged and logged in `data/baselines/provenance.json`. These tables are part of the setting: the runs read
  them instead of recompressing, so every model sees exactly the same baseline schemas.

### 4.2 VGC scoring (`examples/score_vgc.py`, per target model)

1. **Atomize** (`vgc/tool_schema.py`, `vgc/tool_atomizer.py`). A tree of atoms per schema: tool description and its
   sentences, parameter descriptions and their sentences, enums and their values, defaults, optional properties. A
   component gets children only if it has two or more parts.
2. **Regenerate** (`--phase regenerate`). For each atom, `mask` hides it behind `[MASK:<kind>]`, keeping the first 15%
   of a text atom's words as a hint; `LocalToolCaller.regenerate_closed_book` asks the target model to rebuild it with
   the closed-book prompt in `vgc/prompts.py`. Output: `runs/vgc/<model>/regenerations.jsonl`, one line per tool.
3. **Judge** (`--phase judge`). `FidelityJudge` scores each rebuild: exact match for enums, enum values and defaults;
   field coverage for optional properties; the LLM judge `qwen3.5:4b` for text. Output: `scores.jsonl`. A rebuild that
   cannot be parsed, or a judge reply that cannot be scored, scores 0, so the atom is kept (the conservative outcome).
   The two phases are separate so the target model and the judge never share GPU memory.
4. **Compress** (`--phase compress`, no model calls). `deletions_at(scores, τ)` (`vgc/core.py`): an atom passes if its
   own score ≥ τ; only the coarsest passing atoms are deleted, and a parent whose children all pass but which fails
   itself keeps its weakest child. `delete` removes passing atoms wholly. Writes `compressed_tools.json` with the
   `vgc@τ`, `vgc_text@τ` and `drop_<kind>` schemas, plus per-kind and per-tool atom tables.
5. **Count tokens** (`examples/build_vgc.py`): `runs/vgc/<model>/token_counts.json`.

Both model phases skip tools already in their output, so they resume after an interruption.

### 4.3 Downstream evaluation (`examples/run_baselines.py`)

For each (model, dataset, condition) it applies the condition to every task's tools, builds the benchmark's own
prompt (`messages` in `vgc/benchmarks.py`; third-turn RoTBench tasks add the earlier turns as assistant and tool
messages), sends it to Ollama's native API (`OllamaChatClient` in `vgc/local.py`), and scores the reply:

- **MetaTool:** the selected tool name.
- **BFCL:** function name and arguments with BFCL's AST matching rules (allowed values, optional parameters,
  string normalisation, int/float rules, call count).
- **RoTBench:** tool selection (TS), parameter identification (PI) and content filling (CF), as in RoTBench's own
  `evaluate.py`; an empty gold action input scores 0, as upstream.

Each task becomes one row in `runs/baselines/<model>/<dataset>/<condition>.jsonl`: the metrics, the reply, any request
error, server token counts and timings, and the schema and prompt token counts. A file is written atomically when its
condition finishes; tasks already in it are kept, so a grown sample runs only the new tasks and an interrupted run
loses at most the condition in progress. `run_meta.json` records, per run, the Ollama version, model digest, machine,
git commit and settings.

### 4.4 Peakedness (`examples/run_peakedness.py`, `vgc/peakedness.py`)

For each tool, the model sees its definition with the name removed and is asked to name it: one greedy answer and
N = 32 samples at temperature 0.4. Peakedness is the share of samples within normalised edit distance 0.2 of the
greedy answer; name agreement is the share within 0.2 of the real name. Output: `runs/peakedness/<model>.jsonl`.

### 4.5 Analysis

- `examples/summarize_baselines.py` → `runs/baselines/summary.{md,csv,json}`: accuracy and Δ against `none` with a
  paired 95% bootstrap interval (10,000 resamples) and an exact McNemar p-value, schema and prompt tokens saved,
  latency and throughput, parse and hallucination rates, RQ1 ablations, RQ2 matched-savings comparisons, Pareto
  frontier and monotonicity, RoTBench by turn, BFCL failure kinds.
- `examples/rotbench_noise.py` → `runs/baselines/rotbench_noisy_by_level.csv` (noisy RoTBench per level × turn against
  `none`, Holm per model, level and turn) and `rotbench_noise_robustness.csv` (noisy minus clean change against
  `none`, per clean task, sign-flip p, Holm per model and turn; `noise_cost` rows for `none`).
- `examples/third_turn_failures.py` → `runs/baselines/third_turn_rates.csv` (P(lost | right under `none`) and
  P(gained | wrong) per turn, with a task-bootstrap interval for the turn difference) and `third_turn_failures.csv`
  (each third-turn reply classified: repeat_call, stops_early, keeps_going, repeat_tool, wrong_tool, wrong_args, unparsed).
- `examples/summarize_vgc.py`: rotbench_noisy tools are reported separately from the clean tools in RQ3 (never pooled).
- `examples/plot_baselines.py` → `runs/baselines/accuracy_vs_savings.png`.
- `examples/summarize_vgc.py` → `runs/vgc/summary.md`, `rq3_tools.csv`, `rq3_savings_at_accuracy.csv`: scoring cost,
  RQ1 fidelity per kind, RQ3 savings@A (the largest saving at which a tool's tasks keep A × their accuracy under
  `none`, A ∈ {1.0, 0.9}) against peakedness, Spearman ρ with bootstrap intervals.
- Statistics live in `vgc/stats.py`; 199 offline tests in `tests/` (no server or model download needed).

### 4.6 Orchestration and reproducibility

- `examples/run_all.sh` ran experiments 1–6; `examples/run_rotbench_noisy.sh` runs experiment 10. Each step is
  resumable, and each stage commits and pushes its results.
- `environment.lock.json` pins the machine, Ollama version and server settings, model digests, Python and package
  versions (`requirements-baselines.txt`) and tokenizer revisions. `examples/check_environment.py` refuses to run on
  any difference, an unpulled commit or local changes to `vgc/`, `examples/` or `data/`. `examples/start_ollama.sh`
  starts the server with the pinned settings.
- `examples/drop_failed_rows.py` removes rows whose request failed so they are run again.
- No credentials are needed: the models, benchmarks and tokenizers are public and ungated. Pushing needs your own git
  login; never commit a token (`.gitignore` excludes `.env*`, `*.key`, `*.pem`, `*secret*`, `*credentials*`).

## 5. Everything run so far

| # | Experiment | Size | Status |
|---|---|---|---|
| 1 | Baselines (11 conditions × 3 benchmarks × 2 models) | 66 result files | done |
| 2 | VGC scoring: regenerate every atom, then judge it | 8,597 atoms over 1,270 schemas, per model | done |
| 3 | VGC downstream (5 τ × 3 benchmarks × 2 models) | 30 result files | done |
| 4 | Text-only VGC (5 τ × BFCL, RoTBench × 2 models) | 20 result files | done |
| 5 | RQ1 accuracy ablations | 16 result files | done |
| 6 | Name peakedness (1 greedy + 32 sampled names per tool) | 1,270 tools × 2 models | done |
| 7 | MetaTool grown from 300 to 1,000 queries | 32 files, 1,000 rows each | done (Oct 25) |
| 8 | BFCL grown from 300 to all 600 items, 262 new schemas scored | 52 files, 600 rows each | done (Oct 25) |
| 9 | RoTBench grown from 105 to 175 tasks (third turn) | 48 files, 175 rows each | done (Oct 26, 02:33) |
| 10 | RoTBench noisy levels: 24 conditions × 2 models, 5,718 new schemas scored | 48 files, 1,225 rows each | done (9 files on the Mac, Oct 26; the other 39 on Campus Cluster, final check Oct 29, 10:37) |

**Totals (experiments 1–10).**

| | Done |
|---|---|
| Downstream result files | 132 clean + 48 noisy = 180 |
| Evaluated model requests (one per task and condition) | 71,600 clean + 58,800 noisy = 130,400 |
| VGC atom regenerations (per model) | 58,164 over 6,988 schemas (8,597 clean + 49,567 noisy) |
| VGC judge calls (per model) | 5,886 (Qwen), 6,131 (Llama) for the clean schemas, more for the noisy ones (`runs_campuscluster/`) |
| Peakedness | 6,988 tools × 2 models |

Every result file is complete (every task present). Nine replies in experiment 10 (2 Qwen, 7 Llama), and some clean
ones, fail on every rerun because the model repeats itself until Ollama aborts. They are kept and scored wrong
(`runs_campuscluster/README.md`). Later experiments on Campus Cluster (TODOs.md, 3b: E11–E24 and the larger models)
are not counted here; see `runs_campuscluster/README.md`.

## 6. Experiment 10: stopped on the Mac, finished on Campus Cluster

From 2026-10-28, Campus Cluster ran only the missing work (39 files, scoring and peakedness) into the same `runs/`
folder, on mixed GPUs, by the user's decision. It finished on 2026-10-29 (final check 10:37). See [TODOs.md](TODOs.md), section 1, and `runs_campuscluster/README.md`.
The Mac's history follows.


Started 2026-10-26 10:11 on the Mac and stopped at 18:12 the same day at the user's request, to free the Mac for
another project. About 50 min per condition and model, because every noisy task has its own tool list and Ollama
cannot reuse its prompt cache. Resume with TODOs.md.

| Stage | What | Status when stopped (18:12, Oct 26) | Time left |
|---|---|---|---|
| 1 | 11 baseline conditions per model | Qwen 9 of 11; Llama not started | about 11 h |
| 2 | VGC scoring of the 5,718 noisy schemas | not started | about 32 h |
| 3 | 13 VGC conditions per model | not started | about 22 h |
| 4 | Peakedness of the noisy tools | not started | about 9 h |

Qwen so far (content filling): no compression 0.213 (0.297 on clean RoTBench); r = 0.75 baselines 0.186–0.203;
r = 0.5 0.170–0.189; r = 0.25 0.162–0.167.

## 7. Headline results so far (clean benchmarks)

- **RQ1.** On BFCL, tool descriptions are redundant: removing them all saves 11% of schema tokens with no change in
  accuracy. Parameter descriptions, optional-property content and enums are not (−0.03 to −0.17).
- **RQ2.** On BFCL, text-only VGC is above every baseline at matched savings and on the Pareto frontier from 14% to 31%
  saved. On MetaTool, VGC loses to the baselines at high compression. On RoTBench, first-turn tasks show no significant
  loss up to 23% saved, but on third-turn tasks almost every compressed condition is 3–10 points lower, whatever the
  saving (a lead to investigate, p 0.035–0.07).
- **RQ3.** Name peakedness predicts savings only weakly on MetaTool (ρ ≈ 0.15–0.18) and not on BFCL (ρ ≈ 0.0–0.08).
- **Robustness (noisy RoTBench, experiment 10).** The noise alone costs 13–21 points on third-turn tasks for every
  model. Light VGC (τ ≥ 0.8, 5–9% saved) stays within noise on noisy schemas. Compression does not cost significantly
  more on noisy schemas than on clean ones: 1 of 316 paired rows is significant after Holm, and that one comes from a
  gain on clean tasks. The third-turn weakness reappears on noisy tasks, but smaller: 38 of 46 conditions are below no
  compression, with a median of −2.9 points.
- **Third-turn effect, explained.** Compression is no more likely to break a correct third-turn task than a correct
  first-turn one. Third-turn tasks lose more because more of them start out right (`third_turn_rates.csv`).
- **RQ3, noisy tools (reported separately).** Peakedness is unchanged by the noise, but name agreement halves
  (0.08 vs 0.17–0.19). The link to savings is as weak as on clean tools (ρ ≈ 0.07–0.13).

## 8. Next

Toward ACL: the experiment plan (what runs, what does not, and why) is [TODOs.md](TODOs.md), section 3b. The must-have
experiments come first: E18 random control, E20 cross-model transfer, E12 kind-aware VGC, E15 and E15b judge validation.

See [TODOs.md](TODOs.md), section 3b: the remaining cluster units, and E15 (human labels for the judge). Experiment 10,
its analysis, RQ3 with the noisy tools and the third-turn question are done (section 4.5).
