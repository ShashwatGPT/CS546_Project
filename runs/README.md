# runs/: what was run and where the results are

This folder holds every experiment result for the project. Part 1 is the short version: what was run and why. Part 2 goes through each family of runs, the files it produced and how to read them. The findings are written up in the top-level [README.md](../README.md). Metric definitions are in [METRICS.md](../METRICS.md), and how to rerun everything is in [CODE_OVERVIEW.md](../CODE_OVERVIEW.md).

---

## Part 1: what was run

**The idea under test.** Tool schemas (names, descriptions, parameters, enums, defaults) take up a large share of an agent's prompt. VGC (verifier-gated compression) splits each schema into *atoms*, such as a description sentence, a parameter description, an enum value or a default. It masks one atom at a time and asks the target model to regenerate it closed-book, and a judge scores how faithful the regeneration is (0–1). An atom the model can rebuild with fidelity ≥ τ is redundant, so it is deleted. Lower τ means more aggressive compression.

**The three research questions:**

| RQ | Question | Evidence |
|---|---|---|
| RQ1 | Which schema components are redundant, so that removing them leaves accuracy unchanged? | Per-kind fidelity scores, and per-kind removal ablations (`drop_<kind>`) measured on accuracy |
| RQ2 | How does accuracy change as compression gets more aggressive (lower τ)? | VGC at five thresholds against no compression, first-k and last-k truncation, LLMLingua-2 and no descriptions, on three benchmarks, with paired confidence intervals, matched-savings comparisons and the Pareto frontier |
| RQ3 | At a fixed accuracy, are the achievable savings for a tool related to how familiar its name is from pre-training? | Name peakedness (N = 32 samples) for all 1,270 tools, correlated with per-tool savings@A |

**Models and setup:**

| | |
|---|---|
| Target models | Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct, both Q8_0 GGUF, served by Ollama 0.40.8 |
| Judge | qwen3.5:4b (direct JSON score, no thinking) |
| Machine | Apple M5 Pro, 24 GB |
| Decoding | temperature 0, seed 0, context 8,192 tokens; at most 64 output tokens for MetaTool and 512 for BFCL and RoTBench; 4 concurrent requests |
| Token counts | each model's own Hugging Face tokenizer |
| Not run | GPT-4.1-mini, which is out of scope (closed weights, dropped by decision on 2026-10-23) |

**Benchmarks:**

| Benchmark | Tasks | Tools | Main metric |
|---|---|---|---|
| MetaTool | 1,000 queries (the first 300 plus 700 more, see Part 2.7) over one 199-tool catalog | 199 | tool-selection accuracy |
| BFCL v3 | all 600 simple and multiple items (400 + 200, see Part 2.8) | 753 schemas | argument accuracy (AST match) |
| RoTBench, Clean | 175: 105 first-turn and 70 third-turn tasks (see Part 2.9) | 318 schemas | content filling (CF), pooled and by turn; tool selection (TS) and parameter identification (PI) are also recorded |
| RoTBench, noisy (`rotbench_noisy`) | 1,225: the slight, medium and heavy levels (two perturbed copies of each clean task) and union (one), both turns (see Part 2.10) | 5,718 more schemas | CF by level and turn, and against clean RoTBench |

**Everything that was run:**

| # | Family | What | Size |
|---|---|---|---|
| 1 | Baselines | 11 conditions × 3 benchmarks × 2 models | 66 result files |
| 2 | VGC scoring | Regenerate every atom with each target model, then judge it | 8,597 atoms over 1,270 schemas × 2 models |
| 3 | VGC downstream | `vgc@τ` for τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5} × 3 benchmarks × 2 models | 30 result files |
| 4 | Text-only VGC | `vgc_text@τ`: the same scores, but only description text is deleted. BFCL and RoTBench, 5 τ × 2 models | 20 result files |
| 5 | RQ1 ablations | `drop_<kind>`: every atom of one kind removed. BFCL: 5 kinds; RoTBench: 3 kinds; × 2 models | 16 result files |
| 6 | Peakedness | 1 greedy and 32 sampled name guesses per tool, 1,270 tools × 2 models | 2 files |
| 7 | MetaTool to 1,000 queries | The 16 MetaTool conditions run on 700 more queries for tighter intervals | the 32 MetaTool files of families 1 and 3, now 1,000 rows each |
| 8 | BFCL to all 600 items | 262 new schemas scored (families 2 and 6), then the 26 BFCL conditions run on 300 more items | the 52 BFCL files, now 600 rows each |
| 9 | RoTBench third turn | The 24 RoTBench conditions run on 70 third-turn tasks (no new tools) | the 48 RoTBench files, now 175 rows each |
| 10 | Noisy RoTBench | The 24 RoTBench conditions on the 1,225 noisy tasks, after scoring the 5,718 noisy schemas (families 2 and 6) | 48 result files, 1,225 rows each |

As of 2026-10-26 02:33, families 1–9 were complete: 132 result files (32 MetaTool × 1,000 rows, 52 BFCL × 600, 48 RoTBench × 175), every task present, and no request errors. All results are pushed to `shashwat_baselines`. Family 10 finished on Campus Cluster on 2026-10-29 at 10:37 (Part 2.10).

---

## Part 2: details of each run

### Folder layout

```
runs/
  README.md                       this file
  baselines/
    <model>/<benchmark>/<condition>.jsonl   one row per task (families 1, 3, 4, 5, 7)
    <model>/run_meta.json                   server, model digest, machine, git commit, settings, per-run timings
    summary.md | summary.csv | summary.json all downstream tables (made by examples/summarize_baselines.py)
    accuracy_vs_savings.png                 accuracy against schema tokens saved, every method
  vgc/
    <model>/regenerations.jsonl   family 2: closed-book regeneration of every atom (one row per tool)
    <model>/scores.jsonl          family 2: judge scores per atom (one row per tool)
    <model>/compressed_tools.json compressed schema per tool, for each vgc@τ and vgc_text@τ
    <model>/token_counts.json     schema and prompt tokens per task, for each VGC condition
    <model>/atom_*_<benchmark>.*  per-kind, per-tool and per-τ tables and a readable report
    summary.md                    scoring cost, RQ1 fidelity, RQ3 (made by examples/summarize_vgc.py)
    rq3_tools.csv                 per tool: compressibility over the τ grid, peakedness, name agreement
    rq3_savings_at_accuracy.csv   per tool: savings@1 and savings@0.9 against peakedness (RQ3 main measure)
  peakedness/<model>.jsonl        family 6: one row per tool
  logs/                           gitignored: run_all.log, vgc_text.log, metatool1000.log, ollama.log, task notes
```

`<model>` is `qwen2.5_7b-instruct-q8_0` or `llama3.1_8b-instruct-q8_0`.

### Per-task result rows (`baselines/<model>/<benchmark>/<condition>.jsonl`)

Every condition, whether a baseline, VGC or an ablation, writes the same row format, so every metric is available for every run:

| Field | Meaning |
|---|---|
| `id`, `category` | task id; BFCL `simple`/`multiple`, MetaTool `single_tool`, RoTBench scenario (`turn3/<scenario>` for third-turn tasks) |
| `selection` | MetaTool and BFCL: the right tool was chosen |
| `arguments` | BFCL: the arguments match the ground truth (AST check) |
| `ts`, `pi`, `cf` | RoTBench: tool selection, parameter identification, content filling |
| `parsed`, `hallucinated`, `selected` | the reply parsed; it named a tool not in the list; the tool it named |
| `reply` | raw model output, kept so any metric can be recomputed (BFCL `arg_error` is recomputed this way for older files) |
| `schema_tokens`, `prompt_tokens` | tool block and full prompt tokens under this condition (local tokenizer) |
| `server_prompt_tokens`, `completion_tokens` | as Ollama reported them |
| `wall_s`, `*_duration_ms` | latency: wall time, plus Ollama's load, prompt-eval and eval timings |
| `status`, `error` | HTTP status and any request error (none across families 1–9) |

The summaries turn these rows into accuracy with a 95% bootstrap interval, the change Δ against `none` with a paired bootstrap interval (10k resamples), tasks gained and lost, an exact McNemar p-value, schema and prompt savings, parse and hallucination rates, truncation, p50/p95 latency and tokens per second.

### 1. Baselines (`examples/run_baselines.py`)

The conditions are applied to description text only, as in the proposal:

| Condition | What it does |
|---|---|
| `none` | full schemas (the reference) |
| `first@r`, `last@r` | keep the first or last r share of each description's tokens, r ∈ {0.75, 0.5, 0.25} (Qwen tokenizer) |
| `llmlingua2@r` | LLMLingua-2 (xlm-roberta-large, meetingbank) at rate r |
| `no_desc` | every description removed: the lower bound |

The compressed text is precomputed once in `data/baselines/compressed_text.json` (`examples/build_baselines.py`) and shared by both models. LLMLingua-2 took about 200 s per rate for the 2,726 distinct descriptions, about 73 ms each.

### 2. VGC scoring (`examples/score_vgc.py --phase regenerate | judge | compress`)

- **Atoms:** 8,597 atoms over 1,270 unique tool schemas (6,647 over 1,008 before family 8), of these kinds: `description`, `description_sentence`, `param_description`, `param_description_sentence`, `optional_property`, `enum`, `enum_value` and `default`.
- **Regenerate:** the target model sees the schema with the atom replaced by `[MASK:<kind>]` and fills it in closed-book.
- **Judge:** qwen3.5:4b scores fidelity from 0 to 1. A failed regeneration scores 0, so the atom is kept (the conservative choice).
- **Compress:** an atom is deleted when its own score is ≥ τ (the independent rule). Every τ is a free re-threshold of the same score table, with no extra model calls.
- **Cost per model:** about 4.9–5.0M prompt tokens and 0.54–0.59M completion tokens. Regeneration failure rate was 3.4% (Qwen) and 0.4% (Llama); judge failure rate was 0%. Wall time per model was a few hours on this Mac. Llama took 09:36–15:44 on 2026-10-23, including a 3 h battery sleep.
- **Outputs:** `vgc/<model>/scores.jsonl` holds every judgement and its reason. `vgc/summary.md` gives the RQ1 fidelity table, with the pass rate at each τ per kind and benchmark.

### 3. VGC downstream (`--conditions vgc@0.95 … vgc@0.5`)

VGC's compressed schemas are evaluated exactly like the baselines. `vgc@τ` may delete enums, defaults and optional properties, which no baseline touches. τ = 0.95 and 0.9 give nearly identical schemas, and so do τ = 0.8 and 0.7, because judge scores take few distinct values. The results therefore show plateaus.

### 4. Text-only VGC (`vgc_text@τ`)

This variant was added after BFCL showed `vgc@0.95` losing tasks by deleting enum values (for example `'percentage'` and `'='`). `vgc_text@τ` uses the same scores but deletes only description text, which makes it a like-for-like comparison with the baselines. It was run on BFCL and RoTBench only, because MetaTool schemas are descriptions alone, so there `vgc_text` = `vgc`. The first attempt crashed with `KeyError: 'vgc_text@0.95'` (fixed in `9bd2b84`). The results come from the rerun on 2026-10-23.

### 5. RQ1 ablations (`drop_<kind>`)

Each ablation removes every atom of one kind, with no τ gate, to measure what that component is worth in accuracy. BFCL: `drop_description`, `drop_param_description`, `drop_optional_property`, `drop_enum` (with its values) and `drop_default`. RoTBench: the first three, because it has no enums or defaults. For MetaTool, `no_desc` is the ablation. The table is in `baselines/summary.md` under "RQ1: per-kind ablations" and should be read next to the fidelity table in `vgc/summary.md`.

### 6. Name peakedness (`examples/run_peakedness.py`)

For each tool, the model sees the schema without its name and proposes one: once greedily and 32 times at t = 0.4 (seeds 1–32).
- **Peakedness:** the share of the 32 samples within normalized edit distance 0.2 of the greedy name.
- **Name agreement:** the same comparison, against the real name.
- **Exact-name rate:** the share of samples equal to the real name.

`vgc/summary.md` gives the RQ3 correlations. The main measure is savings@A: the largest saving at which a tool's own tasks keep A × their accuracy under `none`, with A ∈ {1, 0.9}. It comes with a Spearman ρ and a bootstrap interval. The secondary measure is grid compressibility, from the judge scores alone.

### 7. MetaTool at 1,000 queries (2026-10-25, 11:41–16:38)

With 300 queries, MetaTool intervals were about ±0.05. `examples/extend_metatool.py` kept the 300 evaluated queries and added 700 more (seed 1) from the same pinned source CSV, giving `data/metatool/queries_1000.json` (193 of the 199 tools are now targets). Token counts for the new ids were added without rerunning LLMLingua-2, and all 10,575 existing count entries were verified unchanged. `run_baselines.py` now keeps rows already in a result file and runs only the missing tasks, so each of the 16 MetaTool conditions runs just the 700 new queries per model. The results were pushed after each model (`d6dfc15` Qwen, `f48b0fb` Llama; log: `logs/metatool1000.log`). Every one of the 32 MetaTool files now holds the same 1,000 query ids with no request errors, and the Δ intervals are about ±0.01–0.03. Qwen's no-compression accuracy moved from 0.537 to 0.587 and Llama's from 0.557 to 0.564, so the new 700 queries are slightly easier for Qwen. Compare MetaTool numbers only within the 1,000-query run.

### 8. BFCL at all 600 items (2026-10-25 18:26 to 23:49)

`examples/extend_bfcl.py` adds every remaining BFCL v3 simple and multiple item (400 + 200; the first sample took 150 + 150) from the same pinned files, with hashes checked. The 300 evaluated items are unchanged. Truncation and LLMLingua-2 ran only on the 697 new descriptions, and all 24,534 existing compressed texts and every existing token count were verified unchanged. The 262 new tool schemas are scored by VGC for both models and get name peakedness. Then all 26 BFCL conditions ran on the 300 new items per model (log: `logs/bfcl600.log`; results `7c0b151` Qwen, `4a06336` Llama). All 52 BFCL files hold 600 rows with no request errors, and the Δ intervals are about ±0.01–0.035. Several BFCL conclusions changed against the 300-item sample. Removing tool descriptions is no longer a significant loss for Qwen. Text-only VGC at τ = 0.95 now ties last-k for Qwen instead of trailing it. Text-only VGC's saving with no significant loss for Llama fell from 29% to 14%. The README gives the current numbers.

### 9. RoTBench with third-turn tasks, n = 175 (2026-10-25 23:49 to 2026-10-26 02:33)

`examples/extend_rotbench.py` adds RoTBench's 70 Clean third-turn tasks (`rotbench_t3_<i>`, category `turn3/<scenario>`) to the 105 first-turn tasks. Each third-turn task passes the turns between the query and the answer as chat history (support added in `f11e670`). The runner (log: `logs/rotbench175.log`) does the following, in order:
1. Adds `third_turn_clean.json` to `ROTBENCH_FILES` in `vgc/benchmarks.py`, but only after the BFCL run has finished. Adding it earlier would make the BFCL pipeline's compress step stop on unscored tools.
2. Builds the baseline tables for the new descriptions.
3. Scores the new tool schemas with VGC for both models, then runs peakedness on them.
4. Runs all 24 RoTBench conditions on the 70 new tasks per model.

Every third-turn tool was already in the catalog (0 new descriptions, 0 new tools), so steps 2 and 3 only refreshed token counts. Results were pushed after each stage (`2ac7bff` tasks, `b7ca9c1` Qwen, `d0cee68` Llama). All 48 RoTBench files hold 175 rows with no request errors. `baselines/summary.md` reports RoTBench pooled and, under "RoTBench by turn", split by turn. On both turns, 11 gold answers have an empty action input, which RoTBench's rule scores as 0. This applies equally to every condition.

### 10. Noisy RoTBench, n = 1,225 (2026-10-26 to 2026-10-29)

`examples/extend_rotbench_noisy.py` adds RoTBench's slight, medium, heavy and union levels, first and third turn, as the separate dataset `rotbench_noisy`, so the clean results are unchanged. Ids are `rotbench_<level>_<i>` and `rotbench_t3_<level>_<i>`; the category starts with the level (`heavy/TG`, `heavy/turn3/TG`). Noisy index i is a perturbed copy of clean task i mod N (N = 105 first-turn, 70 third-turn). The query is identical, and this was checked for all 1,225 tasks. The noise renames tools and parameters, so the gold answers differ.

How it was run:
- **On the Mac** (`examples/run_rotbench_noisy.sh`, 2026-10-26 10:11–18:12): Qwen's `none`, first-k and last-k at every r, and LLMLingua-2 at r = 0.75 and 0.5 (9 files). It was stopped at the user's request.
- **On Campus Cluster** (from 2026-10-28, by the user's decision): everything else. This was Qwen's other 2 baselines and Llama's 11, VGC scoring of the 5,718 noisy schemas (49,567 more atoms per model, 58,164 over 6,988 tools in all), peakedness of the noisy tools, the 13 VGC conditions per model, the failed-row rerun and the final check (`runs_campuscluster/README.md`, unit logs in `runs_campuscluster/logs/units/`).
- **The final check** (2026-10-29 10:37): 48 files, 1,225 rows each.
- **Failed rows:** 9 replies (2 Qwen, 7 Llama) fail the same way on every rerun, because the model repeats itself until Ollama aborts. They are kept and scored wrong, like the clean ones.

How it was analysed: `examples/rotbench_noise.py` writes two files.
- `baselines/rotbench_noisy_by_level.csv`: CF per level × turn against `none` on the same tasks. It has paired intervals and McNemar p-values, with Holm's correction per model, level and turn over the conditions.
- `baselines/rotbench_noise_robustness.csv`: the change against `none` on noisy tasks minus the change on clean tasks, per clean task (copies averaged), with a sign-flip p-value and Holm's correction per model and turn. It also has `noise_cost` rows for what the noise costs without compression.

The script reads every model and condition present, so it also covers the larger models and the later control conditions. The README gives the findings.

Also from 2026-11-12:
- `examples/third_turn_failures.py` writes `baselines/third_turn_rates.csv` and `baselines/third_turn_failures.csv` (the third-turn question, clean and noisy).
- `examples/summarize_vgc.py` reports the noisy tools apart from the clean ones in `vgc/summary.md` (RQ3): `all` is the clean tools only, and the terciles carry a `tool_set` column.

Setting: mixed, by the user's decision. The 7B/8B clean rows and 9 of Qwen's noisy files ran on the Mac; the rest of family 10 ran on several cluster GPU types (`run_meta.json`, `slurm`). The noisy atoms were judged by `qwen3.5:4b-nvfp4` on CUDA and the clean atoms by `qwen3.5:4b` on the Mac. VGC-family comparisons between clean and noisy therefore mix two builds of the judge.

### Scope decisions and their consequences

These choices shape what the results can claim. Each was made by the user, on the date shown.

**2026-10-23: GPT-4.1-mini dropped.** Only the two open models are evaluated. The proposal listed three target models, so every conclusion covers 7–8B open models only.

**2026-10-25: MetaTool grown to 1,000 queries.** This tightened the Δ intervals from about ±0.05 to ±0.01–0.03, at a cost of about 5 h of compute. *Consequence:* MetaTool numbers from before 2026-10-25 16:38 (300 queries) are superseded and must not be mixed with the 1,000-query numbers. The no-compression accuracy changed by +0.05 for Qwen.

**2026-10-25: "run everything" on the other datasets; BFCL grown to the full 600.** BFCL has 600 items in these two categories, and all of them are now used. This is a census of BFCL simple and multiple, not a sample. *Consequences:*
- 262 new schemas had to be scored with VGC, so the per-kind fidelity tables (RQ1) and peakedness correlations (RQ3) change slightly as well, not just accuracy.
- BFCL numbers from before this run are superseded.

**2026-10-25: RoTBench, adding the 70 third-turn clean tasks.** RoTBench's clean first turn was already fully used (105 items), so it could not grow by sampling. The user was offered three options:

| Option | What it adds | Cost | Chosen |
|---|---|---|---|
| Third-turn clean | 70 tasks where the model acts after two earlier tool calls and their results; clean n goes from 105 to 175 | about 4–6 h of runs | **yes** |
| Third turn plus noisy levels | also the slight, medium, heavy and union first-turn versions: the same 105 queries with perturbed tool names and parameters | about 1.5–2 days | no |
| Leave at 105 | nothing; RoTBench reported as low-power | none | no |

*Consequences of the choice:*
- **RoTBench now mixes two task types.** Third-turn tasks include conversation history, so they are harder, have longer prompts, and save a smaller share of the prompt for the same schema saving. Results should be reported pooled (n = 175) **and** split by turn. The category column marks them (`turn3/<scenario>`).
- **The history format is our choice.** Earlier assistant turns go in as assistant messages and tool results as `tool` messages, each rendered by the model's own Ollama chat template. RoTBench's own harness may format the history differently, so absolute third-turn scores are not directly comparable to the RoTBench paper. Comparisons between conditions are unaffected, because every condition uses the same format.
- **Only the tool schemas in the system prompt are compressed.** The history, including earlier tool calls that name parameters, is left intact, so the model can recover some deleted parameter information from it. We expected this to make compression look safer on third-turn tasks. The result was the opposite: 44 of 46 compressed conditions are below no compression on the third turn, by about the same amount whatever the saving (see the README).
- **Still low-power.** n = 175 narrows the RoTBench intervals by only about a quarter (√(105/175) ≈ 0.77). RoTBench conclusions remain weaker than BFCL's or MetaTool's.
- **Robustness to noisy schemas was added later** (2026-10-26, family 10). The noisy levels were first left out here, then run as a separate dataset. Compression does not cost significantly more on noisy schemas (see the README).

### How the runs were driven

- `examples/run_all.sh` runs families 1–6 in order. It is resumable, and commits and pushes after each milestone.
- On 2026-10-23 the runs were interrupted twice: once when the battery ran out (10:22–13:30), and once at about 16:12, when the processes died. They were restarted at 18:31.
- Because finished work is skipped, no result was computed twice or mixed across settings.
- Every run records the Ollama settings, the model digest and the git commit in `run_meta.json`.

### Caveats when reading the results

- **RoTBench is low-power:** n = 175 pooled (one task is 0.0057), with Δ intervals of about ±0.03–0.06. Split by turn it is n = 105 and n = 70, and the intervals are wider again.
- **τ plateaus:** see family 3. Effectively there are three distinct VGC operating points, not five.
- **RQ3 is mostly one task per tool on BFCL and RoTBench:** most tools there have only one or two tasks, so savings@1 and savings@0.9 coincide. MetaTool now has about six tasks per tool (149–164 tools qualify).
- **Interrupted generations:** the CS546 runs share one Mac with other work. Every row's latency fields are real, but throughput figures are not clean benchmarks.
