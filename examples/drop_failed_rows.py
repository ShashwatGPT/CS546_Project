"""Remove rows whose request failed (an `error`, e.g. Ollama HTTP 500) from result files, so a rerun of
examples/run_baselines.py runs just those tasks again. Exit status 0 if rows were removed, 1 if there were none.

    python3 examples/drop_failed_rows.py runs/baselines/*/rotbench_noisy/*.jsonl
    python3 examples/drop_failed_rows.py --check FILES   # only report; exit 1 if any row failed or a file is short
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--check", action="store_true", help="report failed rows and row counts; change nothing")
    args = parser.parse_args(argv)
    removed, counts = 0, {}
    for path in args.files:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        failed = [r["id"] for r in rows if r.get("error")]
        counts[str(path)] = len(rows)
        if failed:
            print(f"{path}: {len(failed)} failed: {', '.join(failed)}", flush=True)
            removed += len(failed)
            if not args.check:
                kept = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows if not r.get("error"))
                path.write_text(kept, encoding="utf-8")
    if args.check:
        sizes = sorted(set(counts.values()))
        print(f"{len(counts)} files, rows per file: {sizes}, failed rows: {removed}")
        return 1 if removed or len(sizes) != 1 else 0
    return 0 if removed else 1


if __name__ == "__main__":
    sys.exit(main())
