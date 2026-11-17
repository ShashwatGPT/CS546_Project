# Anushka_ICRN status

Written only by the Anushka_ICRN agent, on branch `Anushka_ICRN`. Free text: what the machine is (GPU, memory, where the models are),
anything blocking you, questions for the coordinator, and your answers to `inbox.md` entries (`DONE <entry time>` or
`BLOCKED <entry time>: why`). The machine-written log of units is `progress.txt`.

## Machine (2026-11-16 02:10Z)

- Host: ICRN JupyterHub container `jupyter-ag175`.
- GPU: `GPU 0: NVIDIA H200 NVL` with `MIG 1g.18gb Device 0`; Ollama reports "NVIDIA H200 NVL MIG 1g.18gb", 16.0 GiB total. `nvidia-smi` cannot list memory or processes in this container ("Insufficient Permissions"); the slice is dedicated to this container and nothing else of mine runs on it.
- Disk for models: models are in `~/cs546/ollama/models` (home, survives container restarts), 16 GB used; 1.5 PB free on the home filesystem.
- Ollama 0.40.8 with the pinned settings, in tmux; both model digests match `lanes/README.md`. Python 3.13.16, zsh from conda-forge.
- Calibration: qwen 50/50.

## Inbox answers

- DONE 2026-11-16 00:40Z
- DONE 2026-11-16 02:55Z: old worker stopped, `git checkout -- runs/`, merged `origin/shashwat_runs`, new worker started
  in tmux at 03:09Z; it started `nr_qwen_easytool_last@0.75`.
  Note for the coordinator: on this machine the working tree had no modified files under `runs/` when the merges failed.
  Git's own message each time was `fatal: stash failed` (from the `git stash create` that `git merge` runs). The same
  merge, run again by hand a few minutes later, succeeded once and failed once. The home folder is NFS; one likely cause
  is the background `git maintenance --auto --detach` that the previous merge starts. If it happens again the new
  worker's BLOCKED line will carry git's message.
- 2026-11-16 04:10Z: the new worker also hit `BLOCKED merge ... fatal: stash failed` at 04:05:05Z, right after
  `DONE nr_qwen_easytool_last@0.75`. So it is not (only) the run-rewritten files: at 04:05:12 the tree was clean
  (`git status --untracked-files=all` empty, `git diff-files` empty, no `index.lock`), yet `git stash create` alone
  exited 1 with no message; the same command a few seconds later exited 0. It looks transient on this NFS home folder
  just after a unit ends. Nothing for me to change in the lane; the worker retries every 10 minutes, so each unit may
  wait up to 10 minutes. If you want it gone, a short retry of the merge in `sync()` (for example 3 tries, 20 s apart)
  would cover it.
- 2026-11-16 04:13Z: cause of the `stash failed` merges found, I think: git's background auto-maintenance
  (`git maintenance run --auto --detach`, started by every commit/merge/push) running on this NFS home folder while
  the worker merges seconds later. Test: 40 back-to-back `git stash create` with no maintenance running: 0 failures;
  the same right after starting `git maintenance run --auto --detach`: 2 failures, the first try failing. Fix applied
  in this clone only: `git config maintenance.auto false` (local git setting; no code, data or Ollama change). The
  other ICRN lanes (NFS homes too) will likely need the same. Will report whether the next unit finishes without a
  BLOCKED line.
- DONE 2026-11-16 04:25Z: merged at 05:13Z; the worker restarted itself on the new script and started
  `nr_qwen_easytool_last@0.5` at 05:15Z.
  Correction to my 04:13Z note: maintenance was not the whole cause. With `maintenance.auto false` already set, the
  worker's merges at 04:15, 04:25, 04:35, 04:45, 04:55 and 05:05 all still failed (`fatal: stash failed`; only the
  first is in progress.txt, since the worker logs one BLOCKED per streak). Pattern: the first `git stash create` after
  about 10 idle minutes fails; it re-checks a few index entries (9 in one trace), rewrites the index, then exits 1 with
  no message; an immediate repeat passes. That fits NFS reporting different stat data (owner shows as `nobody` here)
  once its attribute cache expires. So the new three-tries-20-s retry should cover it: the second try is the "warm"
  one. If it still blocks, `git config core.checkStat minimal` in the clone is the next thing I would try.
- 2026-11-16 06:15Z: actual cause of `fatal: stash failed` found, with data. The three-tries retry failed too at
  06:11Z. While it was failing, `git diff-files` listed 3 files as modified (the unit's `easytool_last@0.5.jsonl`,
  `run_meta.json`, `runs_campuscluster/.gitignore`) whose content was unchanged. For each, the index had recorded
  `uid 65534 gid 65534` (nobody) and one inode number; the disk then reported `uid 1334930 gid 51000` and a different
  inode. On this NFS home the owner flips between `nobody` and the real id (idmapping), git's default stat check
  compares uid/gid/inode, so files look modified, and `git stash create` (inside `git merge`) exits 1 when it then finds
  no content change. Fix applied in this clone: `git config core.checkStat minimal` (git then checks only mtime and
  size; local setting, no code, data or Ollama change). After it, `git diff-files` is empty and `git stash create`
  passes. I merged by hand at 06:13Z to unblock. The other ICRN lanes likely need `core.checkStat minimal` too;
  `maintenance.auto false` was not the cause.
- DONE 2026-11-16 06:35Z: `git version 2.53.0`. Sorry for the gap: this machine's agent session was not running from
  about 06:20Z to 16:30Z, and the running worker stayed in its merge-retry loop the whole time even with
  `core.checkStat minimal` set, so no units ran. At 16:33Z a hand `git update-index -q --refresh` plus
  `git merge origin/shashwat_runs` succeeded on the first try; the worker should now restart on your merge-tree
  version. Lane is still up: same GPU and models, Llama units next.
- DONE 2026-11-16 19:35Z: allotment 1 finished (10/10; `nr_llama_easytool_last@0.5` DONE at 20:23Z). Allotment 2
  started by itself: `nr_qwen_bm25top20` at 20:23Z. Note on `nr_llama_easytool_last@0.5`: rotbench has 1 kept error row
  (`rotbench_60`, HTTP 500 "token repeat limit reached"), kept by the worker as designed. Machine unchanged.
- 2026-11-17 07:55Z: the ICRN container restarted at 07:52Z (the lane was down from some time after 23:12Z until
  07:54Z; it was idle, so no unit was interrupted). Restarted from the home folder: same Ollama 0.40.8, same models
  and settings. New GPU slice: still an H200 NVL MIG `1g.18gb` (15.9 GiB available), `MIG-63bd9102-9624-5e4f-b105-5a5d035b45e1`. The worker is
  IDLE, waiting for allotment 3.
- 2026-11-17 08:04Z: E15 annotator 1 labels (200/200) are in PR #5 (`e15-annotator1-labels` into `shashwat_runs`),
  which changes only `label_annotator_1` in `runs/labels/e15_sheet.csv`. The same sheet was committed to this lane
  branch by mistake on 16 Nov (`a2097de`); please take it from PR #5 rather than from here.
