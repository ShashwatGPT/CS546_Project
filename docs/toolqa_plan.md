# ToolQA Experiment Plan: VGC on End-to-End Tool Use

Nov 21, 2026 · Ishwar · Repo copy of the [Claude Doc](https://claude.ai/artifact/1miUDoEgxuTy2KhvJU29xY), exported 21 Nov 2026; the doc is the live version.

## Summary

Proposed: run ToolQA end to end with compressed tool schemas, to test whether VGC's savings hold when an agent must finish a multi-step task, not just make one correct call. Our three benchmarks (MetaTool, BFCL, RoTBench) score the tool call itself; ToolQA scores the final answer after several tool calls, so errors from a compressed schema can compound.

Scope: Qwen2.5-7B and Llama-3.1-8B, ToolQA's easy questions, 8 conditions, on the existing Campus Cluster and ICRN setup. It needs a function-calling agent loop and JSON schemas for ToolQA's tools, which the repo does not have yet.

**Decision needed from the team:** run it, or keep the current "not running a fourth benchmark" decision in `TODOs.md` and name ToolQA as future work in the report.

## Why ToolQA

ToolQA tests the one thing our benchmarks cannot: whether a compressed schema still lets an agent reach the right final answer over several steps. MetaTool scores one tool choice, BFCL one call, and RoTBench each turn's call; none scores the answer the calls lead to.

[ToolQA](https://github.com/night-chen/ToolQA) (Zhuang et al., [arXiv 2306.13304](https://arxiv.org/abs/2306.13304), 2023) asks questions that can only be answered from external data, through 13 tools, over 8 domains:

| Split | Questions | Domains |
| --- | --- | --- |
| Easy | 800 (100 per domain) | Flight, Coffee, Yelp, Airbnb, GSM8K, DBLP, SciREX, Agenda |
| Hard | 730 | The same, without GSM8K |

Scoring is exact match of the normalised final answer (success rate). The best reported results are low: ReAct reaches 43.1% on easy (GPT-3) and 8.2% on hard (GPT-3.5).

Two things make it a good stress test for VGC:

- **Schemas are resent at every step.** A saving of x tokens per prompt becomes x times the number of steps per question, so multi-step tasks are where compression pays most.
- **Errors compound.** A dropped enum or parameter description that costs one wrong argument can derail the rest of the episode, so ToolQA can expose harm that single-call scores hide.

One gap to close: ToolQA presents tools as plain text in a ReAct prompt (`LoadDB[flights]`), not as JSON schemas. VGC compresses JSON schemas, so we would rewrite the 13 tools as function-calling schemas (Setup).

## Questions and hypotheses

The experiment extends RQ1 and RQ2 from single calls to whole episodes. Each hypothesis is fixed before the runs, as Exp 16's gate was.

|  | Question | Hypothesis | Tested by |
| --- | --- | --- | --- |
| H1 | Does VGC at τ = 0.8 keep end-to-end accuracy? | Success rate within 3 points of `none` (non-inferiority, paired) | `vgc@0.8` vs `none` |
| H2 | Do savings grow with episode length? | Total schema tokens saved per question = per-prompt saving × steps; VGC saves more per question than on BFCL | Tokens per episode |
| H3 | Which deletions hurt? | Losses come from parameter descriptions and enums, as in RQ1 on BFCL; tool descriptions are safe | `vgc_text` and `vgc_kind_b` vs `vgc`; failure types |
| H4 | Does VGC beat a naive cut at the same saving? | VGC ≥ `last` at matched saving (Exp 6 found mostly ties) | `vgc` vs `last@r` |
| H5 | Does a larger catalogue change the picture? | With distractor tools, savings rise and VGC keeps tool selection | The two catalogue sizes |

## Setup

Everything matches our existing runs where it can (models, judge, decoding), so ToolQA results sit beside the other three benchmarks.

Episode flow: tool schemas → compress (once per condition) → system prompt → model makes a call → `Finish` called? If yes, score the answer by exact match; if no, the tool runs, its observation is added, and the model makes the next call.

Compression is applied once per condition, but the compressed schemas are in the prompt for every call until the model calls `Finish` or hits the 12-step cap.

| Part | Choice | Why |
| --- | --- | --- |
| Questions | Easy split, all 800; pilot on 80 (10 per domain) first | Hard is at 8% even for GPT-3.5, a floor for 7B/8B models |
| Tools | The 13 ToolQA tools rewritten as JSON function schemas (description, parameter descriptions, enums such as the database and graph names, required), frozen and committed before scoring | VGC needs schema atoms to delete |
| Catalogue A | The 13 ToolQA tools only | ToolQA as published |
| Catalogue B | The 13 tools + 87 BFCL functions as distractors (seeded sample), 100 in all | A small catalogue saves few tokens; B is closer to a real agent's tool list |
| Agent loop | Schemas in the system prompt as in our BFCL runner; the model emits one JSON call per step; the observation is appended; stop at `Finish` or 12 steps | Same prompt format as the other benchmarks, so token counts compare |
| Demonstrations | None in the main run (schemas only) | ToolQA's 8 demos show every tool's arguments and would leak what VGC deletes |
| Observations | Truncated to 2,000 characters | Keeps episodes inside the 8,192-token context; ToolQA lists "too long context" as a failure |
| Models | Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct (Q8\_0, Ollama 0.40.8) | Lane-sized; the larger models only if H1 is interesting |
| Decoding | Temperature 0, seed 0, context 8,192 | As every other run |
| VGC scores | The existing atomizer and scorer on the ToolQA (and distractor) schemas, judge `qwen3.5:4b` | Same method; scoring 100 tools is cheap |

Three tools need changes to run offline:

- **Calculator** calls WolframAlpha, which needs an API key. Replace it with a local evaluator under the same name and record the change.
- **SQLInterpreter** needs MySQL, which ToolQA's README says takes hours to load. Use SQLite on the same tables, or drop the tool if the easy split never needs it (open question).
- **AgendaRetriever and ScirexRetriever** use a Chroma vector store from ToolQA's Google Drive; run them locally with the embedding model their code names.

## Conditions

Eight conditions per model and catalogue, using the repo's existing method names, so 2 models × 2 catalogues × 8 = 32 result files.

| Condition | What it deletes | Role |
| --- | --- | --- |
| `none` | Nothing | Reference for every paired test |
| `no_desc` | Every description; the call contract stays | Floor: the most any description cut can save |
| `vgc@0.8` | Atoms rebuilt with score ≥ 0.8 | Main arm (H1) |
| `vgc@0.5` | Atoms rebuilt with score ≥ 0.5 | Aggressive arm (RQ2) |
| `vgc_text@0.8` | Text atoms only, score ≥ 0.8 | H3: are value atoms the risk? |
| `vgc_kind_b` | Per-kind thresholds, as in the other benchmarks | H3 |
| `last@s` | Keeps the last part of each description, at `vgc@0.8`'s saving s | H4: naive cut at the same saving |
| `random@s` | Random atoms at `vgc@0.8`'s saving s | Control: is VGC's choice better than chance? |

`last@s` and `random@s` are set to the saving `vgc@0.8` reaches on each catalogue, so H4 and the control are direct pairs at the same saving, as in Exp 6, with nothing interpolated.

## Metrics and analysis

The main metric is **success rate**: ToolQA's exact match on the normalised final answer, using ToolQA's own normalisation code. Every condition runs on the same questions as `none`, so every comparison is paired.

| Metric | Definition | Answers |
| --- | --- | --- |
| Success rate | Share of questions whose final answer matches | H1, H4, H5 |
| Schema tokens per prompt | Tool block tokens, model's own tokenizer, as in `METRICS.md` | Saving per call |
| Schema tokens per question | Sum over every step of the episode | H2 |
| Steps per question | Calls until `Finish` or the 12-step cap | H2; does compression make the agent wander? |
| Failure type | Unknown tool name, invalid arguments, step cap reached, context overflow, wrong final answer | H3 |
| Tool-chain accuracy (supporting) | First call names the right tool, where ToolQA's template gives one | Links back to MetaTool-style selection |

Tests follow the repo's conventions: McNemar for paired success, paired bootstrap intervals for differences, Holm's correction over the main rows as one family, and per-domain rows in the CSV only. H1 is a non-inferiority test: it passes when the upper bound of `none` minus `vgc@0.8` is under 3 points.

Outputs: `runs/baselines/<model>/toolqa_<A|B>/<condition>.jsonl` and `runs/analysis/exp_toolqa.{csv,md}` from `examples/exp_toolqa.py`.

## Compute

The full run is about 25,600 episodes and roughly 45 to 130 GPU-hours on the 7B/8B models; the pilot is about a tenth of that.

| Run | Episodes | Model calls (est.) | GPU-hours (est.) |
| --- | --- | --- | --- |
| Pilot: 80 questions × 8 conditions × 2 catalogues × 2 models | 2,560 | 15,000 | 5 to 13 |
| Full: 800 questions, same grid | 25,600 | 150,000 | 45 to 130 |
| VGC scoring of 100 schemas, 2 models |  | a few thousand | under 1 |

How the estimate is built:

- **Per call:** 1.1 to 1.7 s for an 8B model, measured from our noisy-RoTBench units (1,225 calls in 1,360 s on an H100, 2,059 s on an A40, unit `base_llama_*@*` logs).
- **Steps per episode:** assumed 6 on average (cap 12). This is a guess; the pilot measures it.
- **Catalogue B** prompts are about 8 times longer than A, so its calls may be slower; the upper end allows for that.

Where: the 7B/8B units fit the ICRN lanes (one model per MIG slice) or Campus Cluster, as a new allotment through the existing pool. No new hardware or API spend: the Calculator change removes the only paid API.

## Work plan

The pilot is a gate: nothing beyond step 6 runs unless `none` clears it, so a floor effect costs a pilot, not 130 GPU-hours. Owners are open; the coordinator assigns lanes as usual.

1. **Team decision** to run it, recorded in `TODOs.md` (it reverses the "no fourth benchmark" line) and `HANDOFF.md`.
2. **ToolQA offline.** Download the external corpus, run the 13 tools locally, swap in the local Calculator and SQLite, and list which tools the easy split's templates actually need.
3. **Schemas.** Write the 13 JSON function schemas and the seeded 87-function distractor set; freeze and commit them under `data/toolqa/` before any scoring.
4. **Agent loop.** `examples/run_toolqa.py`: the BFCL prompt renderer, a JSON-call parser, tool dispatch, the 12-step cap, observation truncation and resumable per-question output. Check it on 5 questions with `none`.
5. **Score and build.** Run VGC scoring on both catalogues for both models; build the 8 conditions; match `last@s` and `random@s` to `vgc@0.8`'s saving.
6. **Pilot** on 80 questions. **Gate:** `none` success rate at least 20% for both models, and under 5% of episodes failing for loop bugs (parse errors, crashes). Fail → fix the loop, or add ToolQA's demos to every condition and record why.
7. **Full run** as a lane and Campus Cluster allotment.
8. **Analysis.** `examples/exp_toolqa.py` → `runs/analysis/exp_toolqa.{csv,md}`; H1 to H5 verdicts; one paragraph and table for the report.

The 20% bar in step 6 is a proposal for the team to set before the pilot runs, not a measured number.

## Risks and open questions

The biggest risk is a floor effect: 7B/8B models with no demonstrations may solve too few questions for any difference to show. The pilot gate exists for that.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Floor effect | No condition differs from `none` because all are near 0 | Pilot gate (step 6); fallback adds the same demos to every condition |
| Demos leak deleted content | With the fallback, the demos show arguments VGC removed, which flatters VGC | Report the fallback as a separate setting, never mixed with the main run |
| Our schemas are hand-written | Savings depend on how verbose we write them | Write them from ToolQA's own tool documentation, have a second person review, freeze before scoring, report their token counts |
| Catalogue A is small | 13 tools save few tokens, so H2 rests mostly on catalogue B | Report both; never quote A's savings alone |
| Distractors change selection | Results depend on which 87 functions are added | Seeded sample from BFCL, domains disjoint from ToolQA's, the list committed |
| Tool swaps (Calculator, SQL) | Numbers are not comparable with the paper's | Compare only within this study; state it in the report |
| Long observations | Database rows overflow the context | 2,000-character truncation; count "context overflow" failures per condition |
| Compute and timing | Competes with the last Exp 16 unit and the write-up | Run only after the Exp 16 unit; pilot first |

Open questions for the team:

- [ ] Run it, or keep ToolQA as future work? (Summary)
- [ ] When is the report due, and does the full run fit before it?
- [ ] Is 20% the right pilot bar?
- [ ] Does the easy split need `SQLInterpreter`, or can it be dropped?
- [ ] If H1 holds on 7B/8B, run the 14B/32B/70B models too?

## Sources

- [ToolQA repository](https://github.com/night-chen/ToolQA): domains, question counts, tools, data setup, Apache-2.0 licence.
- [ToolQA paper, arXiv 2306.13304](https://arxiv.org/abs/2306.13304) ([HTML](https://arxiv.org/html/2306.13304v1)): metric, ReAct format, baseline success rates.
- This repo: `TODOs.md` (benchmark decision), `METRICS.md` (token and accuracy definitions), `runs_campuscluster/logs/units/` (per-call timings).
