# Plan: every VGC experiment with gpt-4o-mini as the target model

Branch: `other_runs` (made from `shashwat_runs` at 1938306, 2026-11-11). This file is the brief for whoever (a person or
an AI agent) runs it. Nothing in this plan has been run yet. Read section 0 before you touch anything.

## 0. Rules (from Shashwat; they hold on this branch too)

- **No API keys or tokens in any file, commit, log or command line.** The key lives only in the environment variable
  `OPENAI_API_KEY` of the shell that runs the jobs. Code reads it with `os.environ`; it is never printed, written to
  `run_meta.json`, or passed as a CLI argument. Before every commit: `git diff --cached | grep -iE 'sk-|api[_-]?key'`
  must print nothing.
- Work only on `other_runs`. Never force-push. If a push is rejected: `git fetch` + `git merge`, never rebase.
- Do not modify `data/` files that exist, `PLAN.md`, `TODOs.md`, or any result under `runs/` that another model
  produced. New outputs go to new files (section 4).
- No committed file over 95 MB (`git ls-tree -r -l HEAD | awk '$4>95000000'` must print nothing); large tables are
  sharded by `vgc/shards.py` (80 MB per shard).
- Commit results only from committed code (`examples/check_environment.py` checks this on Campus Cluster).
- Matched-savings numbers are interpolated and must be labelled so. Never write that random deletion "matches" VGC.
- Results from gpt-4o-mini are a **separate setting** from the local models (a different serving stack and
  tokenizer; the API is not bit-for-bit deterministic). Report them next to the local models, not pooled.

## 1. What stays the same, what changes

Same as the local models (so the comparison is clean):
- datasets and task sets: MetaTool (1,000), BFCL v3 simple + multiple (600), RoTBench clean (175), noisy RoTBench (1,225);
- every condition name and its table, the τ rule, the atomizer, the prompts, `max_tokens` per dataset;
- **the judge**: `qwen3.5:4b-nvfp4` on Ollama, judging the regenerations that gpt-4o-mini writes. Only the regenerate
  step (and every downstream evaluation) uses gpt-4o-mini. An all-API variant (gpt-4o-mini also judging) is optional,
  is a different setting, and must be labelled `judge=gpt-4o-mini`;
- truncation baselines (first-k, last-k, LLMLingua-2) keep counting with the Qwen tokenizer
  (`truncation_tokenizer`), so gpt-4o-mini sees exactly the same compressed schemas as every other model;
- temperature 0, seed 0 (`seed` is best effort on the API).

Different:
- **Model snapshot**: pin `gpt-4o-mini-2024-07-18` (not the moving alias `gpt-4o-mini`). Folder slug:
  `gpt-4o-mini-2024-07-18` (as `examples/run_baselines.py:slug`).
- **Token counts** (savings): gpt-4o-mini uses the `o200k_base` encoding. Add a count tokenizer with label `o200k`
  (section 2c). Savings are then measured with the model's own tokenizer, as for Qwen and Llama.
- **Nondeterminism**: the API can answer an identical request differently. Measure it (phase 1b) and report it next to
  every difference, the way `runs/baselines/noise_floor*.csv` does for the local models.
- **Cost and rate limits** (section 5).

## 2. Code changes (do these first, with tests, in one commit per item)

### 2a. An API client with the Ollama client's interface (`vgc/local.py`)

`OllamaChatClient` (`vgc/local.py`, around line 167) is what every script uses. Its `complete(prompt, *, purpose,
system, max_tokens, temperature, seed, history)` sends Ollama's native `/api/chat`. Add `OpenAIChatClient` with the
**same `complete()` signature and the same `records` / row fields**, so callers do not change:
- POST `{base_url}/chat/completions` (default `https://api.openai.com/v1`) with `model`, `messages` (system, then
  `history` turns, then user), `temperature`, `seed`, `max_tokens`. No `tools` parameter: the tool schemas stay in the
  prompt text, exactly as for the local models (the prompt is the experiment).
- `Authorization: Bearer` from `os.environ["OPENAI_API_KEY"]`; refuse to start if it is missing. Keep the no-redirect
  opener that `LocalChatClient` already uses.
- Record per request: `usage.prompt_tokens`, `usage.completion_tokens`, `usage.prompt_tokens_details.cached_tokens`,
  `system_fingerprint`, `model` (the resolved snapshot), `id`, `finish_reason`. Map them onto the row fields the Ollama
  client fills (`server_prompt_tokens`, `completion_tokens`); leave Ollama-only timing fields `null`.
- Retries: 429 and 5xx with exponential backoff and jitter (honour `Retry-After`), at most 8 tries; a request that still
  fails becomes an error row (`status: failed`, `error: ...`) exactly as with Ollama, so
  `examples/drop_failed_rows.py` and the rerun logic work unchanged. `finish_reason` `length` or `content_filter` is an
  error row too.
- `name` property: hash of base URL, model, temperature, max_tokens, seed (as the Ollama client does).
- Tests (`tests/`): a fake HTTP server (stdlib `http.server`) that checks the payload, returns usage, simulates a 429
  then a 200, and a 400; assert no key appears in `records` or in `name`.

### 2b. A `--provider` switch in every script that calls the target model

Add a helper (e.g. `vgc/local.py: make_client(provider, model, base_url, **kwargs)`) and a flag
`--provider {ollama,openai}` (default `ollama`, so nothing existing changes) to:

| Script | Calls the target model for |
|---|---|
| `examples/run_baselines.py` | every evaluation (all conditions) |
| `examples/score_vgc.py` | `--phase regenerate` only (the judge phase stays on Ollama: add `--judge-base-url`) |
| `examples/rewrite_easytool.py` | E24 EASYTOOL rewrites |
| `examples/run_peakedness.py` | RQ3 name peakedness (sampling at T = 0.4; no logprobs needed) |
| `examples/score_contrast.py` | E13 contrastive test |
| `examples/run_metatool.py` | already takes `VGC_API_KEY`; switch it to `OPENAI_API_KEY` and the same helper |

In `run_baselines.py`: `server_info()` queries Ollama's `/api/show`; for `openai` record
`{"provider": "openai", "model": <resolved snapshot>, "system_fingerprints": <set seen>}` instead. Keep
`--workers` (concurrency) and make it the rate-limit knob.

### 2c. The `o200k` count tokenizer

- `requirements-baselines.txt`: add `tiktoken` pinned to one version; record it in a new lock (2e).
- `vgc/config.py: count_tokenizers` has `(label, HF repo)` pairs loaded by `HFTokenizer`. Add `("o200k", "tiktoken:o200k_base")`
  and teach the tokenizer loader to build a tiktoken encoder for names starting `tiktoken:` (same `.encode()`
  interface). Do not change the two existing entries.
- `examples/run_baselines.py: tokenizer_label()` returns `"o200k"` for models starting with `gpt-`.
- Every builder that loops over `count_tokenizers` or calls `tokenizer_label` then also counts for `o200k`:
  `build_baselines.py`, `build_vgc.py`, `build_tier1.py`, `build_e21_kinds.py`, `build_selective_context.py`,
  `extend_*.py`, `e21_deleted_by_kind.py`. **Do not rewrite `data/baselines/token_counts.json`**: write the `o200k`
  counts to a new file (e.g. `data/baselines/token_counts_o200k.json`, same layout) and have `run_baselines.py` read
  the label's file. Check that the `qwen2.5` and `llama3.1` counts of every existing file are byte-identical after your
  builds (`examples/check_tables_kept.py` does this for `runs/vgc/<model>` and `runs/text_baselines`).

### 2d. Analysis scripts that list models

`examples/e18_paired.py` (`MODELS`, `E21_REFS`), `e16_opaque.py`, `e22_retrieval.py`, `e11_k3.py`, `e15b_judge.py`
iterate fixed model lists; `e24_matched.py` and `summarize_baselines.py` glob every model folder. Add a `--models`
argument (default: unchanged) or a small wrapper like `examples/e18_scale.py` that calls `e18(..., models=...)`, and
write **new** CSVs (e.g. `runs/baselines/e18_gpt4omini.csv`), with Holm's correction within gpt-4o-mini's rows only.

### 2e. An environment lock for API runs

`environment.lock.openai.json`: model snapshot, endpoint, `tiktoken` version, the judge's Ollama digest and settings
(copy from `environment.lock.campuscluster.json`), the branch `other_runs`. `examples/check_environment.py --lock
environment.lock.openai.json` should check what applies (no target-model GPU; the judge's Ollama only for the judge
phase).

## 3. Runbook (in this order; vanilla first)

Setup (once): `git checkout other_runs`, create the venv from `requirements-baselines.txt`, `export
OPENAI_API_KEY=...` in the shell only (never in a file), and for the judge phase an Ollama server with the pinned
settings (`examples/start_ollama.sh`; on Campus Cluster use an H100 job as `examples/campuscluster_unit.sh` does).
Set `M=gpt-4o-mini-2024-07-18`. Each command resumes: finished rows are kept and only missing tasks run.

**Phase 1: smoke test and noise floor**
```
python3 examples/run_baselines.py --provider openai --model $M --conditions none --limit 20 --workers 4
python3 examples/run_baselines.py --provider openai --model $M --conditions none --workers 16
```
1b. Nondeterminism: run `none` a second time into a separate folder (`--out runs/baselines_repeat`) on all four
datasets and count flips per dataset (adapt `examples/noise_floor.py`, which pairs byte-identical prompts). Report
the flip rate; it is the floor for every difference below.

**Phase 2: plain baselines without VGC** (11 conditions x 4 datasets)
```
python3 examples/run_baselines.py --provider openai --model $M --datasets metatool bfcl rotbench rotbench_noisy \
  --conditions none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 \
               llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc --workers 16
```
(First build the `o200k` counts for these tables: section 2c.)

**Phase 3: VGC scoring** (the regenerations by gpt-4o-mini, judged by the local judge)
```
python3 examples/score_vgc.py --phase regenerate --provider openai --model $M \
  --datasets metatool bfcl rotbench rotbench_noisy --workers 16          # API
python3 examples/score_vgc.py --phase judge --model $M --judge-base-url http://localhost:11434 \
  --datasets metatool bfcl rotbench rotbench_noisy                         # local GPU, judge qwen3.5:4b-nvfp4
python3 examples/score_vgc.py --phase compress --model $M
.venv/bin/python examples/build_vgc.py --model $M
```

**Phase 4: plain VGC** (10 conditions x 4 datasets, plus the RQ1 ablations)
```
python3 examples/run_baselines.py --provider openai --model $M --datasets metatool bfcl rotbench rotbench_noisy \
  --conditions vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 \
               vgc_text@0.5 drop_description drop_param_description drop_optional_property --workers 16
```
Stop here and check (section 6) before going on: phases 1 to 4 are the core result.

**Phase 5: controls and extensions** (tables first: `.venv/bin/python examples/build_tier1.py --models $M --datasets
metatool bfcl rotbench rotbench_noisy`, then `examples/check_tables_kept.py` on every other model's folder)

| Exp. | Conditions | Datasets |
|---|---|---|
| E18 | `random@{0.95,0.8,0.5}_s{0,1,2}`, `inverse@{0.95,0.8,0.5}` | all four |
| E12 | `vgc_kind_a`, `vgc_kind_b` | all four |
| E20 | `xfer_vgc@τ`, `xfer_vgc_text@τ` (τ 0.95, 0.8, 0.5): gpt-4o-mini with Qwen-7B's tables, and Qwen-7B with gpt-4o-mini's (needs `build_tier1.py` to pair them; savings are measured with each model's own tokenizer, so say so) | all four |
| E21K | `drop_enum`, `drop_default`, `vgc_keepstruct@{0.8,0.5}` (tables: `build_e21_kinds.py --models $M`) | BFCL |
| E24 | `easytool` (after `rewrite_easytool.py --provider openai --model $M --datasets metatool bfcl rotbench rotbench_noisy`), `selective_context@{0.75,0.5,0.25}` (after `build_selective_context.py` adds `o200k` counts) | all four |
| E16 | `opaque_none`, `opaque_vgc@τ`, `opaque_scrub_none`, `opaque_scrub_vgc@τ` | BFCL, MetaTool |
| E22 | `bm25top{5,10}`, `bm25top{5,10}_vgc_text@0.8`, `dense{5,10}`, `dense{5,10}_vgc_text@0.8`, `dense10_vgc@0.5` | MetaTool |
| E14 | `hist_vgc@τ`, `hist_vgc_text@τ` (τ 0.95, 0.8, 0.5) | RoTBench, noisy RoTBench |
| E13 | `score_contrast.py --provider openai --model $M`, then `vgc_contrast@{0.95,0.8,0.5}` | MetaTool |
| RQ3 | `run_peakedness.py --provider openai --model $M` | all four |

E15b (the 70B judge) and E11 (three judge samples) re-judge stored regenerations: run them on gpt-4o-mini's
regenerations only if time allows (they need a GPU, not the API).

**Phase 6: analysis** (CPU; new CSVs only)
- `summarize_baselines.py`, `plot_baselines.py`, `summarize_vgc.py` (they glob the new folder).
- E18 paired tests as `examples/e18_scale.py` with `models=("gpt-4o-mini-2024-07-18",)` ->
  `runs/baselines/e18_gpt4omini.csv`; E12/E24 by rerunning `examples/e24_matched.py` (it globs every folder; give
  gpt-4o-mini its own Holm group as it already does for the 7B/8B and the large models); E16/E22 with `--models`.
- Report, next to the local models: the BFCL argument curve (accuracy vs tokens saved), VGC vs random and
  lowest-score-first (C1), own vs transferred tables (C2), noisy vs clean (C5), and the noise floor from phase 1b.

## 4. Outputs and commits

- `runs/baselines/gpt-4o-mini-2024-07-18/<dataset>/<condition>.jsonl` and `run_meta.json`;
  `runs/vgc/gpt-4o-mini-2024-07-18/` (regenerations, scores, tables); `runs/peakedness/gpt-4o-mini-2024-07-18.jsonl`;
  new CSVs under `runs/baselines/`; a short `runs_openai/README.md` with dates, snapshot, spend and anything unusual.
- Commit one family at a time with `git commit -- <paths>` (only your paths) and push to `origin other_runs`.
- Commit trailer used in this repo: `Co-Authored-By: ...` and the session link of whoever ran it.

## 5. Cost and time (estimates; check current prices and your rate limits first)

Measured on Qwen2.5-7B (same prompts; o200k counts differ by a few percent): all of phases 2 to 5 used about **433 M
prompt tokens and 8 M completion tokens** (MetaTool alone 304 M, because every prompt carries 199 tools), and VGC
regeneration about **31 M prompt and 1.5 M completion tokens** in 58 k requests. The judge is local and costs no API.

At gpt-4o-mini list prices when this plan was written (USD 0.15 per 1 M input, 0.60 per 1 M output; cached input
half price; the Batch API half price) the whole plan is about **USD 75** at standard prices, less with prompt caching
(MetaTool's 199-tool block is a long shared prefix) or the Batch API (about USD 40). Phases 1 to 4 alone are about a
third of that. **Verify current prices before starting** and set a hard spend limit on the API project.

Time is set by the rate limit (tokens per minute): about 470 M tokens at 200 k TPM is about 40 h; at 2 M TPM about
4 h. Use `--workers` to stay under the limit (the client backs off on 429). The judge phase needs a GPU for about 6 h
(as for the 7B model on an H100). For MetaTool the Batch API is the cheapest route; it needs a small exporter and
importer around `run_baselines.py` (write the requests as JSONL, submit, then write the rows in the same format).

## 6. Checks before each push

- Every result file has every task: MetaTool 1,000, BFCL 600, RoTBench 175, noisy RoTBench 1,225 rows; count the error
  rows and rerun them (`drop_failed_rows.py`, then the same command). Report any that stay (as the local models' 30
  "token repeat limit reached" rows are reported).
- `python3 -m unittest` passes; `check_tables_kept.py` passes for every other model's folder; no key in the diff; no
  file over 95 MB.
- `run_meta.json` records the snapshot, `system_fingerprint`s seen, provider, settings and the code commit.

## 7. Risks

- **Nondeterminism**: measured in phase 1b; a difference smaller than the noise floor is not a finding.
- **Snapshot retirement**: pin the dated snapshot; if it is retired mid-run, stop and record where.
- **Content filtering or refusals** become error rows; count and report them.
- **Rate limits and cost overruns**: concurrency via `--workers`; a spend cap on the API project.
- **Comparability**: the API's chat template is not visible; savings are in o200k tokens; report gpt-4o-mini as its
  own setting.
