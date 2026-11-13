# Metrics

The proposal (Section 5) names three measurements: **selection accuracy, argument correctness and token savings**,
swept over `τ` and compared with no compression, first-k and last-k truncation, and LLMLingua-2. This file defines
those precisely, plus the supporting metrics the repo computes, and says where each is computed and which research
question it answers.

Notation: a task `i` has a query, a tool inventory `T_i` and a gold answer. A *condition* `c` is a compression setting
(a baseline at a kept ratio `r`, or VGC at a threshold `τ`). `ŷ_i(c)` is the model's reply under `c`. `none` is the
uncompressed schema. Every accuracy below is a mean of per-task 0/1 outcomes.

## 1. Task metrics (downstream accuracy)

Computed in `vgc/benchmarks.py` (`score_*`) per task; averaged in `examples/summarize_baselines.py`.

| Metric | Dataset | Definition |
| ------ | ------- | ---------- |
| **Selection accuracy** | MetaTool | the selected tool name equals the gold tool, over all 199 tools in the prompt |
| **Selection accuracy** | BFCL | the first call's function name equals the gold function |
| **Argument accuracy** (argument correctness) | BFCL | the whole call is right under BFCL's AST rules (below) |
| **TS** (tool selection) | RoTBench | the action matches the action of any listed gold answer |
| **PI** (parameter identification) | RoTBench | TS, and the action input has exactly that answer's parameter keys |
| **CF** (content filling) | RoTBench | PI, and every value equals the answer's value |

The **main metric** per dataset, used for headline tables and paired tests, is MetaTool selection, BFCL arguments and
RoTBench CF: the strictest metric each benchmark offers.

**BFCL argument rules** (`bfcl_arguments`, following BFCL's AST checker):
- the number of calls equals the number of gold calls (1 for `simple` and `multiple`)
- no parameter outside the gold set; every gold parameter is present unless its allowed list contains `""` (optional)
- each value matches one allowed value: strings compare case-insensitively after removing ` ,./-_*^`; an
  `integer` parameter rejects floats, a `float` parameter accepts integers; booleans never equal numbers; lists compare
  element-wise in order; nested dicts recurse with the same rules

**RoTBench rules** (mirroring `Code/Evaluation/evaluate.py` at the pinned revision):
- an empty or unparsable action input scores 0 on all three (so the Clean items whose gold input is `{}`, 8 first-turn
  and 3 third-turn, cap the score at 97/105 = 0.924 on the first turn, 67/70 = 0.957 on the third and 164/175 = 0.937
  pooled)
- gold values `"None"` are ignored for CF
- `finish` and `ask_to_user` count as CF once PI holds
- values compare exactly as parsed JSON (`"5"` ≠ `5`)
- one leniency: text after the action-input JSON is ignored

## 2. Compression metrics (token savings)

| Metric | Definition | Where |
| ------ | ---------- | ----- |
| **Schema tokens** `S_i(c)` | tokens of the tool block exactly as it appears in the prompt, counted with the target model's tokenizer (Qwen2.5 or Llama-3.1) | `build_baselines.py` → `data/baselines/token_counts.json` |
| **Schema tokens saved** | `1 − Σ_i S_i(c) / Σ_i S_i(none)`, a ratio of totals over the task set | `summarize_baselines.py` (`schema_saved`) |
| **Prompt tokens** and **prompt saved** | the same over the full system + user prompt (no chat template) | `prompt_tokens`, `prompt_saved` |
| **Server prompt tokens** | tokens the server reports evaluating (includes the chat template; with a warm prefix cache only the uncached part is counted) | `server_prompt_tokens` per task |
| **Characters saved** | VGC side: characters of the rendered schema, before real token counts exist | `vgc/stats.py` (`sweep_table`, `tool_table`) |

Savings are reported against the full schema, so the floor `no_desc` (every description removed, call contract kept)
shows how much of a schema is compressible at all: 74% on MetaTool, 38% on BFCL and 58% on RoTBench.

## 3. Paired comparison against no compression

Every condition is run on the same tasks as `none`, so differences are paired.

| Metric | Definition |
| ------ | ---------- |
| **Δ main metric** | `acc(c) − acc(none)` |
| **gained / lost** | tasks wrong under `none` and right under `c`, and the reverse |
| **McNemar p** | exact two-sided binomial test on gained vs lost (`stats.mcnemar`); p < 0.05 means the change is unlikely to be noise |
| **95% CI** | percentile bootstrap over tasks, 2000 resamples, seed 0 (`stats.bootstrap_ci`), for every accuracy |
| **Δ 95% CI** | paired percentile bootstrap of `Δ`: tasks resampled together under `c` and `none`, 10,000 resamples, seed 0 (`stats.paired_delta_ci`; `delta_lo`, `delta_hi`) |

Report the CI with every accuracy. With 175 RoTBench tasks a Δ interval is about ±0.03–0.06 (wider again per turn:
105 first-turn, 70 third-turn), so most RoTBench differences are not significant. BFCL (600) and MetaTool (1,000) give
about ±0.01–0.035.

**Savings at no significant loss** (`iso_accuracy` in `summarize_baselines.py`), the baseline side of the
proposal's "token savings for a fixed accuracy level": per method, the largest schema saving whose main metric is not
significantly below `none` (McNemar p ≥ 0.05, or a drop of at most 0.01), and a strict version that requires both.

**Accuracy at matched savings** (`matched_savings`, RQ2): each VGC point's main metric minus each baseline's,
interpolated linearly at the same schema saving through `none` (0%), the baseline's three ratios and `no_desc` (every
baseline at ratio 0). Positive means VGC is more accurate at that saving.

**Pareto frontier** (`frontier`): conditions of any method (ablations excluded) not dominated in (schema saving,
main metric) by another condition of the same model and dataset.

**Noisy RoTBench by level and turn** (`examples/rotbench_noise.py`, `rotbench_noisy_by_level.csv`): Δ CF against
`none` on the same subset (slight, medium, heavy, union, all × first, third, all turns), with the paired interval,
McNemar p and Holm's correction per model, level and turn over the conditions.

**Robustness to noisy schemas** (`rotbench_noise_robustness.csv`): a difference of differences. Every noisy task is a
perturbed copy of one clean task (noisy index i is clean i mod N), so per clean task c,
`did(c) = mean over c's noisy copies of (cf(cond) − cf(none)) − (cf_clean(cond, c) − cf_clean(none, c))`.
Negative means the condition costs more on noisy schemas. The unit is the clean task, so the two copies at a level are
not counted as independent. It has a paired bootstrap interval over clean tasks (10,000 resamples) and a two-sided
sign-flip permutation p (10,000 flips), with Holm's correction per model and turn over the conditions at level `all`.
`noise_cost` rows give `mean noisy cf(none) − clean cf(none)` per clean task: what the noise costs without compression.

**Third-turn rates** (`examples/third_turn_failures.py`, `third_turn_rates.csv`): over the 23 main compressed
conditions, P(lost | right under `none`) is the share of (task, condition) pairs that flip from right to wrong among
the tasks right under `none`. P(gained | wrong) is the reverse. Both are given per turn, with the third-turn minus
first-turn difference and a 95% bootstrap interval that resamples tasks within each turn (2,000 draws).
`predicted_t3_delta` = −P(lost)₁ · acc₃ + P(gained)₁ · (1 − acc₃): the third-turn change expected from the first-turn
rates and the third turn's accuracy under `none`.

**Monotonicity** (`monotonicity`, RQ2's predicted decline): per method, from `none` in order of saving, Spearman ρ
between saving and accuracy, the number of steps where accuracy rose, the largest rise, and whether any condition is
significantly above `none` (its Δ interval excludes 0). A rise smaller than the Δ interval is noise.

## 4. Reply quality and failure analysis

| Metric | Definition |
| ------ | ---------- |
| **parsed** | the reply had the required shape (MetaTool `{"tool": …}`, BFCL a list of `{name, arguments}`, RoTBench `Action:` + a dict `Action Input:`) |
| **hallucinated** | the reply names a tool that is not in the inventory |
| **truncated** | the reply hit the generation limit (64 tokens MetaTool, 512 BFCL and RoTBench) |
| **errors** | requests that failed at the server (expected 0) |
| **BFCL failure kind** | first failing check, in order: `wrong_function`, `call_count`, `unexpected_param`, `missing_param`, `wrong_value`, `unparsed` (`bfcl_error`; re-scored from stored replies) |
| **Main metric by category** | BFCL `simple` vs `multiple`; RoTBench scenario (TG, RS, DU, PL, AM, IR, FT; `turn3/<scenario>` for third-turn tasks) |
| **RoTBench by turn** | every RoTBench condition split into first-turn and third-turn tasks, each with CF, saving and Δ (paired interval, gained/lost, McNemar) against `none` on the same turn (`by_turn` in `summarize_baselines.py`); third-turn tasks carry the conversation history, so report both turns beside the pooled number |

Hallucination rate matters for compression in particular: shortening descriptions can push a model to invent a more
fitting tool name.

## 5. Cost and efficiency (meta-metrics)

| Metric | Definition |
| ------ | ---------- |
| **Latency p50 / p95** | wall-clock seconds per request at the client |
| **Prompt-eval / generation duration** | server-reported milliseconds per request (`prompt_eval_duration_ms`, `eval_duration_ms`) |
| **Generation tokens/s** | `Σ completion tokens / Σ generation seconds` |
| **Completion tokens** | mean generated tokens per request |
| **Compression overhead** | time to compress every description once per condition (LLMLingua-2 ≈ 73 ms per description on MPS; truncation < 0.1 ms) — `data/baselines/provenance.json` |
| **VGC scoring cost** | model calls (one regeneration per atom, plus up to one judge call) and server token usage — `run_metatool.py` report `usage` |

The main run issues 4 requests concurrently and MetaTool's 199-tool inventory sits in the server's prefix cache, so
latency and tokens/s describe throughput on this machine, not single-user latency. Compare conditions with each other,
not with published numbers.

## 6. VGC-side metrics (atom scores; RQ1–RQ3)

Computed in `vgc/stats.py` from the per-atom score table `s(u)` that `Pipeline.run_pipeline` returns.

| Metric | Function | Answers |
| ------ | -------- | ------- |
| per atom kind: count, mean / median / min / max `s(u)`, pass rate at each `τ`, mean size | `kind_table` | RQ1: which components are redundant |
| the same per tree level | `level_table` | RQ1 |
| score histogram | `histogram` | RQ1 |
| parent vs children scores; how often all children pass while the parent fails | `parent_child` | RQ1, and the joint-deletion caveat |
| per `τ`: atoms deleted by kind, characters before/after, fraction saved | `sweep_table` | RQ2: join with downstream accuracy at the same `τ` |
| flat stretches of the sweep | `plateaus` | RQ2 |
| per tool: saving at each `τ`, `compressibility` (mean saving over the grid) | `tool_table` | RQ3 |
| Spearman correlation of `compressibility` (and mean atom score) with name peakedness and name agreement, overall and per dataset; tercile table | `spearman`; `summarize_vgc.py` | RQ3 |

**Judge metrics** (Appendix C), per atom: `J_exact` ∈ {0, 1} for enums and defaults; `J_cov` (field coverage) for
optional properties; `J_sem` ∈ [0, 1] from the LLM judge for text. The planned calibration adds judge agreement with
human labels and the rate at which human-rejected reconstructions pass each `τ`; neither is computed yet.

**VGC scoring meta-metrics** (`summarize_vgc.py`): regeneration and judge requests, prompt and completion tokens,
wall-clock seconds, and the regeneration-failure and judge-failure rates (an unusable reply scores 0, so the atom is
kept). These are VGC's one-off cost per model, paid once per schema; the τ sweep adds no calls.

**RQ1 per-kind ablations** (`drop_<kind>`, `ablations` in `summarize_baselines.py`): every atom of one kind deleted,
with no τ gate (description, param_description, optional_property, enum with its values, default on BFCL; the first
three on RoTBench; `no_desc` covers MetaTool). Reported: schema saving, Δ with its paired interval, gained/lost,
McNemar p, and **accuracy-redundant** = the Δ interval includes 0, next to that kind's judge mean and pass@0.8. A
Spearman ρ over kinds of judge mean against Δ asks whether the judge ranks components the way accuracy does (3–5
kinds, so descriptive only).

**VGC downstream** uses the conditions `vgc@τ` for τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5}, evaluated with exactly the prompts,
scorers and statistics of sections 1–5, so VGC and the baselines share every table. Unlike the baselines, VGC may also
delete enums, defaults and the content of optional properties (Appendix B); the call contract is never touched.
`vgc_text@τ` applies the same scores and rule but only to the free text the baselines edit (tool and parameter
descriptions and their sentences), so enums, defaults and optional properties stay. It isolates the judge's choice of
*what* text to delete from VGC's wider deletion space: on BFCL, `vgc@τ` loses tasks because it drops enum values and
enumerations the model then cannot reproduce. On MetaTool the two variants are identical (no such atoms).

## 6b. Peakedness metrics (RQ3)

Computed in `vgc/peakedness.py`, run by `examples/run_peakedness.py` for every unique benchmark tool and each target
model. The model sees the tool definition **without its name** and names it, once greedily (t = 0) and N = 32 times
at t = 0.4 (seeds 1–32). Names are normalized to lowercase letters and digits; distances are Levenshtein distance
divided by the longer name's length, with α = 0.2 (Lee et al. 2026 values, unchanged).

| Metric | Definition |
| ------ | ---------- |
| **peakedness** ρ | share of the N samples within α of the greedy name: how sharply the model's naming distribution peaks (Dong et al. 2024's statistic, applied to the name) |
| **name agreement** | share of the N samples within α of the tool's actual name: whether the model's prior matches the real name |
| **exact name** | share of the N samples equal to the actual name after normalization |
| **greedy matches name** | the greedy name is within α of the actual name (0/1) |
| **distinct names** | number of different normalized names among the N samples |

**savings@A** (RQ3 at a fixed accuracy, `savings_at_accuracy` in `summarize_vgc.py`): for each tool used by a gold
call (MetaTool: the target tool; BFCL: the called functions; RoTBench: the `Action:` tools of the accepted answers),
the largest share of its own schema characters deleted by any `vgc@τ` or `vgc_text@τ` such that the accuracy of its
tasks stays ≥ A × its accuracy under `none`, A ∈ {1.0, 0.9}; 0 when nothing qualifies. Tools whose tasks all fail
under `none` are excluded and counted. Most tools have one or two tasks, so per-tool accuracy is coarse and A = 1.0
and 0.9 usually coincide. On MetaTool a task's accuracy also depends on every other tool's compression.

RQ3 then correlates savings@A with ρ and with name agreement (Spearman, 95% bootstrap interval over tools, 2000
resamples), per model and dataset. Secondary: the same correlation against grid compressibility (judge scores only,
no accuracy), and mean compressibility and saving at each τ for the low, middle and high thirds of tools by ρ.

## 7. How the metrics answer the research questions

- **RQ1 (redundancy).** `kind_table` pass rates show which components the model can rebuild (fidelity). The
  `drop_<kind>` ablations show which can be removed with accuracy unchanged (Δ interval includes 0).
- **RQ2 (accuracy vs compression).** Plot the main metric (with its CI) against schema tokens saved, one point per
  `τ` for VGC and per ratio for each baseline (`runs/baselines/accuracy_vs_savings.png`). A method dominates when it
  saves more at the same accuracy: accuracy at matched savings and the Pareto frontier say which method that is, and
  the monotonicity table tests the predicted decline. Summary number: the largest saving at which the paired change
  is not significant (McNemar p ≥ 0.05) and the drop stays within one point of `none`.
- **RQ3 (familiarity).** savings@A per tool, correlated with name peakedness and name agreement (Spearman with a
  bootstrap interval).

## 8. Recorded for reproducibility (not metrics)

Ollama version, model tag, digest and quantization, machine, repo commit and dirty flag, temperature 0, seed, context
size, generation limits and concurrency (`runs/baselines/<model>/run_meta.json`); dataset revisions and SHA-256 hashes
(`data/*/provenance.json`); tokenizer names, LLMLingua-2 model and library versions (`data/baselines/provenance.json`).
