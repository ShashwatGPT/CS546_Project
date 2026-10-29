"""Remove rows whose request failed (an `error`, e.g. Ollama HTTP 500) from result files, so a rerun of
examples/run_baselines.py runs just those tasks again. Exit status 0 if rows were removed, 1 if there were none.

    python3 examples/drop_failed_rows.py runs/baselines/*/rotbench_noisy/*.jsonl
    python3 examples/drop_failed_rows.py --check FILES   # only report; exit 1 if any row failed or a file is short

--keep TEXT leaves alone (neither drops nor counts) rows whose error contains TEXT: failures that a rerun reproduces
exactly, such as Ollama's "token repeat limit reached" (the model repeats itself at temperature 0 until Ollama aborts
the reply). Such a row stays in the file, scored as a wrong answer.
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
    parser.add_argument("--keep", action="append", default=[], metavar="TEXT",
                        help="leave rows whose error contains TEXT (repeatable)")
    args = parser.parse_args(argv)
    removed, counts = 0, {}

    def drop(r):
        return bool(r.get("error")) and not any(text in r["error"] for text in args.keep)

    for path in args.files:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        failed = [r["id"] for r in rows if drop(r)]
        kept_failed = sum(1 for r in rows if r.get("error") and not drop(r))
        if kept_failed:
            print(f"{path}: {kept_failed} failed row(s) kept (--keep)", flush=True)
        counts[str(path)] = len(rows)
        if failed:
            print(f"{path}: {len(failed)} failed: {', '.join(failed)}", flush=True)
            removed += len(failed)
            if not args.check:
                kept = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows if not drop(r))
                path.write_text(kept, encoding="utf-8")
    if args.check:
        sizes = sorted(set(counts.values()))
        print(f"{len(counts)} files, rows per file: {sizes}, failed rows: {removed}")
        return 1 if removed or len(sizes) != 1 else 0
    return 0 if removed else 1


if __name__ == "__main__":
    sys.exit(main())
