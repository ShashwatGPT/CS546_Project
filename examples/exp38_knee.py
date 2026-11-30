"""Exp 38 (2026-11-30, no model calls): the knee of the accuracy-saving curve, and which parts of a schema are safest
to skip at a given budget.

Reads runs/baselines/summary.csv (every condition, paired against `none`: delta_main, mcnemar_p, schema_saved) and
runs/analysis/exp30_kind_by_tau.csv (what plain VGC has removed, by kind, at each tau).

Per dataset x model, over the schema-compression conditions (retrieval, opaque names, transfer and history arms
excluded, since they change the catalogue, the names or the model, not the schema):
  safe_budget   largest saving whose paired change is >= -1 point and not significantly negative (McNemar p >= .05)
  break_point   smallest saving on the accuracy-saving frontier where the loss exceeds 3 points
  knee          the last frontier point before the marginal cost of extra saving first exceeds 2 points per 10% of
                schema tokens saved (up to it, more saving is nearly free; after it, each further 10% costs more)
Kind cost: for each drop_<kind> ablation, points lost per 10% of schema tokens saved (lower = safer to skip).

Writes runs/analysis/exp38_knee.csv, exp38_knee_by_family.csv (the same budgets within plain VGC and within
kind-aware VGC), exp38_kind_cost.csv and exp38_knee.md.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "analysis"
EXCLUDE = ("bm25", "dense", "opaque", "xfer", "hist_", "random", "inverse", "none")
MODELS = {"qwen2.5_7b-instruct-q8_0": "Qwen 7B", "llama3.1_8b-instruct-q8_0": "Llama 8B",
          "qwen2.5_14b-instruct-q8_0": "Qwen 14B", "qwen2.5_32b-instruct-q8_0": "Qwen 32B",
          "llama3.3_70b-instruct-q4_K_M": "Llama 70B"}
DATASETS = ("bfcl", "metatool", "rotbench", "rotbench_noisy")


def frontier(points):
    """Non-dominated points (higher saving and higher delta are better), sorted by saving."""
    pts = sorted(points, key=lambda p: (p["saved"], -p["delta"]))
    out, best = [], None
    for p in sorted(pts, key=lambda p: (-p["saved"], -p["delta"])):
        if best is None or p["delta"] > best:
            out.append(p)
            best = p["delta"]
    return sorted(out, key=lambda p: p["saved"])


def knee_point(front, slope=2.0):
    """Last frontier point before the marginal cost of more saving first exceeds `slope` points per 10% saved.

    Between consecutive frontier points the marginal cost is (loss increase) / (saving increase) x 10. The knee is
    where that first passes `slope`: up to it, extra saving is nearly free; after it, each extra 10% costs more.
    """
    for a, b in zip(front, front[1:]):
        ds = b["saved"] - a["saved"]
        if ds > 0 and (a["delta"] - b["delta"]) / (100 * ds) * 10 > slope:
            return a
    return front[-1] if front else None


def main():
    rows = list(csv.DictReader(open(ROOT / "runs/baselines/summary.csv")))
    by = defaultdict(list)
    for r in rows:
        if r["model"] not in MODELS or r["dataset"] not in DATASETS:
            continue
        c = r["condition"]
        if c.startswith(EXCLUDE) or not r["delta_main"]:
            continue
        p = float(r["mcnemar_p"]) if r["mcnemar_p"] else 1.0
        by[(r["dataset"], r["model"])].append({"condition": c, "saved": float(r["schema_saved"]),
                                               "delta": 100 * float(r["delta_main"]), "p": p})
    # same budgets restricted to one family of conditions: plain VGC (vgc@tau) and kind-aware VGC (vgc_kind*)
    fam_rows = []
    for (d, m), pts in sorted(by.items()):
        for fam, pred in (("plain", lambda c: c.startswith("vgc@")), ("kind_aware", lambda c: c.startswith("vgc_kind")),
                          ("all", lambda c: True)):
            fp_ = [p for p in pts if p["saved"] > 0 and pred(p["condition"])]
            if not fp_:
                continue
            safe = [p for p in fp_ if p["delta"] >= -1.0 and (p["p"] >= 0.05 or p["delta"] >= 0)]
            sb = max(safe, key=lambda p: p["saved"]) if safe else None
            fr = frontier(fp_ + [{"condition": "none", "saved": 0.0, "delta": 0.0, "p": 1.0}])
            br = next((p for p in fr if p["delta"] < -3.0), None)
            fam_rows.append({"dataset": d, "model": MODELS[m], "family": fam,
                             "safe_budget_saved": round(100 * sb["saved"], 1) if sb else 0.0,
                             "safe_condition": sb["condition"] if sb else "none",
                             "break_saved": round(100 * br["saved"], 1) if br else "",
                             "break_condition": br["condition"] if br else "",
                             "max_saved_tried": round(100 * max(p["saved"] for p in fp_), 1)})
    with open(OUT / "exp38_knee_by_family.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fam_rows[0]))
        w.writeheader(); w.writerows(fam_rows)
    knee_rows = []
    for (d, m), pts in sorted(by.items()):
        pts = [p for p in pts if p["saved"] > 0]
        safe = [p for p in pts if p["delta"] >= -1.0 and (p["p"] >= 0.05 or p["delta"] >= 0)]
        s = max(safe, key=lambda p: p["saved"]) if safe else None
        front = frontier(pts + [{"condition": "none", "saved": 0.0, "delta": 0.0, "p": 1.0}])
        brk = next((p for p in front if p["delta"] < -3.0), None)
        k = knee_point(front)
        knee_rows.append({
            "dataset": d, "model": MODELS[m],
            "safe_budget_saved": round(100 * s["saved"], 1) if s else "", "safe_condition": s["condition"] if s else "",
            "safe_delta": round(s["delta"], 1) if s else "",
            "knee_saved": round(100 * k["saved"], 1) if k else "", "knee_condition": k["condition"] if k else "",
            "knee_delta": round(k["delta"], 1) if k else "",
            "break_saved": round(100 * brk["saved"], 1) if brk else "", "break_condition": brk["condition"] if brk else "",
            "break_delta": round(brk["delta"], 1) if brk else "",
            "frontier": " ".join(f"{p['condition']}({100 * p['saved']:.0f}%,{p['delta']:+.1f})" for p in front)})
    with open(OUT / "exp38_knee.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(knee_rows[0]))
        w.writeheader(); w.writerows(knee_rows)

    cost_rows = []
    for r in rows:
        if r["condition"].startswith("drop_") and r["model"] in MODELS and r["delta_main"]:
            sv = float(r["schema_saved"])
            dl = 100 * float(r["delta_main"])
            cost_rows.append({"dataset": r["dataset"], "model": MODELS[r["model"]], "kind": r["condition"][5:],
                              "saved": round(100 * sv, 1), "delta": round(dl, 1),
                              "points_per_10pct_saved": "",
                              "mcnemar_p": r["mcnemar_p"]})
    for c in cost_rows:   # recompute plainly: points lost per 10 percentage points of schema saved
        c["points_per_10pct_saved"] = round(-c["delta"] / c["saved"] * 10, 2) if c["saved"] > 0 else ""
    with open(OUT / "exp38_kind_cost.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cost_rows[0]))
        w.writeheader(); w.writerows(sorted(cost_rows, key=lambda c: (c["dataset"], c["model"], c["points_per_10pct_saved"])))

    # markdown summary: knee table and kind order (mean over models)
    lines = ["# Exp 38: knee of the accuracy-saving curve, and safe-to-skip order", "",
             "| dataset | model | safe budget (≤1 pt, n.s.) | knee (marginal cost > 2 pts per 10%) | break (>3 pts) |", "|---|---|---|---|---|"]
    for k in knee_rows:
        lines.append(f"| {k['dataset']} | {k['model']} | {k['safe_budget_saved']}% {k['safe_condition']} ({k['safe_delta']:+}) | "
                     f"{k['knee_saved']}% {k['knee_condition']} ({k['knee_delta']}) | {k['break_saved']}% {k['break_condition']} ({k['break_delta']}) |")
    lines += ["", "## Points lost per 10% of schema tokens saved, by kind (mean over models; lower = safer to skip)", ""]
    agg = defaultdict(list)
    for c in cost_rows:
        agg[(c["dataset"], c["kind"])].append((c["points_per_10pct_saved"], c["saved"], c["delta"]))
    for d in DATASETS:
        ks = sorted(((sum(v[0] for v in vs) / len(vs), k, sum(v[1] for v in vs) / len(vs), sum(v[2] for v in vs) / len(vs))
                     for (dd, k), vs in agg.items() if dd == d))
        if ks:
            lines.append(f"- {d}: " + "; ".join(f"{k} {c:+.2f} (saves {s:.1f}%, {dl:+.1f} pts)" for c, k, s, dl in ks))
    (OUT / "exp38_knee.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
