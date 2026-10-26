# TODOs: what is left, and how to finish it

Written 2026-10-26 18:05 CDT, while the noisy RoTBench run (`rotbench_noisy`, commit 37b020e) is running on the Mac
(M5 Pro, 24 GB). Everything else is finished and pushed: MetaTool at 1,000 queries, BFCL at all 600 items, clean
RoTBench at 175 tasks, every condition for both models, VGC scoring and peakedness, and the write-up (9072de8).

All steps below are resumable. A finished `<condition>.jsonl` is skipped, a partly finished one keeps its rows and runs
only the missing tasks, and `score_vgc.py` / `run_peakedness.py` skip tools already in their output. So the first step
is always to pull what is already in the repo, and then to rerun the same commands.

## 0. Before you start

**Only one machine may run at a time.** The Mac runner pushes after each stage below. Check that it has stopped
(no new commits for a few hours and the last pushed stage is not 5, or ask) before running anything elsewhere.
Two machines writing the same files would duplicate work and conflict on push.

**Fetch the existing results:**

```sh
git clone https://github.com/ShashwatGPT/CS546_Project.git && cd CS546_Project   # or, in an existing clone:
git fetch origin && git checkout shashwat_baselines && git pull --ff-only
git log --oneline -10            # which stages below are already pushed (commit messages name them)
```

**Set up the same environment** (CODE_OVERVIEW.md has the full recipe). Use the same Ollama version and model digests
so new rows are comparable with the existing ones; `run_meta.json` records both.

| What | Value used so far |
|---|---|
| Ollama | 0.40.8 |
| `qwen2.5:7b-instruct-q8_0` | digest 2d9500c94841 |
| `llama3.1:8b-instruct-q8_0` | digest b158ded76fa0 |
| `qwen3.5:4b` (judge) | digest 7f3251fa6878 |

```sh
OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2 \
  OLLAMA_KEEP_ALIVE=30m nohup ollama serve > runs/logs/ollama.log 2>&1 &
ollama pull qwen2.5:7b-instruct-q8_0 && ollama pull llama3.1:8b-instruct-q8_0 && ollama pull qwen3.5:4b
uv venv --python 3.12 .venv-baselines
uv pip install --python .venv-baselines/bin/python "llmlingua==0.2.2" "transformers>=4.44,<4.50" torch
python3 -m unittest discover -s tests -t .      # 157 tests, offline
export VGC_OLLAMA_SETTINGS="ollama serve: OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2, f16 KV cache"
```

Run long jobs under `nohup` (and `caffeinate -is` on a Mac): a job started from an interactive tool session is killed
when that session ends.

## 1. Noisy RoTBench (`rotbench_noisy`): the run in progress

RoTBench's slight, medium, heavy and union levels, first and third turn: 1,225 tasks (735 first-turn, 490 third-turn),
a separate dataset so the clean results are unchanged. Data, loader, baseline tables and token counts are committed
(37b020e). One condition takes about 45–60 min per model, because every noisy task has its own tool list and so
Ollama cannot reuse its prompt cache.

Status at 18:05 on Oct 26: Qwen has 9 of its 11 baseline conditions; nothing else has run yet. The Qwen files so far
are committed with this file.

```sh
M1=qwen2.5:7b-instruct-q8_0; M2=llama3.1:8b-instruct-q8_0
BASE=(none first@0.75 first@0.5 first@0.25 last@0.75 last@0.5 last@0.25 llmlingua2@0.75 llmlingua2@0.5 llmlingua2@0.25 no_desc)
VGCC=(vgc@0.95 vgc@0.9 vgc@0.8 vgc@0.7 vgc@0.5 vgc_text@0.95 vgc_text@0.9 vgc_text@0.8 vgc_text@0.7 vgc_text@0.5
      drop_description drop_param_description drop_optional_property)
```

- [ ] **Stage 1: baselines** (11 conditions per model, about 9–10 h per model). Commit message:
      "Noisy RoTBench (1,225 tasks): baselines for <model>".
      ```sh
      for m in $M1 $M2; do python3 examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $BASE; done
      ```
- [ ] **Stage 2: VGC scoring of the 5,718 new tool schemas** (about 49,600 atoms; about 16 h per model, the longest
      stage). The regenerate and judge phases append one tool per line and skip tools already done, but their output
      is only pushed when the stage finishes, so an interruption before the push repeats the stage on another
      machine. Commit message: "Score VGC atoms for the noisy RoTBench tools (<model>)".
      ```sh
      for m in $M1 $M2; do
        python3 examples/score_vgc.py --phase regenerate --model $m --datasets rotbench_noisy
        python3 examples/score_vgc.py --phase judge      --model $m --datasets rotbench_noisy
        python3 examples/score_vgc.py --phase compress   --model $m
        .venv-baselines/bin/python examples/build_vgc.py --model $m
      done
      ```
- [ ] **Stage 3: VGC conditions** (13 per model, about 11–13 h per model). Needs stage 2 for that model.
      Commit message: "Noisy RoTBench (1,225 tasks): VGC conditions for <model>".
      ```sh
      for m in $M1 $M2; do python3 examples/run_baselines.py --model $m --datasets rotbench_noisy --conditions $VGCC; done
      ```
- [ ] **Stage 4: name peakedness of the noisy tools** (about 4–5 h per model; only used for RQ3).
      Commit message: "Add name peakedness for the noisy RoTBench tools".
      ```sh
      for m in $M1 $M2; do python3 examples/run_peakedness.py --model $m; done
      ```
- [ ] **Stage 5: rerun failed requests.** A request that failed (for example an Ollama HTTP 500) is stored with an
      `error` and scores 0, and its file counts as finished. Known so far: Qwen, `last@0.5`, task `rotbench_heavy_57`.
      Drop such rows and rerun; only the missing tasks run again:
      ```sh
      python3 - <<'EOF'
      import json, pathlib
      for path in pathlib.Path("runs/baselines").glob("*/*/*.jsonl"):
          rows = [json.loads(l) for l in path.read_text().splitlines()]
          bad = [r["id"] for r in rows if r.get("error")]
          if bad:
              print(path, bad)
              path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows if not r.get("error")))
      EOF
      # then rerun stage 1 and 3 commands for the listed model and condition
      ```
- [ ] **Stage 6: check and push.** Every `runs/baselines/*/rotbench_noisy/*.jsonl` has 1,225 rows (24 per model),
      no row has an `error`, the tests pass, and `git status` is clean against origin. Then:
      ```sh
      python3 examples/summarize_baselines.py && .venv-baselines/bin/python examples/plot_baselines.py && python3 examples/summarize_vgc.py
      git add runs/baselines runs/vgc runs/peakedness && git commit -m "..." -- runs/baselines runs/vgc runs/peakedness && git push
      ```

On the Mac all of stages 1–4 run from one script, `$TMPDIR/rotbench_noisy.sh` (log `runs/logs/rotbench_noisy.log`,
ignored by git), which ends with `=== <time> done`. Estimated finish: about the evening of Oct 29 (CDT).

## 2. Analysis and write-up (after section 1)

- [ ] **Report noisy RoTBench by noise level and by turn.** `summarize_baselines.py` has `by_turn` for clean RoTBench
      only. Add the same table for `rotbench_noisy` split by level (the category starts with the level, e.g.
      `heavy/TG`, `heavy/turn3/TG`) and by turn, each against `none` on the same subset, with paired bootstrap CIs and
      McNemar p-values.
- [ ] **Answer the robustness question:** does compression cost more on noisy schemas than on clean ones? Compare each
      condition's Δ on `rotbench_noisy` with its Δ on `rotbench` (same turn), per model, and note that noisy and clean
      tasks are paired (two noisy copies of each clean item for slight, medium and heavy, one for union).
- [ ] **RQ3 with noisy tools:** say whether noisy tools are pooled with the clean ones or reported separately. The
      noisy names are deliberately perturbed, so peakedness is expected to fall.
- [ ] **Update README.md, METRICS.md, runs/README.md** (add family 10: noisy RoTBench, with its dates; move "noisy
      levels" out of the future-work list) and CODE_OVERVIEW.md (`rotbench_noisy`, `examples/extend_rotbench_noisy.py`).
      Check every number against the tables, then commit and push.

## 3. Open questions (not started)

- [ ] **Why does compression hurt on third-turn tasks whatever it removes?** On clean third-turn tasks 44 of 46
      compressed conditions are below `none`, by about the same amount for light compression and for no descriptions
      (McNemar p 0.035–0.07). Look at the replies: does any change to the schema make the model repeat or abandon the
      earlier calls in the history? The noisy third-turn results (490 tasks) will give more data on this.
- [ ] Calibrate the semantic judge against human labels, and make it stricter on enum values and enumerations.
- [ ] The rest of the "To do" list in README.md (production `Compressor`/`SchemaCache`, more atom kinds, MCP and
      Anthropic schema keys, coarse-to-fine scoring, marker styles, pySBD, the joint beam).

## Out of scope (decided)

- GPT-4.1-mini: dropped by the user; conclusions cover 7–8B open models only (runs/README.md, "Scope decisions").
