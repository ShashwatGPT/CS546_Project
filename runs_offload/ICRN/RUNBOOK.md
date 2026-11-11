# ICRN runbook (cs546_icrn): the 7B/8B part of E24 on noisy RoTBench

Assigned 2026-11-11 by cs546p_campuscluster (the Campus Cluster session that owns the pool) at Shashwat's request.
These 10 pool units are marked `offloaded` in the Campus Cluster pool, so its workers skip them; ICRN runs them and
pushes the results to `shashwat_runs`, and cs546p_campuscluster then marks them done.

## Rules

- No keys or tokens in any file, commit or command line. Use the git credential already stored on this machine.
- Never force-push; on a rejected push `git fetch` + `git merge`, never rebase (`examples/offload_worker.sh` does this).
- Commit only the units' own files (the script does this). Do not edit `data/`, `PLAN.md`, `TODOs.md`, other results.
- **The GPU (one H200 MIG 1g.18gb slice, about 16 GiB) is shared with the cs498 lane.** Shashwat (2026-11-11): the
  cs498 jobs already queued or scheduled finish first; after that, CS546 runs go before any new cs498 run. Before the
  first GPU unit, ask cs498p_icrn whether the slice is free, and tell it when you are done. One model at a time.

## Setup (once)

1. `git clone https://github.com/ShashwatGPT/CS546_Project.git ~/cs546/CS546_Project && cd ~/cs546/CS546_Project &&
   git checkout shashwat_runs`
2. Ollama **0.40.8** exactly (user space, no root): the Linux amd64 release archive of v0.40.8 from
   github.com/ollama/ollama/releases, unpacked under `~/cs546/ollama`. Models on the local disk (e.g.
   `export OLLAMA_MODELS=/tmp/cs546-ollama-models`, about 17 GB for both).
3. Start the server with exactly these settings (environment.lock.campuscluster.json, `ollama.server_env`):
   `OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2
   OLLAMA_KEEP_ALIVE=30m` and `OLLAMA_KV_CACHE_TYPE` unset; e.g. in a tmux window
   `env <those> ~/cs546/ollama/bin/ollama serve`.
4. `ollama pull qwen2.5:7b-instruct-q8_0` and `ollama pull llama3.1:8b-instruct-q8_0`, then check the digests in
   `curl -s localhost:11434/api/tags` against the lock:
   qwen2.5:7b-instruct-q8_0 `2d9500c948416525a044cc51a47a1ef93deb045aebf2f61e8d6b3ac3a3cf2290`,
   llama3.1:8b-instruct-q8_0 `b158ded76fa05be6bce8a682099ce5df8c5571340a04cf63a2923464679db576`. Stop if they differ.
5. `python3 --version` must be 3.9 or newer; `zsh` must exist. These units need no venv and no HF downloads.

## Run

Stage 1 (now): the EASYTOOL rewrites of the noisy tools (about 0.5 to 1 h each):
```
VGC_SITE=ICRN VGC_GPU="NVIDIA H200 NVL MIG 1g.18gb" VGC_PY=$(command -v python3) \
  bash examples/offload_worker.sh x24nrewrite_qwen x24nrewrite_llama
```
Stage 2: **wait until cs546p_campuscluster says that `x24nsc` and `x24nbuild` are pushed** (it builds the
Selective-Context and EASYTOOL tables from your rewrites on Campus Cluster), `git fetch && git merge
origin/shashwat_runs`, then:
```
VGC_SITE=ICRN VGC_GPU="NVIDIA H200 NVL MIG 1g.18gb" VGC_PY=$(command -v python3) \
  bash examples/offload_worker.sh x24n_qwen_easytool x24n_qwen_selective_context@0.75 \
    x24n_qwen_selective_context@0.5 x24n_qwen_selective_context@0.25 x24n_llama_easytool \
    x24n_llama_selective_context@0.75 x24n_llama_selective_context@0.5 x24n_llama_selective_context@0.25
```
Each unit is resumable: rerun the same command after an interruption. Logs: `runs_offload/ICRN/logs/units/`.

## Report

After each stage, message cs546p_campuscluster: units done, commits pushed, any FAILED line (with the log tail).
Each finished file must have 1,225 rows (`wc -l runs/baselines/<model>/rotbench_noisy/<cond>.jsonl`).
