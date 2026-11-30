"""Pareto plots for the paper, from the same points as AnalysisVGC Fig 2.1 (plots/fig21_data.json, exported from the page).

x = schema tokens retained (%), y = the dataset's accuracy; dashed staircase = Pareto frontier of the plotted points.
Retrieval (changes the catalogue) and the opaque-name probes (a diagnostic) are left out. The x axis starts just below
the leftmost point. Writes plots/pareto_bfcl_all.pdf (main paper, 5 panels) and plots/pareto_<model>_<dataset>.pdf
(appendix, one full-width plot per model x dataset), plus plots/appendix_pareto.tex.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / "plots/fig21_data.json"))
MODELS = [("q7", "Qwen2.5-7B"), ("l8", "Llama-3.1-8B"), ("q14", "Qwen2.5-14B"), ("q32", "Qwen2.5-32B"), ("l70", "Llama-3.3-70B")]
SETS = [("bfcl", "BFCL", "argument accuracy"), ("metatool", "MetaTool", "tool-selection accuracy"),
        ("rotbench", "RoTBench", "content filling"), ("rotbench_noisy", "Noisy RoTBench", "content filling"),
        ("toolqa_A", "ToolQA, 13 tools", "end-to-end success"), ("toolqa_B", "ToolQA, 25 tools", "end-to-end success")]
SKIP = ("Retrieval", "Retrieval + VGC", "Opaque names + VGC", "Opaque names, uncompressed")
HIGHLIGHT = {"VGC-Adapt (Exp 35/36)": ("#c06a1b", "D", 46), "Kind-aware VGC": ("#2e7d4f", "s", 34), "VGC": ("#2f5f9e", "o", 30),
             "EASYTOOL rewrite": ("#7a4fb0", "^", 30), "LLMLingua-2": ("#b0457a", "v", 26)}
LABEL = {"VGC-Adapt (Exp 35/36)": "VGC-Adapt", "none": "uncompressed", "EASYTOOL rewrite": "EASYTOOL"}


def points(key):
    return [p for p in D.get(key, []) if p["m"] not in SKIP]


def draw(ax, pts, title=None, small=False):
    xs = [100 * (1 - p["s"]) for p in pts]
    lo = max(0, min(xs) - 3)
    fams = sorted({p["m"] for p in pts})
    for fam in fams:
        fp = [p for p in pts if p["m"] == fam]
        col, mk, sz = HIGHLIGHT.get(fam, ("#9aa5ab", "o", 14))
        if fam == "none":
            col, mk, sz = ("#14232b", "*", 60)
        ax.scatter([100 * (1 - p["s"]) for p in fp], [p["a"] for p in fp], s=sz if not small else sz * 0.6, c=col, marker=mk,
                   edgecolors="white", linewidths=0.4, zorder=3 if fam in HIGHLIGHT or fam == "none" else 2,
                   label=LABEL.get(fam, fam) if (fam in HIGHLIGHT or fam == "none") else None)
    fr = [p for p in pts if not any(q is not p and q["s"] >= p["s"] and q["a"] >= p["a"] and (q["s"] > p["s"] or q["a"] > p["a"]) for q in pts)]
    fr.sort(key=lambda p: p["s"])
    if len(fr) > 1:
        X, Y = [100 * (1 - fr[0]["s"])], [fr[0]["a"]]
        for p in fr[1:]:
            X += [100 * (1 - p["s"]), 100 * (1 - p["s"])]
            Y += [Y[-1], p["a"]]
        ax.plot(X, Y, ls="--", lw=0.9, c="#14232b", alpha=0.6, zorder=1)
    ax.set_xlim(lo, 101)
    ax.grid(alpha=0.25, lw=0.5)
    ax.tick_params(labelsize=6 if small else 7.5)
    ax.scatter([], [], s=14, c="#9aa5ab", label="other baselines and VGC variants")
    if title:
        ax.set_title(title, fontsize=7 if small else 8.5)


def main():
    out = HERE / "plots"
    # main paper: BFCL, all five models
    fig, axes = plt.subplots(1, 5, figsize=(7.0, 1.75), sharey=False)
    for ax, (k, name) in zip(axes, MODELS):
        draw(ax, points(f"{k}|bfcl"), name, small=True)
        ax.set_xlabel("tokens retained (%)", fontsize=6)
    axes[0].set_ylabel("argument accuracy", fontsize=6.5)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=7, fontsize=6, frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(out / "pareto_bfcl_all.pdf", bbox_inches="tight")
    plt.close(fig)
    # appendix: one full-width plot per model x dataset
    tex = []
    for ds, dname, metric in SETS:
        for k, name in MODELS:
            pts = points(f"{k}|{ds}")
            if not pts:
                continue
            fig, ax = plt.subplots(figsize=(3.1, 2.5))
            draw(ax, pts, f"{dname} · {name}")
            ax.set_xlabel("schema tokens retained (%)", fontsize=7.5)
            ax.set_ylabel(metric, fontsize=7.5)
            ax.legend(fontsize=5.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.33), ncol=3)
            fig.tight_layout()
            fn = f"pareto_{k}_{ds}.pdf"
            fig.savefig(out / fn, bbox_inches="tight")
            plt.close(fig)
            tex.append(f"\\begin{{figure}}[H]\\centering\\includegraphics[width=\\columnwidth]{{plots/{fn}}}"
                       f"\\caption{{{dname}, {name}: {metric} against schema tokens retained. Grey: baselines and other VGC variants; "
                       f"dashed: Pareto frontier of the points shown.}}\\label{{fig:pareto-{k}-{ds}}}\\end{{figure}}")
    (out / "appendix_pareto.tex").write_text("\n".join(tex) + "\n")
    print("wrote", len(tex), "appendix plots")


if __name__ == "__main__":
    main()
