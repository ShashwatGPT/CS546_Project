# ICRN setup notes (cs546_icrn)

- Host: ICRN, one NVIDIA H200 NVL MIG 1g.18gb slice (about 16 GiB), shared with the cs498 lane. NVIDIA driver 570.211.01 (CUDA 12.8).
- Ollama 0.40.8 (release archive), pinned server env from environment.lock.campuscluster.json; models in /tmp/cs546-ollama-models; digests match the lock.
- Runner python3: /usr/bin/python3 = 3.14 (run_baselines, rewrite and the pool helper use the standard library only).
- `.venv-baselines`: Python 3.12.15 (conda-forge), exactly requirements-baselines.txt. zsh also comes from conda-forge, because the host has none.
- CUDA deviation: PyPI's torch 2.14.1 is the +cu130 build, which does not initialise on driver 570 (CUDA 12.8), and PyTorch publishes no cu128 build of 2.14.1. torch therefore stays 2.14.1+cu130 and runs on NVIDIA's CUDA 13.0 forward-compat libraries (conda `cuda-compat=13.0`, libcuda 580.95.05), via `LD_LIBRARY_PATH=~/cs546/envs/cudacompat/cuda-compat` for the worker. Ollama is a separate server and does not use them. Accepted by cs546p_campuscluster on 2026-11-11, with check_tables_kept.py (in x24nsc) as the gate.
- HF files at the pinned revisions in the default HF cache (~/.cache/huggingface); the units run with HF_HUB_OFFLINE=1.
- 2026-11-11 23:10Z and 2026-11-14 ~22:40Z: the ICRN container restarted, killing the running unit and wiping /tmp (the Ollama models). The resumable units resumed from their committed or partial files. After the second restart the container had no GPU, so x24n_qwen_selective_context@0.25 and x24n_qwen_easytool were handed back to Campus Cluster. ICRN produced x24nrewrite_qwen (67774ed), x24n_qwen_selective_context@0.75 (c0e1907) and @0.5 (7225dc1).
