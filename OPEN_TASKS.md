# Open tasks

As of 15 Nov 2026, 20:15 CST (latest `shashwat_runs` commit checked: 18:53, `5de1080`; `Anushka_ICRN` checked in at 20:08 CST). Unit counts in section 2 are
from `lanes/ALLOTMENT.md` (16 Nov 00:40Z, i.e. 15 Nov 18:40 CST); Campus Cluster keeps finishing units after that.

The `Anushka_ICRN` lane checked in on 16 Nov, 02:08 UTC, well before its 18:00 UTC deadline, and is running its 10
units. About 140 units of the AnalysisVGC 10.3 round
(Exp 7–16) remain overall, split between Campus Cluster and three ICRN lanes ([lanes/ALLOTMENT.md](lanes/ALLOTMENT.md)).
This file lists everything left; [TODOs.md](TODOs.md) keeps the run instructions and the experiment rules, and
[lanes/README.md](lanes/README.md) the lane procedure.

## Status

| Item | State |
|---|---|
| `Anushka_ICRN` lane | Checked in 16 Nov 02:08Z; Qwen calibration 50/50; `nr_qwen_dense3` done 02:13Z (264 s); running `nr_qwen_dense20` (unit 2 of 10); inbox entry of 00:40Z answered |
| Cluster pool | 687 of 832 units committed; about 140 left (Exp 7–16), 22 of them allotted to the three lanes |
| PR #3 (`noisy-by-level` into `shashwat_runs`) | Open, review requested from Shashwat, merges cleanly; merge only when the pool is idle |
| E15 human labels | Annotator 1: 75 / 200; annotator 2: not started |

## 0. Anushka_ICRN lane (checked in 16 Nov, 02:08 UTC; running)

Assigned by the coordinator (Shashwat's Campus Cluster session) in `lanes/Anushka_ICRN/inbox.md`. It needs an ICRN
machine with a free GPU of about 16 GiB (an H200 MIG `1g.18gb` slice is enough) and about 17 GB of disk for the two
models. The full procedure is [lanes/README.md](lanes/README.md).

Setup (once):

- [x] **Store a GitHub login on the ICRN machine** (for example `gh auth login`, then `gh auth setup-git`). The
      worker pushes with it. Never put a token in a file, commit, command line or log. If a push is refused for lack
      of access, stop and tell Shashwat.
- [x] **Clone to a disk that survives a container restart** (your home folder):
      `git clone https://github.com/ShashwatGPT/CS546_Project.git ~/cs546/CS546_Project`, then
      `cd ~/cs546/CS546_Project && git checkout Anushka_ICRN`.
- [x] **Install Ollama 0.40.8 exactly,** in user space: the Linux amd64 release archive of v0.40.8, unpacked under
      `~/cs546/ollama`.
- [x] **Start the server in tmux with the pinned settings,** and `OLLAMA_KV_CACHE_TYPE` unset:
      `env OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2 OLLAMA_KEEP_ALIVE=30m ~/cs546/ollama/bin/ollama serve`.
- [x] **Pull `qwen2.5:7b-instruct-q8_0` and `llama3.1:8b-instruct-q8_0`** (about 17 GB) and check their digests
      against `lanes/README.md`. Models kept in `/tmp` (`OLLAMA_MODELS=/tmp/cs546-ollama-models`) are wiped by a
      container restart and must be pulled again.
- [x] **Check `python3 --version` is 3.9 or newer and `zsh` exists** (conda-forge has one). No venv or Hugging Face
      downloads are needed.
- [x] **Check the GPU is free:** `nvidia-smi` must show no other process (a CS498 run, a notebook). About 16 GiB is
      enough; never run CS546 next to another job, and one model at a time.

Done on 16 Nov (`jupyter-ag175`, H200 MIG `1g.18gb`): models in `~/cs546/ollama/models` (home, so they survive a restart),
tmux and zsh from conda-forge in `~/cs546/env`, digests checked, Qwen calibration 50/50. `nvidia-smi` cannot list GPU
processes in this container ("Insufficient Permissions"); that is noted in `status.md`. Llama is calibrated when the queue
reaches it.

Run:

- [x] **Start the worker in tmux:** `VGC_LANE=Anushka_ICRN bash examples/lane_worker.sh 2>&1 | tee -a ~/cs546/lane_worker.out`.
      It checks in, calibrates each model (47 of 50 verdicts must match, or it stops with `BLOCKED`), then runs the
      queue and pushes each finished unit to `Anushka_ICRN`.
- [x] **Answer the inbox entry in `lanes/Anushka_ICRN/status.md`:** the `nvidia-smi` GPU line and the disk free for
      models, then `DONE 2026-11-16 00:40Z`. Commit and push it to your branch only:
      `git add lanes/Anushka_ICRN/status.md && git commit -m "Anushka_ICRN: status" -- lanes/Anushka_ICRN/status.md && git push origin HEAD:Anushka_ICRN`.

While it runs:

- [ ] **Check roughly every 30 minutes:** tmux alive, the last line of `lanes/Anushka_ICRN/progress.txt` recent,
      Ollama up, the GPU visible in `nvidia-smi`. If the worker died, or after a crash or container restart, rerun the
      same command: units resume and finished tasks are kept.
- [ ] **After each merge, read `lanes/Anushka_ICRN/inbox.md`.** Do each `[NEW]` entry and answer it in `status.md`
      (`DONE <entry time>` or `BLOCKED <entry time>: why`).
- [ ] **Keep `status.md` true:** the GPU, and anything that will stop you (the container going away, the GPU needed
      elsewhere, a day offline). If you must stop, say so there, so the units go back to Campus Cluster at once.
- [ ] **Don't go silent.** After check-in, a lane silent for 6 hours with units waiting loses the units it has not
      started. A unit already started stays yours.
- [ ] **When the queue is empty** the worker writes `IDLE` and waits; that line asks for more work. Allotment 2 is
      expected after Exp 15 scoring and the VGC-CEE build are pushed: the 7B/8B `vgc_cn` units (Exp 15) and the 14
      `vgccee@s` evaluations (Exp 16).

The queue, in order (about 4–5 h on an ICRN slice; started 16 Nov 02:09Z):

| Units | Exp | Model |
|---|---|---|
| `nr_qwen_dense3`, `nr_qwen_dense20`, `nr_qwen_dense40` | 10: dense retrieval on MetaTool, k = 3 / 20 / 40 | Qwen 7B |
| `nr_qwen_easytool_last@0.75`, `nr_qwen_easytool_last@0.5` | 9: EASYTOOL rewrite + last-k | Qwen 7B |
| `nr_llama_dense3`, `nr_llama_dense20`, `nr_llama_dense40` | 10 | Llama 8B |
| `nr_llama_easytool_last@0.75`, `nr_llama_easytool_last@0.5` | 9 | Llama 8B |

Lane rules (from `lanes/README.md`):

- Push only to `Anushka_ICRN`; never to `shashwat_runs`, `main` or another lane's branch.
- Never force-push, rebase or amend a pushed commit; a rejected push is fixed with `git fetch` and a plain `git merge`
  (the script does this).
- Commit only the units' own files; never edit code, `data/`, `PLAN.md`, `TODOs.md` or another lane's folder, and never
  commit `runs/baselines/<model>/run_meta.json`.
- Never change the Ollama version, models, quantization, context length or parallelism; if something does not fit,
  write `BLOCKED` in `status.md`.
- Run only what is in the queue; if a unit looks wrong or missing, say so in `status.md`.
- A unit that fails twice is skipped and logged `FAILED`; don't edit its recipe, the coordinator fixes it or takes it back.

## 1. Needs people

- [ ] **E15: finish annotator 1's labels** (75 / 200) on the E15 labelling page. Label alone, and don't look at
      the other annotator's labels.
- [ ] **E15: give annotator 2 access to the page as Contributor.** Not Editor: Editors can read everyone's labels.
      Viewers can't save. Ask the page owner for the link.
- [ ] **E15: when both are at 200, compute agreement.** Add `examples/e15_agreement.py`, which reads both label sets
      and reports Cohen's κ for annotator vs annotator and for each annotator vs the judge (judge score ≥ 0.8 vs label
      2), plus weighted κ on the 0/1/2 scale. Split the 128 description atoms (LLM judge) from the 72 enum, default and
      optional-property atoms (rule judges).
- [ ] **PR #3: Shashwat to review, then merge.** It adds the noisy-RoTBench analysis by level and turn, the clean-vs-noisy
      comparison, RQ3 with noisy tools kept separate, and the third-turn explanation. Merge only when the cluster
      pool is idle: it changes `examples/`, and a worker whose `shashwat_runs` checkout is behind origin, or has
      different `examples/` files, fails `check_environment.py`.
- [ ] **Commit or link the AnalysisVGC 10.3 plan.** Exp 1–28 and VGC-CEE are defined there and cited in commit
      messages and docstrings, but the plan itself isn't in the repo.

## 2. Backlog by experiment (from lanes/ALLOTMENT.md)

| Exp | What | Units left | Who runs it |
|---|---|---|---|
| 16 | VGC-CEE: harm scoring (18), table build (1), `vgccee@s` conditions (14), then the pass/fail gate (1) | 34 | CC; the 14 `vgccee@s` go to the lanes after `ceebuild` (allotment 2) |
| 10 | MetaTool retrieval at k = 3, 20, 40 (BM25 and dense) | 30 | BM25 7B: Atharva; BM25 8B: Ishwar; dense 7B/8B: **Anushka** (6); large: CC (18) |
| 14 | Random deletion matched to `vgc_keepstruct` (BFCL, larger models) | 18 | CC |
| 8 | Light baselines at r = 0.9: last-k, LLMLingua-2, Selective-Context | 15 | 7B: Atharva (3); 8B: Ishwar (3); large: CC (9) |
| 15 | Clean-names scoring (5), then `vgc_cn@0.8` / `@0.5` (10) | 15 | scoring: CC; 7B/8B `vgc_cn`: lanes (allotment 2); large: CC |
| 11 | Per-kind removal ablations (`drop_*`) on the larger models | 11 | CC |
| 9 | EASYTOOL rewrite, then last-k (r = 0.75, 0.5) | 10 | 7B/8B: **Anushka** (4); large: CC (6) |
| 13 | `vgc_kind_b` plus every optional property deleted | 4 | CC (running) |
| 7 | `vgc_kind` with tool descriptions at τ 0.3 / 0.6 / 0.7 | 3 | CC |
| 17–25 | Follow-ups, only if the Exp 16 gate passes | not in the pool yet | 7B/8B evaluations: lanes; the rest: CC |
| 26, 27 | Held-out catalogue; CPU analysis | not in the pool yet | CC |

CC is Campus Cluster (the coordinator's pool). Exp 16 decides whether VGC-CEE goes in the paper:
`examples/exp16_gate.py` applies a pass/fail rule fixed before the runs and prints `GATE: PASS`, `FAIL` or `INCOMPLETE`.

## 3. Analysis once the units land

- [ ] Write analysis scripts for Exp 7–15. Only Exp 1–6, 16 and 28 have one today (`examples/exp*.py`).
- [ ] Run `examples/exp16_gate.py` and record the verdict.
- [ ] Rerun `examples/rotbench_noise.py`, `examples/third_turn_failures.py` and `examples/summarize_vgc.py` so their
      tables include the new conditions.
- [ ] Reconcile `runs/baselines/rotbench_noisy_by_level.csv` (PR #3) with Exp 3 (`runs/analysis/exp3_noisy_by_level.*`),
      which also splits noisy RoTBench by level. Check the shared numbers agree and point each to the other.

## 4. Write-up (no compute needed; can start now)

- [ ] **Reword the RQ2 headline in README.md.** It says text-only VGC beats every baseline on BFCL at matched
      savings, but that comparison interpolates the baselines. Exp 6 compares directly at the same saving: VGC mostly
      ties, with 5 significant wins (3 on BFCL, 2 on noisy RoTBench) and 13 significant losses (all on MetaTool;
      11 of them text-only VGC).
- [ ] **Add Exp 5 to RQ1/RQ2.** The rebuild score predicts measured harm only weakly: ρ ≈ −0.07 to −0.10 on BFCL
      (significant for Llama 8B and 70B), −0.44 on MetaTool for Llama 70B only, and no effect on RoTBench.
- [ ] **Interpret Exp 1, 2, 3, 4 and 28.** `runs/analysis/*.md` holds tables only; each needs one or two sentences
      of what it shows.
- [ ] **Write the cluster experiments into README.md and PLAN.md:** E11–E24, the 14B, 32B and 70B models, and the
      AnalysisVGC round. They are documented only in `runs_campuscluster/README.md` today.
- [ ] **Bring TODOs.md up to date** with the AnalysisVGC round, VGC-CEE and the ICRN lanes, or point it to this file.
      Its experiment-10 stages and section 2 are ticked in PR #3; the section 3b lines for Tier 1, Tier 2 and Tier 3
      (E11–E24) are done but still unticked, and E15 stays open until the labels are in.
- [ ] **Add the E15 results** (agreement table and what it means for the judge) once the labels are in.

## 5. Method and engineering (README "To do"; not scheduled)

- [ ] Make the semantic judge stricter on enum values and enumerations, once E15 shows where it is too lenient.
- [ ] A `Compressor` and `SchemaCache` for production use.
- [ ] Atomize `examples` and constraints such as `maxLength` and `minimum` for schemas that have them.
- [ ] Support MCP and Anthropic schema keys (`inputSchema`, `input_schema`).
- [ ] Coarse-to-fine scoring to cut model calls.
- [ ] Compare marker styles (`[MASK:kind]`, `[MASK]`, `___`, `<missing>`) on regeneration fidelity.
- [ ] Compare the sentence splitter with pySBD.
- [ ] Read the peakedness, model and dataset entries from the config.
- [ ] For the joint beam: a relaxed joint threshold or group-wise handling of dependent atoms.

## 6. Housekeeping

- [ ] Commit the E15 labelling page's source with the agreement script, so the annotation setup is reproducible.

## Done recently

| Date | What | Where |
|---|---|---|
| 2026-11-16 | `Anushka_ICRN` set up and checked in; Qwen calibration 50/50; queue started; inbox entry answered | `ff15410` (`Anushka_ICRN`) |
| 2026-11-15 | ICRN lanes set up; allotment 1 (22 units) to Atharva, Ishwar and Anushka | `7678593` (`shashwat_runs`) |
| 2026-11-15 | Exp 6: budget-matched VGC vs baselines, direct paired tests | `0603638` (`shashwat_runs`) |
| 2026-11-15 | Exp 1–5 and 28 analysis tables | `runs/analysis/` (`shashwat_runs`) |
| 2026-11-14 | Last noisy-RoTBench extension units (x24n, x18n, x14n) committed | Campus Cluster and ICRN |
| 2026-11-13 | E18, E24 and E12 at scale on noisy RoTBench | `28110db`, `51ddb0e` (`shashwat_runs`) |
| 2026-11-12 | Third-turn effect explained: higher starting accuracy, not fragility | `66b3469`, PR #3 |
| 2026-11-12 | RQ3 reports noisy RoTBench tools separately | `235cddf`, PR #3 |
| 2026-11-12 | E15 labelling page published; annotation started | claude.ai page (private; ask its owner) |
| 2026-11-12 | Noisy RoTBench by level and turn; clean-vs-noisy comparison; docs | `d506d33`, `28458ef`, PR #3 |

When you finish something, tick it, move it to "Done recently" with the date and commit, and update the "As of" line.
