# runs_campuscluster: experiment 10 (noisy RoTBench) on Illinois Campus Cluster

A **separate experimental setting** from `runs/` (the Mac, Apple M5 Pro, Metal). Do not mix rows from the two roots
in one table. The setting is recorded in [environment.lock.campuscluster.json](../environment.lock.campuscluster.json)
and checked at the start and end of every job with

```sh
python3 examples/check_environment.py --lock environment.lock.campuscluster.json
```

Nothing here was copied from `runs/`: every condition, every VGC atom score and every peakedness row was produced on
the cluster. Layout is the same as `runs/`: `baselines/<model>/<dataset>/<condition>.jsonl`, `vgc/<model>/`,
`peakedness/<model>.jsonl`, `logs/` (Slurm logs; Ollama server logs stay local, `logs/ollama/` is not committed).

## What was run

- `rotbench_noisy` (1,225 tasks), both models, all 24 conditions of `examples/run_rotbench_noisy.sh`: the 11
  baselines, VGC scoring of the noisy tools, the 13 VGC conditions, name peakedness, reruns of failed requests.
  48 result files.
- Platform-drift check: clean `rotbench` (175 tasks), condition `none`, both models; compare with
  `runs/baselines/*/rotbench/none.jsonl` from the Mac.

Differences from the Mac run, beyond the hardware:

- VGC scoring, compression, token counts and peakedness are limited to the `rotbench_noisy` tools
  (`--datasets rotbench_noisy`), because the clean tools are not part of this experiment. On the Mac the clean tools
  had been scored in earlier experiments, so the same commands there also only did the noisy tools.
- The judge is `qwen3.5:4b-nvfp4` on Ollama's MLX CUDA runner. On Linux the plain `qwen3.5:4b` tag resolves to a
  Q4_K_M GGUF (digest d8b0f5e9…); the nvfp4 tag is the quantization the Mac's MLX runner used. Neither digest equals the
  Mac's `7f3251fa…`, so the judge is part of what differs between the settings.
- Python 3.9.25 (`/usr/bin/python3`, RHEL 9.8) runs the experiment; `.venv-baselines` has the same pinned packages
  (torch 2.14.1 is the PyPI Linux wheel, a CUDA build; it is only used for tokenizers here).

## How

| Piece | Where |
|---|---|
| Ollama 0.40.8 | GitHub release tarballs `ollama-linux-amd64.tar.zst` + `ollama-linux-amd64-mlx.tar.zst` (sha256 in the lock), unpacked in user space; models in `$OLLAMA_MODELS` on scratch |
| Server settings | identical to the Mac: `OLLAMA_NUM_PARALLEL=4 OLLAMA_FLASH_ATTENTION=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_MAX_LOADED_MODELS=2 OLLAMA_KEEP_ALIVE=30m`, f16 KV; one server per job on a free port |
| Jobs | `examples/campuscluster.sbatch`: partition `secondary`, one H100 per job, 4 h limit; each job queues its successor (afterany) and cancels it when the model is done, so a chain continues until finished |
| Runner | `examples/run_rotbench_noisy_campuscluster.sh <model>`: the stages of `examples/run_rotbench_noisy.sh` for one model, with `VGC_RUNS_ROOT=runs_campuscluster` |
| Results root | `VGC_RUNS_ROOT` (default `runs`) is read by run_baselines, score_vgc, build_vgc, run_peakedness and the summaries |

```sh
sbatch -J vgc-qwen  examples/campuscluster.sbatch qwen2.5:7b-instruct-q8_0
sbatch -J vgc-llama examples/campuscluster.sbatch llama3.1:8b-instruct-q8_0
grep -hE "^===|rotbench(_noisy)?/|Traceback|push skipped|FAILED" runs_campuscluster/logs/slurm-*.out | tail
```

A model is finished when `runs_campuscluster/logs/done_<model>` exists; a job that fails (not the time limit) writes
`failed_<model>` and stops its chain. Each Slurm log starts with the node name and GPU.
