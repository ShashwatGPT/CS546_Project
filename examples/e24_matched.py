"""E24 and E12 (TODOs.md) at matched savings: prior methods and kind-aware VGC against the model's own VGC curve.

E24: `easytool` (an EASYTOOL-style rewrite of each schema by the target model) and `selective_context@r`
(Selective-Context, GPT-2 self-information, keeping a fraction r). E12: `vgc_kind_a`, `vgc_kind_b` (kind-aware VGC that
never deletes enums or optional content). Each arm is compared with the model's own <ref> curve (none, then every
<ref>@τ that was run) interpolated linearly at the arm's schema saving, as E13 in examples/e18_paired.py; ref is vgc and,
where it was run, vgc_text.

runs/baselines/e24_matched.csv, per model, dataset (main metric), arm and ref: the arm's saving and accuracy, the
bracketing curve points, the interpolated reference accuracy, the paired diff (bootstrap interval; McNemar when the
reference is a single run condition, else sign flips) and Holm's correction within each family (E24, E12) over the vgc
rows, separately for the 7B/8B models and the large ones (Qwen2.5-14B/32B, Llama-3.3-70B; as examples/e18_scale.py), so
adding the large models leaves the 7B/8B p_holm unchanged. Rows with interpolated = 1 have an interpolated reference and should be quoted as such. Arms whose saving falls
outside the curve are skipped and listed. Standard library only.

    python3 examples/e24_matched.py
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import E21_REFS, MAIN, RUNS, holm, load_rows, matched, write

FAMILIES = {"E24": ("easytool", "selective_context@0.75", "selective_context@0.5", "selective_context@0.25"),
            "E12": ("vgc_kind_a", "vgc_kind_b")}
REFS = ("vgc", "vgc_text")
FIELDS = ["family", "model", "dataset", "metric", "arm", "own_method", "saving_arm", "acc_arm", "own_lower",
          "saving_lower", "acc_lower", "own_upper", "saving_upper", "acc_upper", "weight", "acc_own_interp", "n",
          "diff", "ci_lo", "ci_hi", "test", "p", "p_holm", "interpolated"]


def e24(runs, missing):
    out = []
    for folder in sorted(p for p in (runs / "baselines").iterdir() if p.is_dir()):
        model = folder.name
        for dataset, metric in MAIN.items():
            for family, arms in FAMILIES.items():
                for arm_name in arms:
                    arm = load_rows(runs, model, dataset, arm_name)
                    if arm is None:
                        continue
                    for ref in REFS:
                        if not list((folder / dataset).glob(f"{ref}@*.jsonl")):
                            continue
                        row = matched(runs, model, dataset, metric, arm_name, arm, ref, missing)
                        if row:
                            out.append({"family": family, "arm": arm_name, **row, "p_holm": ""})
    for family in FAMILIES:
        # Separate families for the 7B/8B and large models, and for the large models' clean datasets and
        # rotbench_noisy (whose runs landed later, 2026-11-13), so committed rows keep their p_holm. The 7B/8B E12
        # family has always included its rotbench_noisy rows; the 7B/8B E24 rotbench_noisy runs landed 2026-11-15 and
        # get their own family too.
        for large in (False, True):
            for noisy in ((False, True) if large or family == "E24" else (None,)):
                rows = [r for r in out if r["family"] == family and r["own_method"] == "vgc"
                        and (r["model"] in E21_REFS) == large
                        and (noisy is None or (r["dataset"] == "rotbench_noisy") == noisy)]
                for r, q in zip(rows, holm([r["p"] for r in rows])):
                    r["p_holm"] = q
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=RUNS)
    args = parser.parse_args(argv)
    missing = []
    rows = e24(args.runs, missing)
    write(rows, FIELDS, args.runs / "baselines/e24_matched.csv")
    print(f"E24/E12: {len(rows)} rows (references interpolated where interpolated=1)")
    for r in rows:
        holm_text = f" holm {r['p_holm']:.3g}" if r["p_holm"] != "" else ""
        print(f"  {r['family']} {r['model'][:11]:11} {r['dataset']:14} {r['arm']:22} vs {r['own_method']:8} save "
              f"{r['saving_arm']:.3f} acc {r['acc_arm']:.3f} vs {r['acc_own_interp']:.3f} diff {r['diff']:+.3f} "
              f"[{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}] p {r['p']:.3g}{holm_text}"
              + (" interp" if r["interpolated"] else ""))
    for line in missing:
        print(f"  skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
