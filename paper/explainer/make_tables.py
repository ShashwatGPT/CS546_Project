"""Writes tables.tex for explainer.tex from runs/baselines/summary.csv (no model calls).

Each cell is the mean over the models that have a stored row for that condition: saving (% of schema tokens) and the
mean change in accuracy against `none` (points, the same tasks). `n` is the number of models; a dash means not stored.
Run from anywhere: python3 make_tables.py (the output is written next to this file)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = list(csv.DictReader(open(HERE.parent.parent / "runs/baselines/summary.csv")))
DATASETS = ["metatool", "bfcl", "rotbench", "rotbench_noisy"]
CONDS = [  # (condition, label)
    ("vgc@0.8", r"plain VGC, $\tau$ 0.8"),
    ("vgc_text@0.8", r"text-only VGC, $\tau$ 0.8"),
    ("vgc_kind_a", r"kind-aware A (descriptions 0.5, parameters 0.9)"),
    ("vgc_kind_b", r"kind-aware B (descriptions 0.8, parameters 0.9)"),
    ("vgc_keepstruct@0.8", r"structure kept, $\tau$ 0.8 (enum, value, default)"),
    ("vgc_kind_b_dropopt", r"kind-aware B + every optional property"),
    ("vgc_kind_b_rmopt", r"kind-aware B + optional properties removed"),
    ("vgcs_text@0.29", "budget-matched text-only (matched saving)"),
    ("vgcs_kind_b@0.29", "budget-matched kind-aware (matched saving)"),
    ("inverse@0.8", "lowest-score-first (matched saving)"),
    ("random@0.8_s0", "random deletion, seed 0 (matched saving)"),
    ("first@0.5", "first-$k$, ratio 0.5"),
    ("last@0.5", "last-$k$, ratio 0.5"),
    ("llmlingua2@0.5", "LLMLingua-2, ratio 0.5"),
    ("selective_context@0.5", "Selective-Context, ratio 0.5"),
    ("easytool", "EASYTOOL rewrite"),
    ("easytool_last@0.5", "EASYTOOL rewrite then last-$k$ 0.5"),
    ("no_desc", "no descriptions"),
    ("dense5", "dense retrieval top-5 (no VGC)"),
    ("dense10", "dense retrieval top-10 (no VGC)"),
    ("bm25top5", "BM25 top-5 (no VGC)"),
    ("vgc_greedy@0.8", "iterative re-scoring, $\\tau$ 0.8 (Exp 33)"),
    ("vgc_j70b@0.8", r"70B judge, $\tau$ 0.8"),
    ("vgc_k3@0.8", r"three-sample judge, $\tau$ 0.8"),
    ("vgc_contrast@0.8", r"contrastive check, $\tau$ 0.8 (MetaTool)"),
    ("vgc_ll@0.8", "VGC-CEE rule-only ($\\tau$ 0.8)"),
    ("xfer_vgc@0.8", "transfer from the other family (Exp 20)"),
    ("hist_vgc@0.8", "history-aware (earlier turns uncompressed)"),
    ("opaque_vgc@0.8", "opaque tool names, plain VGC"),
]


def cell(cond, ds):
    rs = [r for r in ROWS if r["dataset"] == ds and r["condition"] == cond]
    if not rs:
        return "--", ""
    n = len(rs)
    saved = 100 * sum(float(r["schema_saved"]) for r in rs) / n
    delta = 100 * sum(float(r["delta_main"]) for r in rs) / n
    return f"{saved:.1f}\\%", f"{delta:+.1f}", n


def main():
    lines = [r"\begin{tabular}{p{0.44\textwidth}rrrrrrrr}\toprule",
             r"& \multicolumn{2}{c}{MetaTool} & \multicolumn{2}{c}{BFCL} & \multicolumn{2}{c}{RoTBench} & \multicolumn{2}{c}{Noisy RoTBench}\\",
             r"Condition & saved & $\Delta$ & saved & $\Delta$ & saved & $\Delta$ & saved & $\Delta$\\\midrule"]
    for cond, label in CONDS:
        cells = []
        ns = []
        for ds in DATASETS:
            s, d, *n = cell(cond, ds)
            if n:
                ns.append(n[0])
                cells += [s, d]
            else:
                cells += ["--", "--"]
        lines.append(label + " & " + " & ".join(cells) + r"\\")
    lines.append(r"\bottomrule\end{tabular}")
    out = "\n".join(lines)
    (HERE / "tables.tex").write_text(out + "\n", encoding="utf-8")
    print("wrote tables.tex with", len(CONDS), "rows")


if __name__ == "__main__":
    main()
