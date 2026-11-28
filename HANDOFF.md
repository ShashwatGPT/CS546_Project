# HANDOFF: the single source of information for CS546 VGC

**As of 28 Nov 2026.** Latest `shashwat_runs` commit seen: `bd2b725` (27 Nov). Sections 2.2, 2.3, 3, 5, 6, 9 and 10
were rechecked against it; sections 4, 7 and 8 are as of 17 Nov (`909685f`).
Last updated by: Anushka's Claude Code session (task list from the coordinator's 27 Nov handoff).

This file is the one place a person or an AI agent reads first to pick up this project: what it is, where everything
lives, what is running, what is left, and what has gone wrong before. It links out for detail instead of copying it.
If something here disagrees with the repo, the repo wins: fix this file.

## 0. Rules for whoever works on this repo (people and agents)

1. **Read this file first.** Then the file it points to for your task.
2. **Update this file in the same commit as every change** to code, data, results, experiments, branches, PRs, lanes
   or plans: the "As of" line, the sections your change touches (status, tasks, experiments, gotchas), and one row at
   the top of the change log (section 10). A change that isn't reflected here isn't finished.
3. **Facts only.** Write what you checked, with the commit or file it came from. Something you could not check is
   written as an open question, never as a fact. Live Campus Cluster pool counts are not in the repo; don't invent them.
4. **Keep it a hub.** Link to `PLAN.md`, `TODOs.md`, `METRICS.md`, `CODE_OVERVIEW.md`, `lanes/README.md` and the
   READMEs for detail; don't paste them here.
5. **Never put secrets here** (tokens, API keys, passwords, email addresses).
6. The **lane rules** in section 4.3 apply on top of these when you work on a lane branch.

## 1. The project in one paragraph

Agents resend every tool's JSON schema with every request, and the schemas take a large share of the prompt.
**Verifier-gated compression (VGC)** deletes a piece of a schema (an *atom*) only if the model can put it back: each
atom is hidden, the target model regenerates it closed-book from the rest of the schema, a judge scores the
reconstruction from 0 to 1, and every atom scoring at least the threshold τ is deleted (lower τ deletes more). Scores
are computed once per model, so a τ sweep costs no extra model calls. Details: [README.md](README.md),
[PLAN.md](PLAN.md) §1–4, [CODE_OVERVIEW.md](CODE_OVERVIEW.md).

| RQ | Question |
|---|---|
| RQ1 | Which schema components can be removed with accuracy unchanged? |
| RQ2 | How does accuracy change as compression gets more aggressive, against the baselines? |
| RQ3 | At a fixed accuracy, are a tool's savings related to how familiar its name is (peakedness)? |

| Setup | Value |
|---|---|
| Target models | Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct (Q8_0, Ollama 0.40.8); larger: Qwen2.5-14B/32B, Llama-3.3-70B (Campus Cluster) |
| Judge | `qwen3.5:4b`, thinking off; E15b re-judges with Llama-3.3-70B |
| Benchmarks | MetaTool (1,000 queries, 199 tools), BFCL v3 (600 items), RoTBench clean (175), RoTBench noisy (1,225) |
| Decoding | temperature 0, seed 0, context 8,192, 4 concurrent requests |
| Out of scope (decided) | GPT-4.1-mini (closed weights). A gpt-4o-mini plan exists on branch `other_runs`, nothing run |

**Headline results** (from [PLAN.md](PLAN.md) §7, with the correction from Exp 6):

- **RQ1:** on BFCL, tool descriptions are redundant (removing all saves 11% of schema tokens, accuracy unchanged);
  parameter descriptions, optional-property content and enums are not (−0.03 to −0.17).
- **RQ2:** the README says text-only VGC beats every baseline on BFCL at matched savings, but that interpolates the
  baselines. **Exp 6 compares directly at the same saving: VGC mostly ties, with 5 significant wins and 13 significant
  losses (all on MetaTool).** The README headline still needs rewording (task in section 6.4).
- **RQ3:** name peakedness predicts savings only weakly on MetaTool (ρ ≈ 0.15–0.18) and not on BFCL.

## 2. Where everything is

### 2.1 People and roles

| Who | GitHub | Role |
|---|---|---|
| Shashwat | `ShashwatGPT` (repo owner) | Coordinator: Campus Cluster pool, `shashwat_runs`, queues and inbox entries for the lanes, all large-model runs and analyses |
| Anushka | `anushkacodez` | `Anushka_ICRN` lane; E15 annotator 1; PRs #4 and #5 |
| Atharva | | `Atharva_ICRN` lane (never checked in) |
| Ishwar | | E15 annotator 2 (done, branch `e15-annotator2-labels`); `Ishwar_ICRN` lane (never checked in) |

### 2.2 Repo and branches

Repo: https://github.com/ShashwatGPT/CS546_Project. **`shashwat_runs` is the working trunk**; `main` is stale (last
merge: PR #2).

| Branch | What it is |
|---|---|
| `shashwat_runs` | Trunk: all code, data, results, analyses, lane queues and inboxes. Since `bd2b725` (27 Nov) it also has its own `HANDOFF.md`, the coordinator's handoff of the ToolQA full run (see section 6.1) |
| `main` | Stale: atomizer and local MetaTool runner only (PRs #1, #2) |
| `Anushka_ICRN`, `Atharva_ICRN`, `Ishwar_ICRN` | Lane branches: unit results, `progress.txt`, `status.md` only (section 4) |
| `open-tasks` | PR #4: this file, `CLAUDE.md`, `AGENTS.md` |
| `e15-annotator1-labels` | PR #5: annotator 1's E15 labels |
| `e15-annotator2-labels` | PR #6: annotator 2's E15 labels and the agreement script, built on `e15-annotator1-labels` |
| `noisy-by-level` | PR #3: noisy-RoTBench analysis |
| `shashwat_baselines` | E22: retrieval alone and with VGC on MetaTool |
| `other_runs` | Plan for every VGC experiment with gpt-4o-mini; nothing run |
| `atomizer-masking`, `reconstruction-and-judging` | Merged (PRs #1, #2); leftovers |

### 2.3 Pull requests

| PR | Branch → base | State | What |
|---|---|---|---|
| [#6](https://github.com/ShashwatGPT/CS546_Project/pull/6) | `e15-annotator2-labels` → `shashwat_runs` | Open (since 21 Nov) | Annotator 2's 200 E15 labels (changes only `label_annotator_2`) and `examples/e15_agreement.py` with its results. Built on PR #5, so merge #5 first; adds a file to `examples/`, so merge when the pool is idle |
| [#5](https://github.com/ShashwatGPT/CS546_Project/pull/5) | `e15-annotator1-labels` → `shashwat_runs` | Open | Annotator 1's 200 E15 labels; changes only `label_annotator_1` in `runs/labels/e15_sheet.csv` |
| [#4](https://github.com/ShashwatGPT/CS546_Project/pull/4) | `open-tasks` → `shashwat_runs` | Open | This handoff file (was `OPEN_TASKS.md`), `CLAUDE.md`, `AGENTS.md`; docs only |
| [#3](https://github.com/ShashwatGPT/CS546_Project/pull/3) | `noisy-by-level` → `shashwat_runs` | Open, review requested from Shashwat | Noisy RoTBench by level and turn, clean-vs-noisy robustness, RQ3 with noisy tools separate, third-turn explanation. Merge only when the pool is idle (it changes `examples/`) |
| #2, #1 | → `main` | Merged | Local reconstruction and judging; atomizer, masking, selection rule, statistics |

### 2.4 Documents in the repo (on `shashwat_runs`)

| File | Read it for |
|---|---|
| [README.md](README.md) | Results, atomization, prompt, statistics, the independent selection rule |
| [PLAN.md](PLAN.md) | What has been run and how: setup, conditions, implementation, headline results |
| [TODOs.md](TODOs.md) | Run instructions, the one-setting rule, pinned environment; §3b the paper's experiment plan (E11–E24) |
| [METRICS.md](METRICS.md) | Every metric and how it answers the RQs |
| [CODE_OVERVIEW.md](CODE_OVERVIEW.md) | Code layout, the two flows, conditions, how to rerun |
| [runs/README.md](runs/README.md) | What was run and where each result file is |
| [runs_campuscluster/README.md](runs_campuscluster/README.md) | Campus Cluster runs: experiment 10, E11–E24 at scale |
| [lanes/README.md](lanes/README.md) | ICRN lane procedure (the lane agent's job description) |
| `lanes/ALLOTMENT.md` | Who has which units (log stops at allotment 1; see section 4) |
| `lanes/<Lane>/queue.txt`, `inbox.md`, `status.md`, `progress.txt` | Per-lane queue, coordinator instructions, lane answers, machine log |
| `runs/analysis/exp*.md` | Analysis tables per experiment (tables only, not yet interpreted) |

### 2.5 Artifact and document links (private unless shared)

| Link | What | Owner, access |
|---|---|---|
| [E15 Atom Labels](https://claude.ai/artifact/MKgwqBrNaLxZqQYpcitoh4) | Blind labelling page for the 200 E15 atoms (0/1/2 scale, per-annotator saved sets) | Anushka. Annotator 2 did not use it (see the next row) |
| [E15 Annotator 2](https://claude.ai/artifact/TrequGDJGykfWuwTVNHckh) | Ishwar's own blind labelling page: same 200 atoms, shuffled (seed 546), no judge fields; its 0/1/2 definitions were written from the semantic judge's prompt, not copied from the E15 Atom Labels page | Ishwar; private |
| [ToolQA Experiment Plan](https://claude.ai/artifact/1miUDoEgxuTy2KhvJU29xY) | Proposal to run ToolQA end to end with VGC-compressed schemas (8 conditions, 2 models, pilot gate); repo copy in `docs/toolqa_plan.md` | Ishwar; anyone with the link can view |
| [CS546 VGC To-Do](https://claude.ai/artifact/3VDFcqfX51i9CdFHykJjxt) | Claude Docs to-do list, snapshot of 15 Nov | Anushka; **superseded by this file**, kept for history |
| Coordinator's Claude session | `https://claude.ai/code/session_012xkKjhayFgwrW5DJeu9tF2` (named in the coordinator's commit messages) | Shashwat; private |
| AnalysisVGC 10.3 plan | Defines Exp 1–32 and VGC-CEE | **Not in the repo and no link known** (open task, section 6.1) |

## 3. Current state

| Item | State |
|---|---|
| Campus Cluster pool | **Stopped.** Every `vgc-pool` job was cancelled 27 Nov 17:56 CST and no new runs start there. 990 of 1,014 units done; the 24 left are the ToolQA full run (`bd2b725`) |
| `Anushka_ICRN` lane | 14 units done (allotments 1 and 2), none failed. Allotment 3 (four Exp 16 evaluations) was sent 19 Nov (`72167fd`) and taken back the same day to run on Campus Cluster (`8f02cf3`). Last lane commit 17 Nov (`81cd2ea`) |
| `Atharva_ICRN`, `Ishwar_ICRN` | Never checked in. Units went back to Campus Cluster after the 16 Nov 18:00Z deadline; the unclaimed 7B/8B ones became `Anushka_ICRN` allotment 2. Queues empty |
| Experiments complete | Exp 1–15, 18, 19, 22, 26, 28, 30–36, and the ToolQA pilot (coordinator: "finished and analysed", `bd2b725`) |
| Experiments in progress | ToolQA full run: 8 of 32 conditions done; the other 24 queued on Campus Cluster by Anushka (28 Nov, section 6.1) |
| Stopped or waiting for a decision | Exp 16 (gate `INCOMPLETE`, `903b097`); Exp 17, 20, 21, 23–25, 27 not run |
| E15 human labels | Annotator 1: 200 / 200 (114 Faithful, 48 Partial, 38 Unfaithful), in PR #5, not yet in `shashwat_runs`; annotator 2: 200 / 200 (106 Faithful, 48 Partial, 46 Unfaithful), on branch `e15-annotator2-labels` (`c1b426f`), not yet in `shashwat_runs`. The two annotators labelled on different pages with separately written rubrics |
| PRs #3, #4, #5, #6 | All open (checked on GitHub 28 Nov) |

## 4. Infrastructure and how to run things

### 4.1 Campus Cluster (coordinator)

Owns the pool of units (`examples/campuscluster_pool.py`; live status only on the cluster), all large-model runs,
H100 scoring, table builds and analyses. Writes the lane queues and inboxes on `shashwat_runs` and copies finished lane
units in (`<Lane> units: …` commits). Detail: [runs_campuscluster/README.md](runs_campuscluster/README.md).

### 4.2 ICRN lanes: how they work

Each lane is an ICRN JupyterHub container with an H200 MIG `1g.18gb` slice (about 16 GiB, enough for one 7B/8B model).
`examples/lane_worker.sh` merges `origin/shashwat_runs` before every unit (that is how queues, instructions and code
arrive), runs the next unit from `lanes/<Lane>/queue.txt`, commits the unit's files and pushes to the lane branch. An
empty queue writes `IDLE` (a request for more work) and rechecks every 10 minutes. A lane silent for 6 hours with units
waiting loses the units it hasn't started. Full procedure: [lanes/README.md](lanes/README.md).

### 4.3 Lane rules (from `lanes/README.md`)

- Push only to your own lane branch; never `shashwat_runs`, `main` or another lane's branch.
- Never force-push, rebase or amend a pushed commit; fix a rejected push with `git fetch` and a plain `git merge`.
- Commit only your units' files (the worker names them). **Anything else (labels, docs, code) goes through a PR into
  `shashwat_runs`, not the lane branch**: the coordinator copies only unit files from lane branches.
- Never change the Ollama version (0.40.8), models, quantization, context length or parallelism.
- Run only what is in your queue; answer each `[NEW]` inbox entry in `status.md` (`DONE <time>` or `BLOCKED <time>: why`).
- Keep `status.md` true: GPU, and anything that will stop you.

### 4.4 `Anushka_ICRN` runbook (ICRN container `jupyter-ag175`)

| What | Where |
|---|---|
| Lane clone | `~/cs546/CS546_Project` on branch `Anushka_ICRN` |
| Ollama 0.40.8 | `~/cs546/ollama/bin/ollama`; models in `~/cs546/ollama/models` (`qwen2.5:7b-instruct-q8_0`, `llama3.1:8b-instruct-q8_0`, digests checked) |
| tmux, zsh | `~/cs546/env/bin` (conda-forge; the host has neither) |
| Start everything | `bash ~/cs546/restart.sh`: tmux session `cs546`, window `ollama` (pinned server) and window `worker`, each in a restart loop; the worker stays stopped after a deliberate stop (exit 0 or 1) |
| Watch | `~/cs546/env/bin/tmux attach -t cs546` (Ctrl-b w to switch windows, Ctrl-b d to detach) |
| Logs | `~/cs546/lane_worker.out`, `~/cs546/ollama/serve.log`, `~/cs546/restarts.log`, `lanes/Anushka_ICRN/progress.txt` |
| After a container restart | Run `bash ~/cs546/restart.sh` once (only `$HOME` survives; `/tmp`, where tmux keeps its socket, is wiped) |
| GitHub | `gh` at `~/bin/gh` (not on PATH), logged in as `anushkacodez`; git uses it as credential helper |
| Second checkout | `~/546/CS546_Project` for PR branches (keeps the lane clone untouched) |

Health check (every 30 minutes while units run): tmux windows alive, last line of `progress.txt` recent,
`ollama --version` answers 0.40.8, `nvidia-smi -L` shows the MIG slice, `inbox.md` has no unanswered `[NEW]` entry.

## 5. Experiments

Exp numbers are the AnalysisVGC 10.3 round; E-numbers are the paper plan in [TODOs.md](TODOs.md) §3b. Analysis
scripts are `examples/exp*.py`, outputs `runs/analysis/exp*.{csv,md}`.

| Exp | What | State | Analysis |
|---|---|---|---|
| 1 | Overfill | done | `exp1_overfill` |
| 2 | Last-k keeps | done | `exp2_lastk_keeps` |
| 3 | Noisy RoTBench by level | done | `exp3_noisy_by_level` (reconcile with PR #3) |
| 4 | MetaTool scores | done | `exp4_metatool_scores` |
| 5 | Atom harm: does the rebuild score predict harm? (weakly: ρ ≈ −0.07 to −0.10 on BFCL) | done | `exp5_atom_harm` |
| 6 | Budget-matched VGC vs baselines, direct paired tests | done | `exp6_budget_matched` |
| 7 | `vgc_kind` with tool descriptions at τ 0.3 / 0.6 / 0.7 | done | `exp7_kind_sweep` |
| 8 | Light baselines at r = 0.9: last-k, LLMLingua-2, Selective-Context | done | `exp8_11_points` |
| 9 | EASYTOOL rewrite + last-k (r = 0.75, 0.5) | done | `exp8_11_points` |
| 10 | Retrieval k = 3/20/40 (BM25, dense) on MetaTool | done (all 30 units) | `exp8_11_points` |
| 11 | Per-kind removal `drop_*` on larger models | done (Llama 70B `drop_optional_property` landed 17 Nov, `88c766e`) | `exp8_11_points` |
| 13 | `vgc_kind_b` + every optional property deleted | done; tables include Llama 70B since `a4bc03f` | `exp13_dropopt_stack` |
| 14 | Random deletion matched to `vgc_keepstruct` (BFCL) | done | `exp14_random_ns` |
| 15 | Clean-name rebuild: scoring, then `vgc_cn@0.8/0.5` | all 10 `vgc_cn` units done on CC, all five models (`b8c8ae4` … `5f30dd2`) | `exp15_clean_names` (clean-name vs noisy-name VGC scores) |
| 16 | VGC-CEE pilot: harm scoring, build, `vgccee@s`, then a pass/fail gate | stopped at the gate: `GATE: INCOMPLETE` (`903b097`, 19 Nov): 38 of 40 pairs, 0 significantly worse, no cell beats both arms; missing Qwen 7B noisy RoTBench at 0.33. Whether to finish it is an open decision (section 6.1) | `exp16_gate.{csv,txt}` |
| 18, 19 | VGC-CEE rule-only conditions vs kind-aware VGC, 5 models | done (`43c6719`) | `exp18_19_rule_only` |
| 22 | Retrieval front-end + kind-aware VGC on MetaTool | done (`d5fdd03`) | `exp22_kindaware` |
| 17, 20, 21, 23–25 | Follow-ups | not run, waiting for a decision (`bd2b725`) | |
| 26 | Held-out catalogue (BFCL v3 live, 600 tasks, 775 tools), Qwen 7B and Llama 8B | done (`b96743e`) | `exp26_heldout`, `exp26_adapt.csv` |
| 27 | CPU analysis | not run, waiting for a decision | |
| 28 | Bandit replay | done | `exp28_bandit_replay` |
| 30 | What VGC deletes by kind, 4 datasets × 5 models × 5 τ (no model calls) | done | `exp30_kind_by_tau` |
| 31 | Tokens per prompt and per tool, tools that grow (no model calls) | done | `exp31_sizes` |
| 32 | Familiarity (RQ3): each model writes a tool's description from its name, judged against the real one; Spearman ρ against compressibility | done 17 Nov on CC (5 models + `exp32stats`, `909685f`) | `exp32_familiarity` (+ per-tool `exp32_familiarity_tools.csv`) |
| 33 | Iterative greedy deletion with re-scoring (Dilek's comment 4), BFCL, 7B/8B | done; does not help (`69b35d7`) | `exp33_greedy` |
| 34 | Verifier-guided compression: VGC's check picks each description's LLMLingua-2 rate | done (`ce867c9`) | `exp34_compress` |
| 35 | VGC-Adapt replay | done (`dd7bd4a`) | `exp35_adaptive` |
| 36 | VGC-Adapt with a label-free probe, mechanism table, Pareto frontiers | done (`ad73156`) | `exp36_*` (`exp36_pareto.csv` is the frontier) |
| ToolQA | End to end, few-shot ReAct agent, 800 easy questions, 8 conditions × 2 models × 2 catalogues | pilot done, gate passes (`61ff7b1`); full run 8 of 32 conditions (section 6.1) | `exp_toolqa_react` (pilot; the full run replaces it) |

Exp 12 and 29 don't appear in the repo; ask the coordinator if they exist. Paper-plan experiments still referenced:
E18 random control, E20 cross-model transfer, E12 kind-aware VGC, E15/E15b judge validation, E21 larger models, E24
EASYTOOL/Selective-Context, E22 retrieval (see [TODOs.md](TODOs.md) §3b for status and rationale).

## 6. Open tasks

### 6.1 Needs people

- [ ] **ToolQA full run: 24 of 32 conditions left. Owner: Anushka** (taken over from Shashwat on 28 Nov, at his
      request; his Campus Cluster pool stopped on 27 Nov). Queued 28 Nov on Campus Cluster under `ag175-ic`, partition
      `secondary`: a one-time prep job (tables and embeddings, checked against the committed `prep.json`), then one
      job per condition that starts only if prep passes. It is a separate setup from Shashwat's pool: Anushka's own
      scratch copies of Ollama 0.40.8 (checksum and both model digests checked against
      `environment.lock.campuscluster.json`), the ToolQA corpus and the venv (Python 3.12.15). Nothing has run yet;
      results will be committed to `shashwat_runs` as conditions finish. About 13,000 episodes, roughly 50–60
      condition-hours. Do not restart the `vgc-pool` `tqf_*` units meanwhile (two runners on one condition file).
      Setup, run, commit and analysis steps are in `HANDOFF.md` §2 on `shashwat_runs` (`bd2b725`). Keep to them:
      - Ollama 0.40.8 with the pinned model digests; record the GPU in the commit message.
      - Conditions in priority order: `vgc_kind_b`, `vgc@0.5`, `no_desc`, `random@s` (these four answer the main
        question), then `vgc_text@0.8`, `last@s`.
      - Runs resume from the committed `.rows.tmp` files. Never run two processes on one condition file, and do not
        analyse partial files (they cover only the first domains).
      - If Campus Cluster is used again, clear the stale `tqf_*` claims first (`bd2b725` §4).

      | model | cat | none | vgc@0.8 | vgc_kind_b | vgc@0.5 | no_desc | random@s | vgc_text@0.8 | last@s |
      |---|---|---|---|---|---|---|---|---|---|
      | qwen2.5:7b | A | done | done | 629 | 392 | 334 | 58 | pilot | pilot |
      | qwen2.5:7b | B | done | done | 499 | 308 | 39 | 381 | pilot | pilot |
      | llama3.1:8b | A | done | done | 526 | 480 | 11 | 316 | pilot | pilot |
      | llama3.1:8b | B | done | done | 506 | 396 | 79 | 367 | pilot | pilot |

      (Numbers are rows in `.rows.tmp` out of 800; "pilot" is the 80 pilot rows only.)
- [x] **Decide on the ToolQA downstream experiment**: run (plan `docs/toolqa_plan.md`). Pilot done, gate passes for
      both models on both catalogues (`61ff7b1`); full run started on Campus Cluster and stopped at 8 of 32 (`bd2b725`).
- [ ] **Coordinator's open decisions** (Shashwat, `bd2b725` §3):
      - Exp 16 (the contrastive check, stopped at its gate): run it or not, and with which gate option. It is the
        remaining attempt on MetaTool, where VGC is not on the accuracy-against-savings frontier.
      - Exp 17, 20, 21, 23–25 and 27; a second held-out catalogue; which VGC-Adapt variant is the default.
- [ ] **Reconcile the two `HANDOFF.md` files.** PR #4 adds this one; `shashwat_runs` added its own in `bd2b725`, so
      merging PR #4 will conflict. Keep one file (for example, fold the ToolQA handoff in here as a section).
- [ ] **E15: merge PR #5** (annotator 1's labels into `shashwat_runs`).
- [x] **E15: annotator 2 labels all 200 alone** (Ishwar, on a separate page, 21 Nov; `c1b426f`).
- [ ] **E15: merge [PR #6](https://github.com/ShashwatGPT/CS546_Project/pull/6) after PR #5** (opened 21 Nov).
- [ ] **E15: compare the two labelling pages' 0/1/2 definitions** before reading κ (they were written separately).
- [x] **E15: compute agreement**: `examples/e15_agreement.py` → `runs/analysis/e15_agreement.{csv,md}` (`78af9c1`,
      on `e15-annotator2-labels`). All 200: annotator κ 0.51 [0.41, 0.60], weighted 0.60; each annotator vs the judge
      (label 2 vs score ≥ 0.8) κ 0.50 and 0.56. Text atoms (LLM judge): annotator κ 0.35, vs judge 0.44 and 0.50.
      Value atoms (rule judges): annotator κ 0.78, vs judge 0.62 and 0.67.
- [ ] **PR #3: Shashwat to review, then merge.** The "pool idle" condition now holds (Campus Cluster stopped 27 Nov).
      PR #3 is 347 commits behind `shashwat_runs`; reconcile with Exp 3 when merging (section 6.3).
- [ ] **PR #4: review and merge** this file (after the reconciling above).
- [ ] **Commit or link the AnalysisVGC 10.3 plan.** Exp 1–32 and VGC-CEE are defined there; it isn't in the repo.
- [ ] **Update `lanes/ALLOTMENT.md`** (coordinator): its log still stops at allotment 1 (last change `7678593`).

### 6.2 Lanes

- [x] ~~Allotment 3~~: sent 19 Nov (`72167fd`), taken back the same day to run on Campus Cluster (`8f02cf3`). No lane
      units are queued, and the remaining work (ToolQA) needs more GPU memory than the ICRN slice has.
- [ ] **Decide whether to retire the ICRN lanes** (all three). Atharva's and Ishwar's never checked in.

### 6.3 Analysis

- [x] Write an analysis script for Exp 15: `examples/exp15_clean_names.py` (`a4bc03f`).
- [x] Rerun the Exp 11 analysis with the last Llama 70B cells (`a4bc03f`: "Missing: none").
- [x] Run `exp16_gate.py` and record the verdict: `GATE: INCOMPLETE` (`903b097`; see section 5).
- [x] Run the Exp 32 analysis: `runs/analysis/exp32_familiarity.*` (`909685f`).
- [ ] **ToolQA, once all 32 files have 800 rows:** `python3 examples/exp_toolqa.py react`, commit
      `runs/analysis/exp_toolqa_react.{md,csv}`. Report against `none` and against `random@s` and `last@s` at the
      matched saving, labelled "matched by construction" (`examples/build_toolqa.py`), not interpolated.
- [ ] **Confidence intervals on the frontier table** (`exp36_pareto.csv`), so "on the frontier" claims carry
      uncertainty (no GPU).
- [ ] **RoTBench: check the "None" answers for a scoring artefact** (no GPU).
- [ ] **Ablation: the rule-only selector against the verifier** (no GPU).
- [ ] Rerun `rotbench_noise.py`, `third_turn_failures.py` and `summarize_vgc.py` so their tables include new conditions.
- [ ] Reconcile `runs/baselines/rotbench_noisy_by_level.csv` (PR #3) with Exp 3 (`runs/analysis/exp3_noisy_by_level.*`).

### 6.4 Write-up (no compute needed)

- [ ] **Dilek's comments on the proposal** (`bd2b725` §3): 1, 2, 3 and 5 are writing changes still to be made in the
      report. Comment 4 is Exp 33 (done; it does not help), comment 6 is covered by the controls and Exp 26, comment 7
      is ToolQA (the full run above).
- [ ] **State where VGC is on the accuracy-against-savings frontier**: on it for BFCL, RoTBench and noisy RoTBench, not
      on MetaTool (`exp36_pareto.csv`).
- [ ] **ToolQA caveat:** in the pilot even `no_desc` did not lose detectably (the 7 worked examples show how each tool
      is called). The full `no_desc` and `random@s` results decide whether ToolQA shows anything specific to VGC.
- [ ] **Reword the RQ2 headline in README.md** to match Exp 6 (mostly ties; 5 significant wins, 3 on BFCL and 2 on
      noisy RoTBench; 13 significant losses, all on MetaTool, 11 of them text-only VGC).
- [ ] **Add Exp 5 to RQ1/RQ2:** ρ ≈ −0.07 to −0.10 on BFCL (significant for Llama 8B and 70B), −0.44 on MetaTool for
      Llama 70B only, no effect on RoTBench.
- [ ] **Interpret the analysis tables** (one or two sentences each): Exp 1–4, 7–11, 13–16, 18, 19, 22, 26, 28, 30–36,
      and ToolQA.
- [ ] **Write the cluster experiments into README.md and PLAN.md** (E11–E24, the 14B/32B/70B models, the AnalysisVGC
      round, Exp 33–36, ToolQA).
- [ ] **Bring TODOs.md up to date** with the AnalysisVGC round, VGC-CEE and the lanes, or point it here. (TODOs.md
      still says "no fourth benchmark"; ToolQA reverses that.)
- [ ] **Add the E15 results** (agreement computed, `78af9c1`) once PRs #5 and #6 are merged.

### 6.5 Method and engineering (README "To do"; not scheduled)

- [ ] Make the semantic judge stricter on enum values, once E15 shows where it is too lenient.
- [ ] A `Compressor` and `SchemaCache` for production use.
- [ ] Atomize `examples` and constraints such as `maxLength` and `minimum`.
- [ ] Support MCP and Anthropic schema keys (`inputSchema`, `input_schema`).
- [ ] Coarse-to-fine scoring to cut model calls.
- [ ] Compare marker styles (`[MASK:kind]`, `[MASK]`, `___`, `<missing>`).
- [ ] Compare the sentence splitter with pySBD.
- [ ] Read the peakedness, model and dataset entries from the config.
- [ ] Joint beam: a relaxed joint threshold or group-wise handling of dependent atoms.

### 6.6 Housekeeping

- [ ] Commit the E15 labelling page's source with the agreement script, so the annotation setup is reproducible.
- [ ] Optional: delete `~/ollama` on the `Anushka_ICRN` container (12 GB, an unused Ollama 0.40.16 from first setup).
- [ ] Leave `runs/vgc/judge_agreement.json` alone on Campus Cluster: it has an uncommitted change not from the
      coordinator's session (`bd2b725` §4).

## 7. Known issues and gotchas

| Symptom | Cause | Fix |
|---|---|---|
| Lane merge fails with `fatal: stash failed` | NFS home on ICRN: file owners flip between `nobody` (65534) and the real id, and inode numbers change, so git sees unchanged files as modified; `git stash create` inside `git merge` then exits 1 | Fixed in the worker (`5c2e7b3`+): `core.checkStat minimal`, and a failed merge is built with `git merge-tree --write-tree`. By hand: `git update-index -q --refresh` then merge. Retries and `maintenance.auto false` alone did not fix it |
| `fatal: detected dubious ownership` | Same NFS ownership | `git config --global --add safe.directory <repo path>` |
| The old worker never picked up the fix | A running bash script keeps the old file open (NFS leaves a `.nfs…` file); the first worker had no self-restart | Current worker restarts itself when its script changes; otherwise stop and restart it |
| Ctrl-C in tmux doesn't stop the worker while it sleeps | bash waits out `sleep` | Kill the `bash examples/lane_worker.sh` process (SIGTERM) |
| Lane down after a container restart | ICRN restarted the container; only `$HOME` survives | `bash ~/cs546/restart.sh` |
| `nvidia-smi` shows "Insufficient Permissions" for processes and memory | ICRN container limits | Use `nvidia-smi -L` and Ollama's `inference compute` log line |
| A result row has `HTTP 500 … token repeat limit reached` | The model looped; Ollama aborted | Kept on purpose by the worker as the model's real behaviour; not a failure |
| `ollama ps` shows "Stopping…" mid-unit | Keep-alive countdown display | Harmless; check that rows are still being written |
| An agent can't start tmux or `nohup` | Claude Code's auto-mode classifier blocks detached processes | Allow `Bash(tmux:*)` in `.claude/settings.local.json` |
| Labels committed to a lane branch never reach `shashwat_runs` | Coordinator copies only unit files from lanes | Open a PR into `shashwat_runs` (as PR #5 did) |

## 8. Decisions (and why)

| Decision | Why | Where |
|---|---|---|
| Independent selection rule is the default; joint beam off | No plateau in the compression curve; the accuracy sweep reveals unsafe deletions | README "Why the independent rule is the default" |
| One experimental setting, pinned (Ollama 0.40.8, model digests, context 8,192, parallel 4) | Results comparable across Mac, Campus Cluster and ICRN; lanes calibrate 47/50 against committed rows | `TODOs.md`, `lanes/README.md` |
| GPT-4.1-mini out of scope | Closed weights | `PLAN.md` §2 |
| 7B/8B on ICRN lanes, large models and scoring on Campus Cluster | ICRN slice is about 16 GiB | `lanes/ALLOTMENT.md` |
| Exp 16 gate rule fixed before the runs | Decides whether VGC-CEE goes in the paper without hindsight | `examples/exp16_gate.py` |
| E15 annotators label blind and independently | Valid κ | E15 labelling page guide |
| This file replaces `OPEN_TASKS.md` and the CS546 VGC To-Do doc | One place to look | PR #4 |

## 9. Open questions

- Where is the AnalysisVGC 10.3 plan, and what are Exp 12 and 29?
- Will Atharva's and Ishwar's lanes come back, or are they retired?
- Is the ToolQA paper's ReAct GPT-3.5 figure (about 37% on easy questions, from a third-party leaderboard) right? Not yet checked against the paper (`bd2b725`).

## 10. Change log (newest first)

| Date (UTC) | What | Where |
|---|---|---|
| 2026-11-28 | ToolQA full run taken over by Anushka: 24 conditions queued on Campus Cluster (`ag175-ic`, `secondary`) | section 6.1 |
| 2026-11-28 | Task list updated from the coordinator's handoff: ToolQA full run is the main open task; Exp 7, 13, 14, 18, 19, 22, 26, 33–36 marked done; Exp 16 gate `INCOMPLETE`; PR #6 listed | this file |
| 2026-11-27 | Campus Cluster runs stopped; 990 of 1,014 units done; ToolQA full run 8 of 32 conditions; coordinator's `HANDOFF.md` on `shashwat_runs` | `bd2b725` |
| 2026-11-27 | ToolQA few-shot pilot: gate passes for both models on both catalogues | `61ff7b1` |
| 2026-11-25–26 | Exp 26 (held-out catalogue), 33 (greedy), 34 (verifier-guided LLMLingua-2), 35–36 (VGC-Adapt, Pareto frontiers) built, run and analysed | `56ef915` … `ce867c9` |
| 2026-11-21 | PR #6 opened for `e15-annotator2-labels` | PR #6 |
| 2026-11-21 | ToolQA experiment plan proposed (awaiting team decision) | `docs/toolqa_plan.md` |
| 2026-11-21 | E15 agreement script and results (annotator κ 0.51; text atoms 0.35, value atoms 0.78) | `78af9c1` |
| 2026-11-21 | E15: annotator 2 (Ishwar) finished 200/200 on a separate blind page; labels on branch `e15-annotator2-labels` | `c1b426f` |
| 2026-11-20 | Exp 18–19 (VGC-CEE rule-only) and Exp 22 (retrieval + kind-aware VGC) analyses | `43c6719`, `d5fdd03` |
| 2026-11-19 | Exp 16 gate: `INCOMPLETE` (38 of 40 pairs); allotment 3 sent to and taken back from `Anushka_ICRN` | `903b097`, `72167fd`, `8f02cf3` |
| 2026-11-17 | Exp 16 VGC-CEE scoring units landing on Campus Cluster | `e989536` |
| 2026-11-17 | Exp 32 complete on Campus Cluster: familiarity for all 5 models, then `exp32stats` and its analysis (68 of 75 intervals exclude 0) | `4d577f5` … `1215b5b`, `909685f` |
| 2026-11-17 | Exp 15 analysis script (clean-name vs noisy-name VGC scores); Exp 11 complete; Exp 13 with Llama 70B | `a4bc03f` |
| 2026-11-17 | Exp 15 complete: all 10 `vgc_cn@0.8/0.5` units (7B/8B and 14B/32B/70B, on CC); Llama 70B `drop_optional_property` (Exp 11) | `b8c8ae4` … `5f30dd2`, `88c766e` |
| 2026-11-17 | `OPEN_TASKS.md` became this `HANDOFF.md`; added `CLAUDE.md` and `AGENTS.md` pointing every agent here | PR #4 |
| 2026-11-17 | E15 annotator 1 labels opened as PR #5 (the lane-branch copy `a2097de` was a mistake) | PR #5 |
| 2026-11-17 | ICRN container restart; `Anushka_ICRN` brought back with `~/cs546/restart.sh` | `lanes/Anushka_ICRN/status.md` |
| 2026-11-17 | Exp 30–32 added: kind-by-τ and schema-size analyses, familiarity units queued | `6d2d6af` |
| 2026-11-16 | Exp 10 complete: retrieval curve over all 30 units | `0c6cb2f` |
| 2026-11-16 | Exp 8–11 analysis script; Exp 8 and 9 complete | `13bf63d` |
| 2026-11-16 | `Anushka_ICRN` allotment 2 (4 BM25 units) done; allotment 1 (10 units) done and copied in | `Anushka_ICRN` |
| 2026-11-16 | Allotment 2 for `Anushka_ICRN`: units back from the two silent lanes | `19e4583` |
| 2026-11-16 | E15: annotator 1 finished 200/200 on the labelling page (02:12Z) | E15 Atom Labels |
| 2026-11-16 | Exp 15 and 16 scoring failures fixed (clean-name collisions, token-repeat aborts) | `e3e74e0` |
| 2026-11-16 | Lane worker: NFS merge bug fixed | `5c2e7b3` and earlier |
| 2026-11-16 | Exp 7, 13, 14 analyses | `bff18bd` |
| 2026-11-15 | ICRN lanes set up; allotment 1 (22 units) to Atharva, Ishwar and Anushka | `7678593` |
| 2026-11-15 | Exp 6: budget-matched VGC vs baselines | `0603638` |
| 2026-11-15 | Exp 1–5 and 28 analysis tables | `runs/analysis/` |
| 2026-11-14 | Last noisy-RoTBench extension units (x24n, x18n, x14n) | Campus Cluster and ICRN |
| 2026-11-13 | E18, E24 and E12 at scale on noisy RoTBench | `28110db`, `51ddb0e` |
| 2026-11-12 | Third-turn effect explained; RQ3 reports noisy tools separately; noisy RoTBench by level | PR #3 |
| 2026-11-12 | E15 labelling page published | E15 Atom Labels |
