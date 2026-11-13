# Code overview

A map of the repository: what each part does, how data flows through it, and how to run every piece. The README
explains the method and records results; this file is the guide to the code.

## The idea in one paragraph

Agents resend every tool's JSON schema with every request. Verifier-gated compression (VGC) deletes a piece of a schema
only if the model can put it back: each deletable piece (an *atom*) is hidden, the model regenerates it closed-book
from the rest of the schema, a judge scores the reconstruction in [0, 1], and every atom whose score is at least the
aggression threshold `τ` is deleted. Scores are computed once, so sweeping `τ` is free. The paper compares VGC against
no compression, truncation (first k and last k tokens) and LLMLingua-2 on MetaTool, BFCL and RoTBench.

## Layout

```
vgc/                     the library (standard library only)
  core.py                Atom, the atom tree helpers, deletions_at (the independent τ rule)
  schema.py atomizer.py caller.py judges.py compressor.py cache.py
                         abstract interfaces: Schema, Atomizer, ToolCaller, Judge, Compressor, SchemaCache
  tool_schema.py         ToolSchema: the BFCL/RoTBench function schema (and MetaTool name + description)
  tool_atomizer.py       ToolSchemaAtomizer: atomize, mask (for regeneration), delete (for the final schema)
  prompts.py             closed-book regeneration prompt and reply parsing
  pipeline.py            Pipeline.run_pipeline: score every atom once, compress at every τ (optional joint beam)
  judges.py              ExactJudge, CoverageJudge, SemanticJudge (LLM), FidelityJudge (dispatch by atom kind)
  local.py               LocalChatClient (OpenAI-compatible), LocalToolCaller, OllamaChatClient (native, with timings)
  datasets.py            MetaTool catalog loader for the VGC runner
  baselines.py           first-k / last-k truncation and LLMLingua-2 applied to description text; vgc@τ, vgc_text@τ and drop_<kind> conditions
  peakedness.py          tool-name peakedness, name agreement and exact-name rate (RQ3)
  benchmarks.py          MetaTool / BFCL / RoTBench tasks, prompts and scorers
  stats.py               RQ1–RQ3 tables over atom scores; bootstrap and paired CIs, McNemar, Spearman CI, Pareto, Markdown/CSV
  config.py              every hyperparameter (HYPERPARAMETERS)
  validation.py          strict JSON and number checks
examples/
  demo_*.py              offline demos of atomizing, masking, prompts, stats and the pipeline
  run_metatool.py        VGC scoring of MetaTool schemas with a local model and judge
  fetch_benchmarks.py    download pinned benchmark files and write the seeded samples in data/
  build_baselines.py     precompute baseline-compressed descriptions and token counts (needs transformers, llmlingua)
  run_baselines.py       evaluate the baselines with an Ollama model; resumable
  summarize_baselines.py accuracy, compression, cost; RQ1 ablations, RQ2 matched savings, Pareto, monotonicity; RoTBench by turn
  rotbench_noise.py      noisy RoTBench by level and turn, and its change against clean RoTBench per clean task
  third_turn_failures.py RoTBench third turn: loss/gain rates per turn, and each reply's failure class
  plot_baselines.py      accuracy against schema tokens saved (needs matplotlib)
  score_vgc.py           VGC on every benchmark schema: regenerate, judge, compress (two phases, resumable)
  build_vgc.py           token counts for VGC's compressed schemas (needs transformers)
  run_peakedness.py      name peakedness for every benchmark tool (N=32, t=0.4, α=0.2)
  summarize_vgc.py       VGC scoring cost, RQ1 fidelity by component, RQ3 savings@A against peakedness
  run_all.sh             every remaining step in order; resumable; commits and pushes results
  extend_metatool.py extend_bfcl.py extend_rotbench.py extend_rotbench_noisy.py
                         grow a sample (or add the noisy RoTBench levels) without changing evaluated items
  run_rotbench_noisy.sh  experiment 10 (noisy RoTBench), resumable; checks the environment first
  check_environment.py   refuses to run unless the machine matches environment.lock.json
  start_ollama.sh        starts `ollama serve` with the pinned settings
  drop_failed_rows.py    removes failed requests from result files so they are run again
data/
  metatool/              199-tool catalog, 25-tool schema sample (VGC), 300 + 700 seeded queries (`queries_1000.json` is used), provenance
  bfcl/                  all 400 simple + 200 multiple BFCL v3 items with ground truth (`sample_600.json`; `sample_300.json` was the first sample), provenance
  rotbench/              all 105 Clean first-turn and 70 Clean third-turn RoTBench items, provenance;
                         noisy/: all slight, medium, heavy and union items, both turns (dataset rotbench_noisy)
  baselines/             compressed_text.json, token_counts.json, provenance.json (from build_baselines.py)
runs/baselines/          per-task results (<model>/<dataset>/<condition>.jsonl) for baselines and vgc@τ, summary.*
runs/vgc/<model>/        regenerations.jsonl, scores.jsonl, compressed_tools.json, token_counts.json, atom_* tables
runs/vgc/summary.md      VGC cost, RQ1 and RQ3 tables;  runs/peakedness/<model>.jsonl  per-tool name samples
tests/                   unittest suite; no server or model download needed
environment.lock.json    the pinned setting (machine, Ollama, model digests, Python, packages, tokenizers)
requirements-baselines.txt  exact packages of .venv-baselines
PLAN.md TODOs.md         what has been run and how it works; how to install, run and resume, and what is left
```

## Two flows

**VGC scoring (the method).** `ToolSchema` → `ToolSchemaAtomizer.atomize` gives a tree of atoms (description →
sentences, parameter description → sentences, enum → values, default, optional property). The call contract (name,
property keys, types, `required`) is never an atom. For each atom, `mask` hides it and leaves a `[MASK:kind]`
marker plus the first 15% of its words; `LocalToolCaller.regenerate_closed_book` asks the model to rebuild it with no
tools or retrieval; `FidelityJudge` scores it (exact for enums and defaults, coverage for optional properties, an LLM
judge for text). `deletions_at(scores, τ)` keeps the coarsest passing atoms and spares the weakest child of a failing
parent; `delete` builds the compressed schema. `examples/run_metatool.py` runs this end to end.

**Baselines (the comparison).** `fetch_benchmarks.py` writes pinned samples → `build_baselines.py` compresses every
description under each condition and counts schema tokens with each model's tokenizer → `run_baselines.py` builds
each task's prompt with the compressed tools, queries Ollama, and scores the reply → `summarize_baselines.py` writes
the tables. Baselines touch only description text (tool and parameter descriptions, recursively), the same content
VGC may delete, and never the call contract, so every compressed schema still describes the same valid calls.

**VGC on the benchmarks.** `score_vgc.py --phase regenerate` has the target model rebuild every masked atom of every
unique schema (1,270 schemas, 8,597 atoms); `--phase judge` scores the stored rebuilds with `FidelityJudge`
(judge `qwen3.5:4b`, thinking off); `--phase compress` applies `deletions_at` at each `vgc_eval_taus` and writes
`compressed_tools.json`. These are the steps of `Pipeline._score_atom` split in two so the target and the judge never
share GPU memory. `build_vgc.py` counts tokens, and `run_baselines.py --conditions vgc@0.8 ...` evaluates them. Scores
belong to the model that regenerated them, so each target model has its own folder.

## Conditions

| Condition | What happens to each description |
| --------- | -------------------------------- |
| `none` | unchanged |
| `first@r` | keep the first `r` share of its tokens (Qwen2.5 tokenizer for every model, so all models see the same schemas) |
| `last@r` | keep the last `r` share |
| `llmlingua2@r` | LLMLingua-2 (`xlm-roberta-large-meetingbank`) at rate `r` |
| `no_desc` | removed entirely: names and the call contract only, the floor of description compression |
| `vgc@τ` | VGC: every atom whose reconstruction scored at least τ is deleted (descriptions, sentences, enums, defaults, optional-property content); τ ∈ {0.95, 0.9, 0.8, 0.7, 0.5} |
| `vgc_text@τ` | VGC restricted to description text (tool and parameter descriptions and their sentences), the same content the baselines edit; enums, defaults and optional properties stay |
| `drop_<kind>` | RQ1 ablation: every atom of one kind deleted, no τ gate (`description`, `param_description`, `optional_property`, `enum` with its values, `default`); tables from `score_vgc.py --phase compress` |

`r` ∈ {0.75, 0.5, 0.25} (`baseline_ratios` in `vgc/config.py`). A truncation keeps at least one token of a nonempty
field.

## Benchmarks and metrics

| Dataset | Tasks | Prompt | Metrics |
| ------- | ----- | ------ | ------- |
| MetaTool | 1,000 seeded single-tool queries (`queries_300.json` plus 700 from `examples/extend_metatool.py`) | all 199 tools, one JSON per line; reply `{"tool": name}` | selection accuracy |
| BFCL v3 | all 400 `simple` + 200 `multiple` | BFCL-style function list; reply a JSON list of calls | selection (function name), arguments (BFCL AST rules) |
| RoTBench | 105 Clean first-turn + 70 Clean third-turn (`turn3/<scenario>`) | RoTBench's own system prompt with the tool list replaced; third-turn tasks add the earlier turns as assistant and tool messages | TS, PI, CF (official rules) |

- **BFCL arguments** follow BFCL's AST checker: every ground-truth parameter matches one allowed value or is
  legitimately omitted (`""` allowed); no unknown parameter; strings compare case-insensitively ignoring ` ,./-_*^`;
  an integer parameter rejects floats; a float parameter accepts integers; nested dicts and lists recurse; the call
  count must match.
- **RoTBench** mirrors `Code/Evaluation/evaluate.py`: any listed answer may match; an empty action input scores
  nothing (8 first-turn and 3 third-turn Clean items have `{}` as gold, so the ceiling is 164/175); answer values `"None"` are ignored for CF;
  `finish`/`ask_to_user` need no content match. The only leniency: text after the action-input JSON is ignored.

**Meta-metrics** recorded per task and summarized per condition:

- schema tokens (the tool block, with the target model's tokenizer) and the share saved against `none`; full prompt
  tokens and the server-reported prompt token count
- `parsed` (reply had the required shape), `hallucinated` (named a tool not offered), `truncated` (hit the token limit)
- wall-clock latency p50/p95, prompt-eval and generation durations, generation tokens/s
- paired change in the main metric against `none`, tasks gained and lost, exact McNemar p-value
- 95% percentile-bootstrap intervals for every accuracy
- reproducibility: Ollama version, model digest and quantization, machine, git commit, dataset hashes, LLMLingua-2
  compression time per condition

Latency and generation speed come from a run with 4 concurrent requests and a warm prompt cache (MetaTool's
inventory is the same in every prompt), so they describe throughput on this setup, not single-user latency.

## Running

**To resume or run anything now, follow [TODOs.md](TODOs.md):** it pins one setting (`environment.lock.json`,
checked by `examples/check_environment.py`) and has the install steps. The commands below show how the pieces fit.

```sh
python3 -m unittest discover -s tests -t .          # everything offline
python3 examples/demo_pipeline.py                   # the method on a toy model and judge
```

Baselines, from scratch (macOS, Apple Silicon):

```sh
brew install ollama uv
OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 ollama serve   # own terminal
ollama pull qwen2.5:7b-instruct-q8_0
ollama pull llama3.1:8b-instruct-q8_0

python3 examples/fetch_benchmarks.py                # only to regenerate data/ (already committed)

uv venv --python 3.12 .venv-baselines               # only to regenerate data/baselines (already committed)
uv pip install --python .venv-baselines/bin/python "llmlingua==0.2.2" "transformers>=4.44,<4.50" torch
.venv-baselines/bin/python examples/build_baselines.py

python3 examples/run_baselines.py --model qwen2.5:7b-instruct-q8_0 --limit 8   # smoke test
python3 examples/run_baselines.py --model qwen2.5:7b-instruct-q8_0             # full run, resumable
python3 examples/run_baselines.py --model llama3.1:8b-instruct-q8_0
python3 examples/summarize_baselines.py             # runs/baselines/summary.md, .csv, .json
```

VGC and peakedness, per model (or all of it, detached: `nohup zsh examples/run_all.sh > runs/logs/run_all.log 2>&1 &`):

```sh
ollama pull qwen3.5:4b                                                   # the semantic judge
python3 examples/score_vgc.py --phase regenerate --model qwen2.5:7b-instruct-q8_0
python3 examples/score_vgc.py --phase judge      --model qwen2.5:7b-instruct-q8_0
python3 examples/score_vgc.py --phase compress   --model qwen2.5:7b-instruct-q8_0
.venv-baselines/bin/python examples/build_vgc.py --model qwen2.5:7b-instruct-q8_0
python3 examples/run_baselines.py --model qwen2.5:7b-instruct-q8_0 --conditions none vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5
python3 examples/run_baselines.py --model qwen2.5:7b-instruct-q8_0 --datasets bfcl rotbench --conditions none vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
python3 examples/run_baselines.py --model qwen2.5:7b-instruct-q8_0 --datasets bfcl --conditions none drop_description drop_param_description drop_optional_property drop_enum drop_default
python3 examples/run_peakedness.py --model qwen2.5:7b-instruct-q8_0
python3 examples/summarize_vgc.py                   # runs/vgc/summary.md, rq3_tools.csv, rq3_savings_at_accuracy.csv
```

Start `ollama serve` with `OLLAMA_MAX_LOADED_MODELS=2` and run it (and long jobs) under `nohup`: a job started from
an interactive tool session is killed when that session ends.

`--datasets`, `--conditions` and `--limit` narrow a run. A finished `<condition>.jsonl` is skipped, so rerunning
after an interruption continues. `OllamaChatClient` points at any Ollama server (`--base-url`); `LocalChatClient`
covers OpenAI-compatible servers.

## Models on a Mac

| Model (paper) | Local? | How it runs here |
| ------------- | ------ | ---------------- |
| Qwen2.5-7B-Instruct | yes | Ollama `qwen2.5:7b-instruct-q8_0` (8-bit, ~8 GB) |
| Llama-3.1-8B-Instruct | yes | Ollama `llama3.1:8b-instruct-q8_0` (8-bit, ~8.5 GB) |
| GPT-4.1-mini | no (closed weights) | API only; not run yet. Needs an OpenAI key; `LocalChatClient` already speaks the OpenAI protocol, but the baseline runner uses Ollama's native API, so a small OpenAI client for the runner is the remaining step |
| LLMLingua-2 (baseline compressor) | yes | `xlm-roberta-large` on MPS, offline in `build_baselines.py` |
| Qwen3.5-4B judge (VGC) | yes | Ollama |

8-bit weights are close to the paper's full-precision models; fp16 (~15–16 GB) also fits in 24 GB of memory but
runs at about half the speed. Numbers from quantized models should be labelled as such.

## Not yet implemented

- GPT-4.1-mini runs (waiting for the go-ahead and an API key)
- Judge calibration against human labels (Appendix C.4)
- Joint (beam) compression downstream; only the independent rule is evaluated
- (RoTBench noisy levels are done: dataset `rotbench_noisy`, experiment 10, analysed by `examples/rotbench_noise.py`)
- The open issues listed in the README (joint guarantees, coarse optional-property atoms, rule-based sentence splitter)
