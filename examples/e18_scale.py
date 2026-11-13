"""E18 at scale: VGC against its random and lowest-score-first (inverse) controls on Qwen2.5-14B, Qwen2.5-32B and
Llama-3.3-70B, exactly as E18 in examples/e18_paired.py (same pairs, tests and saving_flag), with Holm's correction
within the two families (pooled vgc_vs_random, vgc_vs_inverse) over these models only, and separately for the clean
datasets and rotbench_noisy, so the 7B/8B rows in
runs/baselines/e18_paired.csv are unchanged. Cells with a missing file (e.g. rotbench_noisy before its runs land) are
skipped and listed; rerun when they are in.

runs/baselines/e18_scale.csv (columns as e18_paired.csv). Direct pairs at matched deletions, nothing interpolated.

    python3 examples/e18_scale.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import E18_FIELDS, E21_REFS, RUNS, e18, holm, write

LARGE = tuple(E21_REFS)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows = e18(args.runs, missing, models=LARGE)
    # Holm within each family separately for the clean datasets and for rotbench_noisy, so the clean rows committed
    # before the noisy runs landed keep their p_holm (2026-11-13).
    for family in ("vgc_vs_random", "vgc_vs_inverse"):
        for noisy in (False, True):
            group = [r for r in rows if r["comparison"] == family and (r["dataset"] == "rotbench_noisy") == noisy]
            for r, adjusted in zip(group, holm([r["p"] for r in group])):
                r["p_holm"] = adjusted
    write(rows, E18_FIELDS, args.runs / "baselines/e18_scale.csv")
    print(f"E18 at scale: {len(rows)} rows")
    for line in missing:
        print(f"  skipped {line}")
    for r in rows:
        if r["comparison"] in ("vgc_vs_random", "vgc_vs_inverse"):
            print(f"  {r['model'][:11]:11} {r['dataset']:9} τ={r['tau']:<4g} {r['comparison']:14} {r['acc_a']:.3f} vs "
                  f"{r['acc_b']:.3f} diff {r['diff']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g} "
                  f"holm {r['p_holm']:.3g}{' SAVING MISMATCH' if r['saving_flag'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
