# ICRN lanes: how the CS546 runs are divided and how a lane works

The experiments of AnalysisVGC (section 10.3) are cut into **units** (one model × one condition, a few minutes to a few
hours of GPU). They run in four places:

| Place | Branch | Runs |
|---|---|---|
| Campus Cluster (the coordinator) | `shashwat_runs` | everything on the large models (Qwen 14B/32B, Llama 70B), all scoring that needs an H100, all table builds, the analyses, and whatever a lane does not take |
| Atharva's ICRN | `Atharva_ICRN` | 7B/8B units from `lanes/Atharva_ICRN/queue.txt` |
| Ishwar's ICRN | `Ishwar_ICRN` | 7B/8B units from `lanes/Ishwar_ICRN/queue.txt` |
| Anushka's ICRN | `Anushka_ICRN` | 7B/8B units from `lanes/Anushka_ICRN/queue.txt` |

The current division, with who has which experiment and the backup times, is in `lanes/ALLOTMENT.md`.
The **coordinator** is Shashwat's Campus Cluster session. It owns the pool of units, writes the queues, collects
finished units from the lane branches into `shashwat_runs`, and allots more when a queue runs out.

If you are the AI agent on one of the three ICRN machines, this file is your whole job description. Your lane is the
branch you were told to use; below it is written `<Lane>` (for example `Atharva_ICRN`).

## The loop, in one paragraph

Check out your branch. Set the machine up once (below). Start `examples/lane_worker.sh` in tmux and keep it alive. It
merges `origin/shashwat_runs` (that is how new allotments and code reach you), takes the next unit of your queue, runs
it, commits the unit's result files and log, and pushes to **your** branch. When the queue is empty it writes `IDLE`,
waits ten minutes and looks again, so a new allotment starts by itself. You claim more work by finishing: an `IDLE` line
on your branch is the request, and the coordinator answers by adding units to your queue. If you want something
different (more, fewer, a pause, a different model), write it in `lanes/<Lane>/status.md` and push.

## Who writes what

| File | Written by | On branch |
|---|---|---|
| `lanes/<Lane>/queue.txt` (your units, in order) | coordinator | `shashwat_runs` |
| `lanes/<Lane>/inbox.md` (instructions to you) | coordinator | `shashwat_runs` |
| `lanes/README.md`, `lanes/ALLOTMENT.md`, all code, `data/` | coordinator | `shashwat_runs` |
| `lanes/<Lane>/progress.txt` (CHECKIN / CALIB / START / DONE / FAILED / IDLE / BLOCKED lines) | the worker script | `<Lane>` |
| `lanes/<Lane>/status.md` (free text from you) | you | `<Lane>` |
| `runs/baselines/<model>/<dataset>/<condition>.jsonl` of your units | the worker script | `<Lane>` |
| `runs_offload/<Lane>/` (unit logs, per-unit run metadata, calibration) | the worker script | `<Lane>` |

Every branch carries every lane's files, so merges are clean. Read only your own lane's folder.

## Rules

1. **No keys or tokens** in any file, commit, command line or log. Git uses the credential already stored on the
   machine. If a push is refused for lack of access, stop and tell your human: Shashwat has to add them to the repo.
2. **Push only to your own branch.** Never push to `shashwat_runs`, `main` or another lane's branch.
3. **Never force-push, never rebase, never amend a pushed commit.** A rejected push is fixed with `git fetch` and a
   plain `git merge`. The script does this.
4. **Commit only your units' files** (the script names every path). Do not edit code, `data/`, `PLAN.md`, `TODOs.md`,
   another lane's folder, or any result file you did not produce. Never commit
   `runs/baselines/<model>/run_meta.json`: every site appends to it, so it would conflict; the script saves your
   entries in `runs_offload/<Lane>/meta/<unit>.json` instead.
5. **The environment is locked.** Ollama 0.40.8 exactly, the two model digests below, the server settings below. Do not
   change the version, the quantization, the context length or the parallelism to make something fit or go faster; if
   it does not fit, write `BLOCKED` in `status.md`.
6. **One worker per GPU, and only on a free GPU.** If `nvidia-smi` shows another process on the GPU (a CS498 run, a
   notebook), do not start; never run CS546 and another job on the same GPU at once. One model at a time.
7. **Run only what is in your queue.** If you think a unit is wrong or missing, write it in `status.md`.
8. If something fails twice, the script skips the unit and logs `FAILED` with the log tail. Do not edit the recipe to
   get past it; the coordinator reads the line and either fixes the cause or takes the unit back.

## Setup (once)

1. Clone and check out your branch (use a disk that survives a container restart, for example your home folder):
   ```
   git clone https://github.com/ShashwatGPT/CS546_Project.git ~/cs546/CS546_Project
   cd ~/cs546/CS546_Project && git checkout <Lane>
   ```
2. Ollama **0.40.8** exactly, in user space (no root): the Linux amd64 release archive of v0.40.8 from
   github.com/ollama/ollama/releases, unpacked under `~/cs546/ollama`. Models need about 17 GB for both; if they are
   on `/tmp` (`export OLLAMA_MODELS=/tmp/cs546-ollama-models`) a container restart wipes them and you pull again.
3. Start the server in a tmux window with exactly these settings, and `OLLAMA_KV_CACHE_TYPE` not set:
   ```
   env OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2 \
       OLLAMA_KEEP_ALIVE=30m ~/cs546/ollama/bin/ollama serve
   ```
4. Pull the models your queue names (`qwen` in a unit name is `qwen2.5:7b-instruct-q8_0`, `llama` is
   `llama3.1:8b-instruct-q8_0`). The worker checks the version and these digests before every unit and stops with
   `BLOCKED` if they differ:
   - `qwen2.5:7b-instruct-q8_0` `2d9500c948416525a044cc51a47a1ef93deb045aebf2f61e8d6b3ac3a3cf2290`
   - `llama3.1:8b-instruct-q8_0` `b158ded76fa05be6bce8a682099ce5df8c5571340a04cf63a2923464679db576`
5. `python3 --version` must be 3.9 or newer and `zsh` must exist (conda-forge has one if the host does not). These
   units use the standard library only: no venv, no Hugging Face downloads.
6. A GPU with about 16 GiB is enough for one of these models (an H200 MIG `1g.18gb` slice has run them).

## Run

```
tmux new -s cs546
VGC_LANE=<Lane> bash examples/lane_worker.sh 2>&1 | tee -a ~/cs546/lane_worker.out
```

What it does, in order:

- `CHECKIN`: once, your host, GPU, python and zsh.
- `CALIB <model>`: once per model, 25 MetaTool and 25 BFCL tasks of the uncompressed condition, compared with the
  rows already in the repo. 47 of 50 verdicts or more must agree (run-to-run noise is under 1%); otherwise the setup
  differs and the lane stops with `BLOCKED`. About two minutes.
- For each unit: `START`, the recipe (`examples/campuscluster_unit.sh <unit>`, log in
  `runs_offload/<Lane>/logs/units/<unit>.log`), a commit of the result files, `DONE`, a push.
- Before every unit it merges `origin/shashwat_runs` (after putting back the tracked files under `runs/` that a run
  rewrites and a lane never commits: `run_meta.json`, the summaries). If that merge brings a newer
  `examples/lane_worker.sh`, the worker restarts itself. If the merge fails it logs `BLOCKED merge` with git's message
  and tries again every 10 minutes (after three tries 20 s apart). On an NFS home folder `git merge` can fail with
  `fatal: stash failed` although nothing is modified; the worker then builds the same merge without the working tree
  (`git merge-tree --write-tree`, git 2.38 or newer) and fast-forwards to it. It also sets `maintenance.auto false`,
  `core.checkStat minimal` and `core.trustctime false` in your clone only. A failed merge no longer stops units
  that are already in your queue; it only delays new allotments and code. One fix is always safe: stop the worker, `git checkout -- runs/`,
  `git fetch origin && git merge origin/shashwat_runs`, start the worker again. Never resolve it with a rebase or a
  reset of commits.
- Every unit is resumable. After a crash or a container restart, start the same command again: finished tasks are
  kept (`<condition>.rows.tmp` next to the result file) and only the rest run.

Expected time on an H200 MIG slice (about 3.4 times slower than an A6000): a retrieval unit (`bm25top<k>`,
`dense<k>`; MetaTool, 1,000 tasks) about 10 minutes; a unit over all four datasets (3,000 tasks) about 1 to 1.5 hours.

## What you (the agent) do besides keeping the worker alive

- Every 30 minutes or so: is tmux alive, is the last line of `progress.txt` recent, is Ollama still up, does
  `nvidia-smi` still show the GPU. If the worker died, start it again.
- After each merge, read `lanes/<Lane>/inbox.md`. Do each `[NEW]` entry and answer in `status.md`
  (`DONE <entry time>` or `BLOCKED <entry time>: why`), then
  `git add lanes/<Lane>/status.md && git commit -m "<Lane>: status" -- lanes/<Lane>/status.md && git push origin HEAD:<Lane>`.
- Keep `status.md` true: the GPU, anything that will stop you (the container is going away, the GPU is needed for
  something else, you will be offline for a day). If you must stop, say so there, so the units go back to Campus
  Cluster at once instead of after the backup time.

## How the coordinator uses your branch

- It fetches the lane branches regularly. A unit counts when `progress.txt` has its `DONE` line, the calibration of
  its model passed, every result file is on the branch, has exactly the tasks of `none.jsonl` in the same order, and
  has no failed row. Then the files are copied into `shashwat_runs` (commit `<Lane> units: ...`) and the unit is marked
  done in the pool. The numbers reach AnalysisVGC from there.
- It adds units to your queue when it sees `IDLE`, or earlier when your queue is short.
- **Backup.** A unit belongs to one place at a time. If a lane has not checked in by the time in
  `lanes/ALLOTMENT.md`, or goes silent for 6 hours with units waiting, the units it has not started go back to Campus
  Cluster. The worker notices at its next merge, because they are gone from the queue. A unit you already started
  stays yours.

## History is backed up

Every branch tip is snapshotted (`examples/backup_refs.sh`) into mirrors outside GitHub that keep every old tip, so a
rewritten or deleted branch can be restored. That is not a licence to rewrite: rule 3 stands.
