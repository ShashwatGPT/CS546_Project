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
| Workers | `examples/campuscluster_worker.sbatch`: partition `secondary`, one H100 per job, 4 h limit, requeued if preempted. Each worker claims work units (`examples/campuscluster_pool.py`, state in `/scratch/sg129/vgc-pool`, flock on Lustre), runs them, commits, stops claiming with < 25 min left, and keeps 8 workers pending while units remain |
| Units | `examples/campuscluster_unit.sh <unit>`: `score_<m>`, `drift_<m>`, `base_<m>_<cond>` (11), `vgc_<m>_<cond>` (13, after `score_<m>`), `peak_<m>`, then `rerun` and `check`; 56 in all, no two write the same file. `score_<m>` first runs a judge smoke test on 2 tools in a scratch folder and stops if the judge does not load or gives constant scores |
| Results root | `VGC_RUNS_ROOT` (default `runs`) is read by run_baselines, score_vgc, build_vgc, run_peakedness and the summaries; run_baselines adds to `run_meta.json` under a lock, since several workers run conditions of one model |

```sh
mkdir -p /scratch/sg129/vgc-pool/slurm && for i in $(seq 8); do sbatch examples/campuscluster_worker.sbatch; done
python3 examples/campuscluster_pool.py /scratch/sg129/vgc-pool status
grep -h "rotbench" runs_campuscluster/logs/units/*.log | tail      # one line per finished condition
```

Each unit's log (`logs/units/<unit>.log`) starts every attempt with the node, job id and GPU. A unit that fails three
times is given up (`/scratch/sg129/vgc-pool/failed/<unit>`) and needs a look; one cut by the time limit is resumed by
another worker.

Why not IllinoisComputes-GPU (ag175-ic's allocation): its job priority is queue age plus partition only (fair-share
weight 0), with about 125 GPU jobs pending ahead, many of them multi-day, so a new 1-GPU job was estimated to start on
Nov 14 even with a 2 h limit. `secondary` H100s start the same day. `ic-express` has only 20 GB MIG slices (another
setting), and `scavenger` is preemptible with a different GPU mix.

