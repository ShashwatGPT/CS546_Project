# MetaTool sample

`sample_25.json` contains unmodified tool descriptions sampled from the original
[MetaTool catalog](https://github.com/HowieHwong/MetaTool/blob/35e81bb7576826e980c80fed8f8c0a2b4a1e6fbb/dataset/plugin_des.json).
The catalog maps tool names to descriptions; there are no parameter schemas.

`provenance.json` records the exact source URL, revision, SHA-256 hashes, and
sampling procedure. The source catalog had 199 tools; 25 were selected with
Python's `random.Random(0).sample(sorted(catalog), 25)` and written in name order.
The upstream MIT license is retained in `LICENSE`.

Run `python3 examples/run_metatool.py --dry-run` from the repository root to
inspect the sample. Pass `--data` to use a separately downloaded full catalog.
