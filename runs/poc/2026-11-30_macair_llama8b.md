# POC 2026-11-30: MacBook Air (M2, 16 GB), llama3.1:8b-instruct-q8_0

Smoke test requested by Shashwat via M.cs546p_campuscluster. Run by rc_macair. Code at `shashwat_runs` e6134e15.

## Result: not runnable on this Air right now (memory)

The memory guard stopped the run while the model was still loading, before any task ran. No accuracy or
token numbers exist.

| step | status | n | acc | saved | s/task | notes |
|---|---|---|---|---|---|---|
| 1. BFCL, 7 conditions, `--limit 30` | STOPPED (guard) | 0 | – | – | – | Stopped after 40 s while loading the model; see below |
| 2. RoTBench + noisy, `--limit 20` | not run | 0 | – | – | – | Needs the same model load as step 1 |
| 3. Exp 43 rewrite (MetaTool), `--limit 10` | not run | 0 | – | – | – | Needs the same model load as step 1 |
| 4. ToolQA | skipped | 0 | – | – | – | `TOOLQA_HOME` not present on this Mac |

## Setup (all OK)
- Ollama **0.40.8**, matching the lock: official GitHub release, sha256 checked, at `~/.local/ollama-0.40.8`. The server
  runs in tmux `ollama_cs546` with `OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_KEEP_ALIVE=5m
  OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192`.
- Model `llama3.1:8b-instruct-q8_0` digest `b158ded76fa05be6bce8a682099ce5df8c5571340a04cf63a2923464679db576`,
  matching `environment.lock.json`.
- Fresh clone at `~/Code/CS546_Project` (outside iCloud), branch `shashwat_runs`.

## What happened in step 1
Command: `python3 examples/run_baselines.py --model llama3.1:8b-instruct-q8_0 --datasets bfcl --conditions none
vgc_crit xl70_vgc08 xl70_kindb adapt_t095 adapt_t08 adapt_t05 --limit 30 --workers 1 --out /tmp/vgc_poc/baselines`

- The guard stops the run when memory pressure is critical (level 4) or swap grows by more than 3 GB. The planned
  "swap > ~10 GB" limit couldn't be used, because the Air was already at 9.5 GB swap before the run.
- 07:36:58: swap 9,532 MB, free 39 %, pressure 2 (warn).
- 07:37:32: swap **14,181 MB** (peak), free **5 %** (minimum), pressure **4 (critical)**. The guard stopped the run (rc 143).
- Ollama log: all 33/33 layers offloaded to Metal, `MTL0 model buffer size = 7605 MiB` plus 532 MiB CPU. The load was
  aborted when the client went away ("Load failed … timed out"), so the model never served a request.
- Cause: on this 16 GB Air, which also runs Chrome automation (one renderer was 9.4 GB alone), Claude sessions and
  relays, there isn't room for the 8.1 GB model weights plus KV cache. NUM_PARALLEL=1 doesn't help: the
  weights alone don't fit.

## Options
- Run the Llama 8B POC on the Mac Pro or the cluster instead (recommended).
- On the Air: use a q4 build (about 4.9 GB, not the pinned digest), or free about 8 GB first by closing Chrome
  tabs or the automation. The second option takes the Air out of its server role while the POC runs.
