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
