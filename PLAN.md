# PLAN: what has been run so far

Status on 2026-10-26, 18:10 CDT, branch `shashwat_baselines`. Results are in README.md, the run details in
runs/README.md, the metrics in METRICS.md, and what is left (with the commands to finish it) in [TODOs.md](TODOs.md).
Every result was produced with the single setting pinned in
[environment.lock.json](environment.lock.json); `python3 examples/check_environment.py` must pass before any run is
started or resumed (TODOs.md, "The rule: one experimental setting").

## The project in one paragraph

Tool schemas take up a large share of an agent's prompt. VGC (verifier-gated compression) splits each schema into
atoms (a description sentence, a parameter description, an enum value, a default, an optional property), masks one at
a time, asks the target model to rebuild it closed-book, and has a judge score the rebuild from 0 to 1. Atoms rebuilt
with fidelity ≥ τ are deleted. We test it against the paper's baselines on three benchmarks with two open models.

| RQ | Question |
|---|---|
| RQ1 | Which schema components can be removed with accuracy unchanged? |
| RQ2 | How does accuracy change as compression gets more aggressive (lower τ), against the baselines? |
| RQ3 | At a fixed accuracy, are a tool's achievable savings related to how familiar its name is (peakedness)? |

## Setup

| | |
|---|---|
| Target models | Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (Q8_0), Ollama 0.40.8 |
| Judge | qwen3.5:4b |
| Machine | Apple M5 Pro, 24 GB; temperature 0, seed 0, context 8,192, 4 concurrent requests |
| Out of scope | GPT-4.1-mini (closed weights; dropped by decision) |

| Benchmark | Tasks | Tool schemas | Main metric |
|---|---|---|---|
| MetaTool | 1,000 queries over one 199-tool catalog | 199 | tool selection |
| BFCL v3 | all 600 simple and multiple items | 753 | argument accuracy (AST) |
| RoTBench Clean | 175 (105 first-turn, 70 third-turn) | 318 | content filling (CF), pooled and by turn |
| RoTBench noisy (stopped, 9 of 48 files) | 1,225 (slight, medium, heavy, union × both turns) | 5,718 more | content filling |

## Conditions (what is compared)

| Group | Conditions | Count |
|---|---|---|
| Reference | `none` (no compression), `no_desc` (every description removed) | 2 |
| Baselines | first-k and last-k truncation, LLMLingua-2, each at r = 0.75, 0.5, 0.25 | 9 |
| VGC | `vgc@τ`, τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5} | 5 |
| Text-only VGC | `vgc_text@τ`: the same scores, but only description text may be deleted (BFCL, RoTBench) | 5 |
| RQ1 ablations | `drop_<kind>`: every atom of one kind removed. BFCL: 5 kinds; RoTBench: 3 | 5 / 3 |

So each model runs 16 conditions on MetaTool, 26 on BFCL and 24 on each RoTBench dataset.

## Everything run so far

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
| 10 | RoTBench noisy levels: 24 conditions × 2 models, 5,718 new schemas to score | 48 files, 1,225 rows each | stopped 18:12 Oct 26 (user), 9 of 48 files |

**Totals.**

| | Done | When experiment 10 finishes |
|---|---|---|
| Downstream result files | 132 clean + 9 noisy = 141 | 180 |
| Evaluated model requests (one per task and condition) | 71,600 clean + 11,025 noisy = 82,625 | 130,400 |
| VGC atom regenerations (per model) | 8,597 over 1,270 schemas | plus about 49,600 over 5,718 noisy schemas |
| VGC judge calls (per model) | 5,886 (Qwen), 6,131 (Llama) | more for the noisy schemas |
| Peakedness | 1,270 tools × 2 models | 6,988 tools × 2 models |

Every clean result file is complete (every task present, no request errors). Within experiment 10, one request failed
with an Ollama HTTP 500 (Qwen, `last@0.5`, task `rotbench_heavy_57`) and is rerun at the end (TODOs.md, stage 5).

## Experiment 10, stopped

Started 2026-10-26 10:11 on the Mac and stopped at 18:12 the same day at the user's request, to free the Mac for
another project. About 50 min per condition and model. Resume with TODOs.md.

| Stage | What | Status when stopped (18:12, Oct 26) | Time left |
|---|---|---|---|
| 1 | 11 baseline conditions per model | Qwen 9 of 11; Llama not started | about 11 h |
| 2 | VGC scoring of the 5,718 noisy schemas | not started | about 32 h |
| 3 | 13 VGC conditions per model | not started | about 22 h |
| 4 | Peakedness of the noisy tools | not started | about 9 h |

Qwen so far (content filling): no compression 0.213 (0.297 on clean RoTBench); r = 0.75 baselines 0.186–0.203;
r = 0.5 0.170–0.189; r = 0.25 0.162–0.167.

## Headline results so far (clean benchmarks)

- **RQ1.** On BFCL, tool descriptions are redundant: removing them all saves 11% of schema tokens with no change in
  accuracy. Parameter descriptions, optional-property content and enums are not (−0.03 to −0.17).
- **RQ2.** On BFCL, text-only VGC is above every baseline at matched savings and on the Pareto frontier from 14% to 31%
  saved. On MetaTool, VGC loses to the baselines at high compression. On RoTBench, first-turn tasks show no significant
  loss up to 23% saved, but on third-turn tasks almost every compressed condition is 3–10 points lower, whatever the
  saving (a lead to investigate, p 0.035–0.07).
- **RQ3.** Name peakedness predicts savings only weakly on MetaTool (ρ ≈ 0.15–0.18) and not on BFCL (ρ ≈ 0.0–0.08).

## Next

See [TODOs.md](TODOs.md): finish experiment 10, rerun failed requests, report the noisy results by level and turn,
compare compression on noisy and clean schemas, update the write-up, and investigate the third-turn effect.
