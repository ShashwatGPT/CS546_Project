# Handoff: what is left to run (branch `shashwat_runs`)

Written 2026-11-27, 18:00 CST, by the Campus Cluster session. **All Campus Cluster runs are stopped**: every `vgc-pool`
job was cancelled at 17:56 CST and no new runs will be started from Campus Cluster. Whoever picks this up runs the
rest on their own machine with the steps below.

## 1. Status

| | |
|---|---|
| Pool units | 990 of 1,014 done |
| Finished and analysed | everything except the full ToolQA run: Exp 1–36, baselines and VGC on all 5 models, noisy RoTBench, held-out catalogue (Exp 26), greedy deletion (Exp 33), verifier-guided compression (Exp 34), VGC-Adapt (Exp 35/36), ToolQA pilot (both agents) |
| Left | **the full ToolQA run, 24 of 32 conditions** (section 2) |
| GPU-hours used | IllinoisComputes 41.6 h (cap 98 h), secondary 755.7 h |

Analysis files are in `runs/analysis/` (`exp_toolqa_react.md` is the ToolQA few-shot pilot; `exp36_pareto.csv` is the
accuracy-against-savings frontier).

## 2. The ToolQA full run

The few-shot agent (`examples/run_toolqa.py --agent react`) runs the 800 ToolQA easy questions under each of 8
conditions, for 2 models and 2 tool catalogues (A: ToolQA's 13 tools; B: those 13 plus 12 BFCL distractors). That is
32 condition files, `runs_toolqa/fewshot/<model>/toolqa_<A|B>/<condition>.jsonl`, 800 rows each.

Runs can be resumed. Each finished question is saved in `<condition>.rows.tmp`, and the 80 pilot rows in
`<condition>.jsonl` are reused. A rerun with `--questions all` skips every question already in either file. The
partial files are committed, so nothing done so far has to be repeated.

| model | cat | none | vgc@0.8 | vgc_kind_b | vgc@0.5 | no_desc | random@s | vgc_text@0.8 | last@s |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:7b | A | done | done | 629 | 392 | 334 | 58 | pilot | pilot |
| qwen2.5:7b | B | done | done | 499 | 308 | 39 | 381 | pilot | pilot |
| llama3.1:8b | A | done | done | 526 | 480 | 11 | 316 | pilot | pilot |
| llama3.1:8b | B | done | done | 506 | 396 | 79 | 367 | pilot | pilot |

How to read the cells:
- **done**: 800 rows.
- **A number**: rows in `.rows.tmp` (out of 800; the 80 pilot rows are reused as well).
- **pilot**: only the 80 pilot rows exist.

About 13,000 episodes are left. On Campus Cluster one condition took about 3 hours on an A40 or H100, with 4 parallel
requests. Expect roughly 50–60 such condition-hours, or about half that with two Ollama servers per 80 GB GPU.

Questions are processed in file order, which is grouped by domain. **Do not analyse partial files**: they cover only
the first domains.

### Results so far (provisional, 4 of the 16 comparisons)

Success is `match`: ToolQA's exact match, or the same number (so `14` counts for the key `14.0`). It is paired against
`none` on the same 800 questions. p is an exact two-sided sign test on discordant pairs, without Holm correction yet.

| model | cat | none | vgc@0.8 | Δ | gained/lost | p | schema tokens saved | episode prompt saved |
|---|---|---|---|---|---|---|---|---|
| qwen2.5:7b | A | 0.383 | 0.396 | +1.4 pts | 55/44 | 0.32 | 7.9% | 6.4% |
| qwen2.5:7b | B | 0.341 | 0.340 | −0.1 pts | 58/59 | 1.00 | 17.3% | 16.8% |
| llama3.1:8b | A | 0.347 | 0.333 | −1.5 pts | 27/39 | 0.18 | 4.2% | 1.2% |
| llama3.1:8b | B | 0.320 | 0.319 | −0.1 pts | 36/37 | 1.00 | 11.5% | 10.8% |

No difference is detectable at τ = 0.8. For scale, the ToolQA paper's ReAct agent with GPT-3.5 is reported at about
37% on easy questions; that figure is from a third-party leaderboard and has not been checked against the paper.

One caveat matters for the write-up. In the pilot, even `no_desc` (every description removed) did not lose
detectably, because the 7 worked examples in the prompt show how each tool is called. The full `no_desc` and
`random@s` results decide whether ToolQA shows anything specific to VGC, or only that this agent needs little of
the descriptions.

### Setup on a new machine (one time)

1. **Repository.**
   ```
   git clone git@github.com:ShashwatGPT/CS546_Project.git && cd CS546_Project && git checkout shashwat_runs
   python3 -m venv .venv-baselines && .venv-baselines/bin/pip install -r requirements-baselines.txt
   ```
   The token counts need the HF tokenizers `Qwen/Qwen2.5-7B-Instruct` and `unsloth/Meta-Llama-3.1-8B-Instruct`
   (`vgc/config.py`, `count_tokenizers`). They download on first use; do not set `HF_HUB_OFFLINE`.

2. **ToolQA and its corpus.** Pick a folder and `export TOOLQA_HOME=<that folder>`. The default
   `/scratch/sg129/toolqa_src` exists only on Campus Cluster.
   - `git clone https://github.com/night-chen/ToolQA $TOOLQA_HOME/ToolQA && git -C $TOOLQA_HOME/ToolQA checkout acf55534d6dcd81df84df7b5d01ebdd14508367a`
   - Download ToolQA's "External Corpus" (Google Drive link in its README, "External Corpus Download"; about 3 GB).
     Unzip it to `$TOOLQA_HOME/corpus/external_corpus`.
   - Build the offline tables (needs pandas):
     ```
     python3 -m venv $TOOLQA_HOME/venv && $TOOLQA_HOME/venv/bin/pip install pandas
     $TOOLQA_HOME/venv/bin/python examples/toolqa_prep.py --tables
     ```
   - Build the retrieval embeddings (torch and transformers; minutes on a GPU, or set `TOOLQA_EMBED_DEVICE=cpu`):
     `.venv-baselines/bin/python examples/toolqa_prep.py --embeddings`
   - Compare the row counts it writes to `runs_toolqa/prep.json` with the committed file. They must match.
     Do not commit a changed `prep.json`.

   The questions, tool schemas, demonstrations and compressed catalogues are already committed (`data_toolqa/`,
   `runs_toolqa/catalogues/`). Do not rebuild them: the rows done so far use exactly these.

3. **Ollama.** Use the same version and model builds as the rows done so far (`environment.lock.campuscluster.json`):
   - **Version:** 0.40.8.
   - **Models:** `qwen2.5:7b-instruct-q8_0` (digest `2d9500c9…`) and `llama3.1:8b-instruct-q8_0` (digest `b158ded7…`).
     Check the digests with `ollama list`, or with `curl $OLLAMA_HOST_URL/api/tags`.
   - **Server:** `OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 ollama serve`. The client sets the context
     (16,384) and decoding itself (temperature 0, from `vgc/config.py`).
   - **GPU memory:** at least 24 GB per model at this context.

   A different GPU can change a few greedy decodes, so record the GPU in your commit message.

### Run (resumes by itself)

For each model `M` in `qwen2.5:7b-instruct-q8_0` and `llama3.1:8b-instruct-q8_0`, and each catalogue `C` in `A` and
`B`:

```
export TOOLQA_HOME=... VGC_RUNS_ROOT=runs_toolqa OLLAMA_HOST_URL=http://127.0.0.1:11434
.venv-baselines/bin/python examples/run_toolqa.py --agent react --model $M --catalogue $C --questions all \
    --conditions vgc_kind_b vgc@0.5 no_desc random@s vgc_text@0.8 last@s
```

- **Order:** the conditions are listed in priority order. If time runs short, the first four answer the main
  question (VGC against no descriptions and random deletion at matched saving).
- **Parallel runs:** separate processes may run different models, catalogues or conditions at once. **Never** run two
  processes on the same condition file.
- **Interruptions:** a killed run loses only the episodes in flight; start the same command again.
- **When a condition finishes:** its `.rows.tmp` becomes `<condition>.jsonl` with 800 rows, and the script prints
  `success=… match=… n=800`.

### Commit

Commit only your own result files, one commit per batch, then push. No force-push. If the push is rejected, run
`git fetch` and `git merge origin/shashwat_runs`; do not rebase.

```
git add runs_toolqa/fewshot && git commit -m "ToolQA full run: <model> <cat> <conditions> (<GPU>)" -- runs_toolqa/fewshot
git push origin shashwat_runs
```

### Analyse (when all 32 files have 800 rows)

```
python3 examples/exp_toolqa.py react
```

This writes `runs/analysis/exp_toolqa_react.{md,csv}`: success, paired gained/lost against `none`, Holm-corrected p
per model and catalogue, schema and episode-prompt savings, and per-domain success. Commit both files. The pilot
version is in the same files now, and the full run replaces it.

Report the result against `none` and against `random@s` and `last@s` at the matched saving. Label the matched-saving
comparison as matched by construction (`examples/build_toolqa.py`), not interpolated.

## 3. Open decisions (Shashwat)

- **MetaTool:** VGC is not on the accuracy-against-savings frontier there; it is on BFCL, RoTBench and noisy
  RoTBench (`runs/analysis/exp36_pareto.csv`). The remaining attempt is Exp 16, the contrastive check, which stopped
  at its gate. Run it or not, and with which gate option.
- **Not run, waiting for a decision:** Exp 17, 20, 21, 23–25 and 27; a second held-out catalogue; which VGC-Adapt
  variant is the default.
- **Dilek's comments on the proposal:** 1, 2, 3 and 5 are writing changes, still to be made in the report. Comment 4
  is Exp 33 (done; it does not help). Comment 6 is covered by the controls and Exp 26. Comment 7 is ToolQA, this run.

### Offline work, no GPU

- Confidence intervals on the frontier table (`exp36_pareto.csv`), so the "on the frontier" claims carry uncertainty.
- RoTBench: check the "None" answers for a scoring artefact.
- Ablation: the rule-only selector against the verifier.

## 3b. Requested 2026-11-30: ToolQA and the held-out catalogue on Qwen 14B, Qwen 32B and Llama 70B

Shashwat asked (AnalysisVGC Tab 0.0, 11:13 CST) for the "not run" cells to be run on Campus Cluster **under
Anushka's account**: ToolQA and the held-out catalogue (Exp 26) for the three larger models. They have only been run on
Qwen 7B and Llama 8B. The sg129 session cannot submit under another account, so **Anushka (or her session) has to
submit these**. Nothing below has been started. **Do not start until Shashwat confirms which set and the GPU-hour cap
(estimates at the end).**

### Models (same pins as the main grid, `environment.lock.campuscluster.json`)

| key | Ollama tag | digest | GPU |
|---|---|---|---|
| q14 | `qwen2.5:14b-instruct-q8_0` | `985c5f25…` | ≥ 40 GB |
| q32 | `qwen2.5:32b-instruct-q8_0` | `37829054…` | 80 GB (H100/A100-80) |
| l70 | `llama3.3:70b-instruct-q4_K_M` | `a6eb4748…` | 80 GB (H100/A100-80) |

Ollama 0.40.8, `OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1`. Judge `qwen3.5:4b-nvfp4` as in the lock. Record the GPU
in every commit message. Token counts use the `qwen2.5` / `llama3.1` tokenizers (`tokenizer_label`), as in the main grid.

### A. ToolQA (setup as in section 2; `TOOLQA_HOME` with the corpus already exists on Anushka's set-up)

Per model `M`:

```
# 1. score the 13 ToolQA tools (minutes); the 12 BFCL distractors' scores already exist in runs/vgc/<M>
export VGC_RUNS_ROOT=runs_toolqa VGC_DATA_ROOT=data_toolqa
.venv-baselines/bin/python examples/score_vgc.py --phase regenerate --model $M --datasets bfcl
.venv-baselines/bin/python examples/score_vgc.py --phase judge --model $M --judge-model qwen3.5:4b-nvfp4 --datasets bfcl
.venv-baselines/bin/python examples/score_vgc.py --phase compress --model $M --datasets bfcl
unset VGC_DATA_ROOT
# 2. build the compressed catalogues (CPU, no model calls; random@s and last@s are matched to vgc@0.8 here)
.venv-baselines/bin/python examples/build_toolqa.py --model $M
# 3. run, one process per catalogue (A and B); resumes by itself
.venv-baselines/bin/python examples/run_toolqa.py --agent react --model $M --catalogue A --questions all \
    --conditions none vgc@0.8 vgc_kind_b random@s no_desc last@s vgc@0.5 vgc_text@0.8 vgc@0.9 vgc@0.95 vgc@0.7
```

The condition list is in priority order. **Core set** (answers "does it save tokens at comparable accuracy?"): the
first four, `none vgc@0.8 vgc_kind_b random@s`. Analyse with `python3 examples/exp_toolqa.py react` (it picks up every
model folder).

### B. Held-out catalogue, Exp 26 (`VGC_DATA_ROOT=data_heldout VGC_RUNS_ROOT=runs_heldout`)

The text baselines (`data_heldout/baselines/`) are already built and do not depend on the model. Per model `M`:

```
export VGC_DATA_ROOT=data_heldout VGC_RUNS_ROOT=runs_heldout
# 1. score the held-out tools (the large item: 3-11 h per model for 7B/8B on one H100)
.venv-baselines/bin/python examples/score_vgc.py --phase regenerate --model $M --datasets bfcl
.venv-baselines/bin/python examples/score_vgc.py --phase judge --model $M --judge-model qwen3.5:4b-nvfp4 --datasets bfcl
.venv-baselines/bin/python examples/score_vgc.py --phase compress --model $M --datasets bfcl
.venv-baselines/bin/python examples/build_vgc.py --model $M --datasets bfcl
.venv-baselines/bin/python examples/build_rule_only.py --with-base --datasets bfcl --models $M
# 2. evaluate (one unit per condition, about 0.5 h each for 7B/8B)
.venv-baselines/bin/python examples/run_baselines.py --model $M --datasets bfcl --conditions \
    none first@0.5 last@0.5 llmlingua2@0.5 no_desc vgc@0.95 vgc@0.8 vgc@0.5 vgc_text@0.8 drop_optional_property \
    vgc_kind_b vgc_kind_b_slimopt vgc_kind_b_rmopt vgc_kind_b_fmt vgc_kind_b_short
```

Analysis: `examples/exp26_heldout.py` has `MODELS` fixed to the two small models (line 36); add the three tags there
before running it. The frozen VGC-Adapt probe is applied in that analysis, from the `none` rows.

### GPU-hour estimate (rough; please check against a first unit)

Scaled from the 7B/8B unit logs. Measured generation speed in `runs/baselines/summary.csv` puts Qwen 14B at about the
same speed as 7B and Qwen 32B and Llama 70B at about 1.5× slower, so the factors are 1, 1.5 and 1.5.

| set | units | GPU-hours |
|---|---|---|
| ToolQA core (4 conditions × 2 catalogues × 3 models) | 24 condition files + 3 scoring | about 95 (3 h per file at 7B/8B) |
| ToolQA full (11 conditions × 2 × 3) | 66 files + 3 scoring | about 265 |
| Exp 26 (scoring + 15 conditions × 3 models) | 3 scoring + 45 eval | about 60–85 (scoring 8–17 h per model is the big item) |
| **Core ToolQA + Exp 26** | | **about 155–180** |

The ToolQA files are the expensive part, not the 70B scoring. Run one condition first (`none` on catalogue A) per
model, and rescale before submitting the rest.

## 4. Rules for this branch

- **No keys or tokens** in any file or commit.
- **Commits:** commit only your own paths, and do not commit files over 95 MB.
- **Do not change** `data/`, `PLAN.md`, `TODOs.md`, or result rows others finished. `runs/vgc/judge_agreement.json`
  has an uncommitted change on Campus Cluster that is not from this session; leave it alone.
- **Campus Cluster pool** (`/scratch/sg129/vgc-pool`, only for someone with that account): it still holds stale
  claims for the 16 interrupted `tqf_*` units. Before restarting workers, remove them with
  `rm /scratch/sg129/vgc-pool/claims/tqf_*`, then run `bash examples/campuscluster_worker.sbatch --top-up`. Do not use
  the pool and a separate machine for the same condition at the same time.
