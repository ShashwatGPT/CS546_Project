"""E15 (TODOs.md, section 3b): do two people agree with each other, and with the judge, on the 200 sampled atoms?

Reads runs/labels/e15_sheet.csv (examples/build_e15_sheet.py; labels 0 = Unfaithful, 1 = Partial, 2 = Faithful) and
reports, for all atoms and split into the text atoms scored by the LLM judge (description, description_sentence,
param_description, param_description_sentence) and the value atoms scored by the rule judges (enum, enum_value,
default, optional_property):

    a1_vs_a2      the two annotators on 0/1/2: Cohen's κ, linearly weighted κ, raw agreement; and binary κ on
                  "Faithful (2)" against "not Faithful (0 or 1)".
    a<k>_vs_judge each annotator against the judge, binary: label 2 against judge score >= 0.8 (the deletion
                  threshold the main results use), Cohen's κ and raw agreement; and on three levels, with the judge
                  binned >= 0.8 -> 2, >= 0.5 -> 1, else 0, linearly weighted κ. Spearman's ρ between the judge's
                  score and the label.

Every κ has a 95% percentile bootstrap interval over atoms (seeded, HYPERPARAMETERS.bootstrap_samples resamples).
A κ is blank where it is undefined (both raters constant on the resample or the group). Rows with a label missing
are left out and counted. Per atom kind: the CSV only (16 to 32 atoms each, so the intervals are wide).
Standard library only.

    python3 examples/e15_agreement.py  ->  runs/analysis/e15_agreement.csv, e15_agreement.md
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vgc import stats
from vgc.config import HYPERPARAMETERS

ROOT = Path(__file__).resolve().parent.parent
SHEET = ROOT / "runs" / "labels" / "e15_sheet.csv"
OUT = ROOT / "runs" / "analysis"
TEXT_KINDS = ("description", "description_sentence", "param_description", "param_description_sentence")
RULE_KINDS = ("enum", "enum_value", "default", "optional_property")
TAU = 0.8
FIELDS = ["group", "comparison", "scale", "n", "agreement", "kappa", "kappa_lo", "kappa_hi", "weighted_kappa",
          "weighted_kappa_lo", "weighted_kappa_hi", "spearman"]


def kappa(a, b, levels, weighted=False):
    """Cohen's κ for paired ratings on ordered `levels`; linear weights when `weighted`. None where undefined."""
    n, k = len(a), len(levels)
    if n == 0:
        return None
    index = {v: i for i, v in enumerate(levels)}
    observed = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        observed[index[x]][index[y]] += 1
    rows = [sum(r) for r in observed]
    cols = [sum(observed[i][j] for i in range(k)) for j in range(k)]
    weight = (lambda i, j: abs(i - j) / (k - 1)) if weighted else (lambda i, j: 0.0 if i == j else 1.0)
    disagree_obs = sum(weight(i, j) * observed[i][j] for i in range(k) for j in range(k)) / n
    disagree_exp = sum(weight(i, j) * rows[i] * cols[j] for i in range(k) for j in range(k)) / (n * n)
    if disagree_exp == 0:
        return None
    return 1.0 - disagree_obs / disagree_exp


def kappa_ci(a, b, levels, weighted=False, samples=HYPERPARAMETERS.bootstrap_samples, seed=0):
    """95% percentile bootstrap interval of `kappa` over atoms; resamples where κ is undefined are dropped."""
    rng, n, values = random.Random(seed), len(a), []
    for _ in range(samples):
        pick = [rng.randrange(n) for _ in range(n)]
        value = kappa([a[i] for i in pick], [b[i] for i in pick], levels, weighted)
        if value is not None:
            values.append(value)
    if len(values) < samples / 2:
        return None, None
    values.sort()
    return values[int(0.025 * (len(values) - 1))], values[int(math.ceil(0.975 * (len(values) - 1)))]


def judge_level(score):
    return 2 if score >= TAU else (1 if score >= 0.5 else 0)


def load(path):
    rows, missing = [], 0
    with path.open(newline="", encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            if r["label_annotator_1"].strip() == "" or r["label_annotator_2"].strip() == "":
                missing += 1
                continue
            a1, a2 = int(r["label_annotator_1"]), int(r["label_annotator_2"])
            if a1 not in (0, 1, 2) or a2 not in (0, 1, 2):
                raise ValueError(f"{r['sample_id']}: labels must be 0, 1 or 2")
            rows.append({"id": r["sample_id"], "kind": r["kind"], "a1": a1, "a2": a2, "judge": float(r["judge_score"])})
    return rows, missing


def compare(group, rows):
    out = []
    if not rows:
        return out
    n = len(rows)
    a1, a2 = [r["a1"] for r in rows], [r["a2"] for r in rows]
    k, (lo, hi) = kappa(a1, a2, (0, 1, 2)), kappa_ci(a1, a2, (0, 1, 2))
    w, (wlo, whi) = kappa(a1, a2, (0, 1, 2), True), kappa_ci(a1, a2, (0, 1, 2), True)
    out.append({"group": group, "comparison": "a1_vs_a2", "scale": "0/1/2", "n": n,
                "agreement": sum(x == y for x, y in zip(a1, a2)) / n, "kappa": k, "kappa_lo": lo, "kappa_hi": hi,
                "weighted_kappa": w, "weighted_kappa_lo": wlo, "weighted_kappa_hi": whi,
                "spearman": stats.spearman(a1, a2) if len(set(a1)) > 1 and len(set(a2)) > 1 else None})
    b1, b2 = [int(x == 2) for x in a1], [int(x == 2) for x in a2]
    k, (lo, hi) = kappa(b1, b2, (0, 1)), kappa_ci(b1, b2, (0, 1))
    out.append({"group": group, "comparison": "a1_vs_a2", "scale": "faithful_vs_not", "n": n,
                "agreement": sum(x == y for x, y in zip(b1, b2)) / n, "kappa": k, "kappa_lo": lo, "kappa_hi": hi,
                "weighted_kappa": None, "weighted_kappa_lo": None, "weighted_kappa_hi": None, "spearman": None})
    scores = [r["judge"] for r in rows]
    passed, levels = [int(s >= TAU) for s in scores], [judge_level(s) for s in scores]
    for name, labels in (("a1", a1), ("a2", a2)):
        binary = [int(x == 2) for x in labels]
        k, (lo, hi) = kappa(binary, passed, (0, 1)), kappa_ci(binary, passed, (0, 1))
        w, (wlo, whi) = kappa(labels, levels, (0, 1, 2), True), kappa_ci(labels, levels, (0, 1, 2), True)
        out.append({"group": group, "comparison": f"{name}_vs_judge", "scale": f"label2_vs_score>={TAU}", "n": n,
                    "agreement": sum(x == y for x, y in zip(binary, passed)) / n, "kappa": k, "kappa_lo": lo,
                    "kappa_hi": hi, "weighted_kappa": w, "weighted_kappa_lo": wlo, "weighted_kappa_hi": whi,
                    "spearman": stats.spearman(scores, labels) if len(set(labels)) > 1 and len(set(scores)) > 1
                    else None})
    return out


def agreement(rows):
    groups = [("all", rows), ("text (LLM judge)", [r for r in rows if r["kind"] in TEXT_KINDS]),
              ("value (rule judges)", [r for r in rows if r["kind"] in RULE_KINDS])]
    groups += [(f"kind={kind}", [r for r in rows if r["kind"] == kind]) for kind in TEXT_KINDS + RULE_KINDS]
    other = sorted({r["kind"] for r in rows} - set(TEXT_KINDS) - set(RULE_KINDS))
    if other:
        raise ValueError(f"atom kinds with no judge group: {other}")
    return [row for group, members in groups for row in compare(group, members)]


def write_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: "" if r[k] is None else (f"{r[k]:.6g}" if isinstance(r[k], float) else r[k])
                             for k in FIELDS})
    tmp.replace(path)


def counts(rows, key):
    return ", ".join(f"{v}: {sum(r[key] == v for r in rows)}" for v in (2, 1, 0))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sheet", type=Path, default=SHEET)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    rows, missing = load(args.sheet)
    if not rows:
        print(f"No atom has both labels yet ({missing} rows with a label missing); nothing written.")
        return 1
    result = agreement(rows)
    write_csv(result, args.out / "e15_agreement.csv")
    keys = ["group", "comparison", "scale", "n", "agreement", "kappa", "kappa_lo", "kappa_hi", "weighted_kappa",
            "spearman"]
    main_rows = [{k: r[k] for k in keys} for r in result if not r["group"].startswith("kind=")]
    text = ["# E15: annotator and judge agreement on 200 atoms", "",
            f"Atoms with both labels: {len(rows)} (left out with a label missing: {missing}). "
            f"Label counts (2 Faithful, 1 Partial, 0 Unfaithful): annotator 1 {counts(rows, 'a1')}; "
            f"annotator 2 {counts(rows, 'a2')}.", "",
            f"`a1_vs_a2` on 0/1/2: Cohen's κ, linearly weighted κ, Spearman ρ; on `faithful_vs_not`: κ for label 2 "
            f"against 0 or 1. `a<k>_vs_judge`: κ for label 2 against judge score ≥ {TAU}; `weighted_kappa` with the "
            f"judge binned ≥ {TAU} → 2, ≥ 0.5 → 1, else 0; ρ between the judge's score and the label. 95% percentile "
            f"bootstrap intervals over atoms ({HYPERPARAMETERS.bootstrap_samples} resamples, seed 0) for κ; the "
            "weighted κ intervals and the per-kind rows are in e15_agreement.csv. Text atoms are scored by the LLM "
            "judge, value atoms (enum, enum_value, default, optional_property) by the rule judges.", "",
            stats.to_markdown(main_rows), ""]
    (args.out / "e15_agreement.md").write_text("\n".join(text), encoding="utf-8")
    print(f"Wrote {args.out / 'e15_agreement.csv'} and .md ({len(rows)} atoms, {missing} left out)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
