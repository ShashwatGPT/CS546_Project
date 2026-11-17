# Open tasks

As of 17 Nov 2026, 02:40 CST (08:40 UTC). Latest `shashwat_runs` commit checked: `6d2d6af` (Exp 30–32). Campus
Cluster's live pool status is on the cluster (`examples/campuscluster_pool.py status`); the counts below come from
commit messages and `lanes/`, not from the pool itself.

This file lists everything left. [TODOs.md](TODOs.md) keeps the run instructions and the experiment rules, and
[lanes/README.md](lanes/README.md) the lane procedure.

## Status

| Item | State |
|---|---|
| `Anushka_ICRN` lane | 14 units done (allotments 1 and 2), none failed; idle since 16 Nov 21:28Z, waiting for allotment 3. Container restarted 17 Nov 07:52Z; lane brought back at 07:54Z (new MIG slice, same setup) |
| `Atharva_ICRN`, `Ishwar_ICRN` lanes | Never checked in. Their allotment-1 units went back to Campus Cluster after the 16 Nov 18:00Z deadline; the unclaimed 7B/8B ones went to `Anushka_ICRN` as allotment 2. Both queues are empty |
| Experiments complete | Exp 1–6, 8, 9, 10 and 28 (Exp 10 since 16 Nov: all 30 retrieval units) |
| Experiments in progress | Exp 7, 11 (two Llama 70B `drop_optional_property` cells missing), 13, 14, 15, 16, 32 |
| PR #3 (`noisy-by-level` into `shashwat_runs`) | Open, review requested from Shashwat, merges cleanly; merge only when the pool is idle |
| E15 human labels | Annotator 1: 200 / 200 (done 16 Nov 02:12Z; in PR #5, not yet in `shashwat_runs`); annotator 2: not started |

## 0. ICRN lanes

### Anushka_ICRN (running, idle)

Set up on 16 Nov on `jupyter-ag175` (H200 MIG `1g.18gb`): Ollama 0.40.8 and both pinned models in `~/cs546`, tmux and
zsh from conda-forge in `~/cs546/env`. Calibration passed for both models (Qwen 50/50, Llama 50/50).

| Allotment | Units | Result |
|---|---|---|
| 1 (16 Nov 00:40Z) | `nr_{qwen,llama}_dense{3,20,40}`, `nr_{qwen,llama}_easytool_last@{0.75,0.5}` (Exp 9, 10) | 10 / 10 done, all copied into `shashwat_runs` |
| 2 (16 Nov 19:35Z) | `nr_{qwen,llama}_bm25top{20,40}` (Exp 10) | 4 / 4 done |

- [ ] **Keep the lane alive while units can still come.** After an ICRN container restart, run
      `bash ~/cs546/restart.sh` once: it starts the pinned server and the worker in tmux session `cs546`, each in a
      restart loop (the worker stays stopped after a deliberate stop, exit 0 or 1). Restarts are logged in
      `~/cs546/restarts.log`.
- [ ] **Answer each new `[NEW]` inbox entry** in `lanes/Anushka_ICRN/status.md`. All five so far are answered.
- [ ] **Allotment 3, if the coordinator sends one.** Candidates from `lanes/ALLOTMENT.md` and the pool: the 7B/8B
      `vgc_cn@0.8/0.5` evaluations (Exp 15), the 14 `vgccee@s` evaluations (Exp 16), and the `exp32fam_<model>`
      familiarity units (Exp 32). The worker starts queued units by itself.

**Merge bug on NFS homes (fixed).** On ICRN the lane's `git merge origin/shashwat_runs` failed with
`fatal: stash failed`, which stalled the lane for about 10 hours on 16 Nov. Cause: the NFS home reports file owners
as `nobody` (65534) or the real id depending on idmapping, and inode numbers change, so git's default stat check sees
unchanged files as modified, and the `git stash create` inside `git merge` then fails. Fix, now in the worker
(`5c2e7b3` and later): `core.checkStat minimal` in the lane clone, and on a failed merge the worker builds it with
`git merge-tree --write-tree` instead of stashing. Turning off git auto-maintenance and retrying the merge did not fix
it on their own.

Lane rules (from `lanes/README.md`): push only to your own lane branch; never force-push, rebase or amend; commit only
the units' own files; never change the Ollama version, models, quantization, context length or parallelism; run only
what is in the queue.

## 1. Needs people

- [x] **E15: finish annotator 1's labels.** 200 / 200 on the E15 labelling page (last saved 16 Nov 02:12Z):
      114 Faithful (2), 48 Partial (1), 38 Unfaithful (0), no notes.
- [ ] **E15: merge PR #5** (annotator 1's labels into `shashwat_runs`). It changes only `label_annotator_1` in
      `runs/labels/e15_sheet.csv`. The same labels are in `a2097de` on the `Anushka_ICRN` lane branch, committed there
      by mistake; the coordinator copies only unit files from lane branches, so they need the PR.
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
- [ ] **Commit or link the AnalysisVGC 10.3 plan.** Exp 1–32 and VGC-CEE are defined there and cited in commit
      messages and docstrings, but the plan itself isn't in the repo.
- [ ] **Update `lanes/ALLOTMENT.md`** (coordinator). Its log stops at allotment 1 (16 Nov 00:40Z); allotment 2 and
      the two silent lanes are recorded only in commit `19e4583` and `lanes/Anushka_ICRN/inbox.md`.

## 2. Backlog by experiment

| Exp | What | State | Who runs it |
|---|---|---|---|
| 7 | `vgc_kind` with tool descriptions at τ 0.3 / 0.6 / 0.7 | analysis script and tables exist (`exp7_kind_sweep`) | CC |
| 11 | Per-kind removal ablations (`drop_*`) on the larger models | 2 cells missing: Llama 70B `drop_optional_property` on BFCL and noisy RoTBench | CC |
| 13 | `vgc_kind_b` plus every optional property deleted | analysis script and tables exist (`exp13_dropopt_stack`) | CC |
| 14 | Random deletion matched to `vgc_keepstruct` (BFCL, larger models) | analysis script and tables exist (`exp14_random_ns`) | CC |
| 15 | Clean-names scoring, then `vgc_cn@0.8` / `@0.5` | scoring build fixed on 16 Nov (`e3e74e0`); `vgc_cn@0.8` units landing for 32B and 70B | scoring and large: CC; 7B/8B `vgc_cn`: lanes |
| 16 | VGC-CEE: harm scoring, table build, `vgccee@s` conditions, then the pass/fail gate | scoring fixed on 16 Nov (`e3e74e0`); no gate verdict recorded yet | CC; the 14 `vgccee@s` go to the lanes after `ceebuild` |
| 32 | Familiarity scoring: `exp32fam_<model>` (name → description, judged), then `exp32stats` | queued last in the pool (`6d2d6af`) | CC, or lanes |
| 17–25 | Follow-ups, only if the Exp 16 gate passes | not in the pool yet | 7B/8B evaluations: lanes; the rest: CC |
| 26, 27 | Held-out catalogue; CPU analysis | not in the pool yet | CC |

CC is Campus Cluster (the coordinator's pool). Exp 16 decides whether VGC-CEE goes in the paper:
`examples/exp16_gate.py` applies a pass/fail rule fixed before the runs and prints `GATE: PASS`, `FAIL` or `INCOMPLETE`.

## 3. Analysis once the units land

- [ ] Write an analysis script for Exp 15 (clean names). Every other experiment now has one
      (`examples/exp*.py`; Exp 8–11 share `exp8_11_points.py`).
- [ ] Rerun `exp8_11_points.py` when the two Exp 11 cells land, so its tables are complete.
- [ ] Run `examples/exp16_gate.py` and record the verdict.
- [ ] Run `examples/exp32_familiarity.py` once the `exp32fam_*` units and `exp32stats` are done.
- [ ] Rerun `examples/rotbench_noise.py`, `examples/third_turn_failures.py` and `examples/summarize_vgc.py` so their
      tables include the new conditions.
- [ ] Reconcile `runs/baselines/rotbench_noisy_by_level.csv` (PR #3) with Exp 3 (`runs/analysis/exp3_noisy_by_level.*`),
      which also splits noisy RoTBench by level. Check the shared numbers agree and point each to the other.

## 4. Write-up (no compute needed)

- [ ] **Reword the RQ2 headline in README.md.** It says text-only VGC beats every baseline on BFCL at matched
      savings, but that comparison interpolates the baselines. Exp 6 compares directly at the same saving: VGC mostly
      ties, with 5 significant wins (3 on BFCL, 2 on noisy RoTBench) and 13 significant losses (all on MetaTool;
      11 of them text-only VGC).
- [ ] **Add Exp 5 to RQ1/RQ2.** The rebuild score predicts measured harm only weakly: ρ ≈ −0.07 to −0.10 on BFCL
      (significant for Llama 8B and 70B), −0.44 on MetaTool for Llama 70B only, and no effect on RoTBench.
- [ ] **Interpret the analysis tables.** `runs/analysis/*.md` holds tables only; each needs one or two sentences of
      what it shows. Now Exp 1–4, 7–11, 13, 14, 28, 30 and 31.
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
| 2026-11-16 | E15: annotator 1's 200 labels committed (114 / 48 / 38 for 2 / 1 / 0) | `a2097de` (`Anushka_ICRN`) |
| 2026-11-17 | ICRN container restart; `Anushka_ICRN` brought back with `~/cs546/restart.sh` (new MIG slice, same setup) | `lanes/Anushka_ICRN/status.md` |
| 2026-11-17 | Exp 30–32 added: kind-by-τ and schema-size analyses (no model calls), familiarity scoring units queued | `6d2d6af` (`shashwat_runs`) |
| 2026-11-16 | Exp 10 complete: retrieval curve over all 30 units | `0c6cb2f` (`shashwat_runs`) |
| 2026-11-16 | Exp 8–11 analysis script; Exp 8 and Exp 9 complete | `13bf63d` (`shashwat_runs`) |
| 2026-11-16 | `Anushka_ICRN` allotment 2 (4 BM25 units) done | `Anushka_ICRN` |
| 2026-11-16 | `Anushka_ICRN` allotment 1 (10 units) done; all copied into `shashwat_runs` | `Anushka_ICRN` |
| 2026-11-16 | Exp 15 and 16 scoring failures fixed (clean-name collisions, token-repeat aborts) | `e3e74e0` (`shashwat_runs`) |
| 2026-11-16 | Lane worker: NFS merge bug fixed (`core.checkStat minimal`, merge via `git merge-tree`) | `5c2e7b3` and earlier (`shashwat_runs`) |
| 2026-11-16 | Exp 7, 13, 14 analyses | `bff18bd` (`shashwat_runs`) |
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
