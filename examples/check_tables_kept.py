"""Check that rebuilding a model's tables kept every entry already committed (examples/build_tier1.py --models).

For each folder (runs/vgc/<model>, or runs/text_baselines) and table (compressed_tools_extra: condition -> tool;
token_counts_extra: dataset -> condition, or tokenizer -> dataset; tier1_matching: dataset -> entry;
compressed_text_extra: condition -> text), every key two levels down in HEAD must have the same value in the
working tree; new keys (e.g. rotbench_noisy's) may be added. Shards are merged as vgc/shards.py does. Exits 1 on any
change and prints it. Standard library only.

    python3 examples/check_tables_kept.py runs/vgc/<model> [...]
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import shards

TABLES = (("compressed_tools_extra", 1), ("token_counts_extra", 2), ("compressed_text_extra", 1))  # last: text_baselines


def head_copy(folder, out):
    names = subprocess.run(["git", "ls-tree", "--name-only", "HEAD", f"{folder}/"], capture_output=True, text=True,
                           check=True).stdout.split()
    for name in names:
        if name.endswith(".json"):
            data = subprocess.run(["git", "show", f"HEAD:{name}"], capture_output=True, check=True).stdout
            (out / Path(name).name).write_bytes(data)


def changed(old, new):
    return [f"{a}/{b}" for a in old for b in old[a] if new.get(a, {}).get(b) != old[a][b]]


def main(argv=None):
    folders = (argv if argv is not None else sys.argv[1:])
    bad = []
    for folder in folders:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            head_copy(folder, tmp)
            for stem, depth in TABLES:
                if shards.paths(tmp, stem):
                    bad += [f"{folder} {stem} {k}" for k in changed(shards.load(tmp, stem, depth),
                                                                    shards.load(folder, stem, depth))]
            if (tmp / "tier1_matching.json").exists():
                old = json.loads((tmp / "tier1_matching.json").read_text())
                new = json.loads((Path(folder) / "tier1_matching.json").read_text())
                bad += [f"{folder} tier1_matching {k}" for k in changed(old, new)]
    print("committed table entries kept" if not bad else f"COMMITTED TABLE ENTRIES CHANGED ({len(bad)}): {bad[:20]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
