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
# Shown in colour, in the fixed order of the validated categorical palette (dataviz reference palette, light mode).
# VGC variants: filled markers (circle family); baselines: hollow squares. The best method (VGC-Adapt) is highlighted.
SERIES = [("VGC", "VGC", "#257de0", "vgc"), ("VGC-Adapt (Exp 35/36)", "VGC-Adapt (ours, best)", "#f47230", "best"),
          ("Kind-aware VGC", "Kind-aware VGC", "#00b894", "vgc"), ("EASYTOOL rewrite", "EASYTOOL", "#f2a600", "base"),
          ("LLMLingua-2", "LLMLingua-2", "#ee7fac", "base"), ("Random deletion", "Random deletion", "#008a17", "base"),
          ("VGC text-only", "VGC text-only", "#6a4ce2", "vgc"), ("Selective-Context", "Selective-Context", "#ec4647", "base")]
STYLE = {f: (lab, col, grp) for f, lab, col, grp in SERIES}
VGC_OTHER = ("Greedy VGC", "Kind ablation", "70B judge", "Three-sample judge", "Transferred VGC", "VGC-CEE", "Verifier-guided",
             "keepstruct")
GREY = "#9c9c9c"


def is_vgc(fam):
    return fam.startswith(VGC_OTHER)


def points(key):
    return [p for p in D.get(key, []) if p["m"] not in SKIP]


def x_of(p):
    return 100 * (1 - p["s"])


def draw(ax, pts, title=None, fs=7):
    xs = [x_of(p) for p in pts]
    lo = max(0, min(xs) - 3)
    for fam in sorted({p["m"] for p in pts}):          # grey context first
        if fam in STYLE or fam == "none":
            continue
        fp = [p for p in pts if p["m"] == fam]
        v = is_vgc(fam)
        ax.scatter([x_of(p) for p in fp], [p["a"] for p in fp], s=9, marker="o" if v else "s",
                   c=GREY if v else "none", edgecolors=GREY, linewidths=0.6, alpha=0.55, zorder=1)
    fr = [p for p in pts if not any(q is not p and q["s"] >= p["s"] and q["a"] >= p["a"] and (q["s"] > p["s"] or q["a"] > p["a"]) for q in pts)]
    fr.sort(key=lambda p: p["s"])
    if len(fr) > 1:
        X, Y = [x_of(fr[0])], [fr[0]["a"]]
        for p in fr[1:]:
            X += [x_of(p), x_of(p)]
            Y += [Y[-1], p["a"]]
        ax.plot(X, Y, ls=(0, (3, 2)), lw=0.8, c="#191919", alpha=0.55, zorder=2)
    for fam, lab, col, grp in SERIES:
        fp = sorted([p for p in pts if p["m"] == fam], key=x_of)
        if not fp:
            continue
        X, Y = [x_of(p) for p in fp], [p["a"] for p in fp]
        if grp == "best":
            ax.plot(X, Y, c=col, lw=2.2, zorder=5, solid_capstyle="round")
            ax.scatter(X, Y, s=70, marker="D", c=col, edgecolors="white", linewidths=1.0, zorder=6)
        elif grp == "vgc":
            ax.plot(X, Y, c=col, lw=1.0, zorder=3)
            ax.scatter(X, Y, s=24, marker="o", c=col, edgecolors="white", linewidths=0.6, zorder=4)
        else:
            ax.plot(X, Y, c=col, lw=0.9, ls=(0, (1, 1.2)), zorder=3)
            ax.scatter(X, Y, s=24, marker="s", c="white", edgecolors=col, linewidths=1.2, zorder=4)
    nn = [p for p in pts if p["m"] == "none"]
    ax.scatter([x_of(p) for p in nn], [p["a"] for p in nn], s=90, marker="*", c="#191919", edgecolors="white", linewidths=0.6, zorder=7)
    ax.set_xlim(lo, 101.5)
    # y range from the coloured series and the uncompressed point; a grey outlier far below is clipped (marked by a tick)
    key = [p["a"] for p in pts if p["m"] in STYLE or p["m"] == "none"]
    if key:
        y0, y1 = min(key), max(key)
        pad = max(0.01, 0.08 * (y1 - y0))
        ax.set_ylim(y0 - pad, y1 + pad)
        low = [p for p in pts if p["a"] < y0 - pad]
        if low:
            ax.scatter([x_of(p) for p in low], [y0 - pad] * len(low), marker="v", s=12, c=GREY, clip_on=False, zorder=1)
    ax.grid(alpha=0.25, lw=0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=fs)
    if title:
        ax.set_title(title, fontsize=fs + 1, fontweight="bold")


def legend_handles(present=None):
    from matplotlib.lines import Line2D
    H = []
    for fam, lab, col, grp in SERIES:
        if present is not None and fam not in present:
            continue
        if grp == "best":
            H.append(Line2D([], [], c=col, lw=2.2, marker="D", ms=7, mfc=col, mec="white", label=lab))
        elif grp == "vgc":
            H.append(Line2D([], [], c=col, lw=1.0, marker="o", ms=5, mfc=col, mec="white", label=lab))
        else:
            H.append(Line2D([], [], c=col, lw=0.9, ls=(0, (1, 1.2)), marker="s", ms=5, mfc="white", mec=col, mew=1.2, label=lab))
    H.append(Line2D([], [], ls="none", marker="o", ms=4, mfc=GREY, mec=GREY, alpha=0.6, label="other VGC variants"))
    H.append(Line2D([], [], ls="none", marker="s", ms=4, mfc="none", mec=GREY, alpha=0.6, label="other baselines"))
    H.append(Line2D([], [], ls="none", marker="*", ms=9, mfc="#191919", mec="white", label="uncompressed"))
    H.append(Line2D([], [], c="#191919", lw=0.8, ls=(0, (3, 2)), alpha=0.55, label="Pareto frontier"))
    return H


def style_legend(leg):
    for t in leg.get_texts():
        if t.get_text().startswith("VGC-Adapt"):
            t.set_fontweight("bold")


def main():
    out = HERE / "plots"
    # main paper: BFCL, five models
    # 3 columns x 2 rows: one plot per cell, the sixth cell holds the shared legend (fits the 8-page limit)
    fig, axes = plt.subplots(2, 3, figsize=(7.0, 2.8))
    flat = axes.ravel()
    for i, (ax, (k, name)) in enumerate(zip(flat, MODELS)):
        draw(ax, points(f"{k}|bfcl"), name)
        if i >= 2:
            ax.set_xlabel("schema tokens retained (%)", fontsize=7.5)
        if i % 3 == 0:
            ax.set_ylabel("argument accuracy", fontsize=7.5)
    flat[5].axis("off")
    leg = flat[5].legend(handles=legend_handles(), loc="center", fontsize=7, frameon=False, ncol=1, handlelength=2.2, labelspacing=0.35,
                         title="filled circles: VGC variants\nhollow squares: baselines", title_fontsize=7.5)
    style_legend(leg)
    fig.tight_layout(h_pad=1.0, w_pad=1.5)
    fig.savefig(out / "pareto_bfcl_all.pdf", bbox_inches="tight")
    plt.close(fig)
    # appendix: one plot per row, full page width
    tex = []
    for ds, dname, metric in SETS:
        for k, name in MODELS:
            pts = points(f"{k}|{ds}")
            if not pts:
                continue
            fig, ax = plt.subplots(figsize=(7.0, 2.9))
            draw(ax, pts, f"{dname} · {name}", fs=8)
            ax.set_xlabel("schema tokens retained (%)", fontsize=8.5)
            ax.set_ylabel(metric, fontsize=8.5)
            leg = ax.legend(handles=legend_handles({p["m"] for p in pts}), fontsize=7.5, frameon=False, loc="center left",
                            bbox_to_anchor=(1.01, 0.5))
            style_legend(leg)
            fig.tight_layout()
            fn = f"pareto_{k}_{ds}.pdf"
            fig.savefig(out / fn, bbox_inches="tight")
            plt.close(fig)
            tex.append(f"\\begin{{figure}}[H]\\centering\\includegraphics[width=\\textwidth]{{plots/{fn}}}"
                       f"\\caption{{{dname}, {name}: {metric} against schema tokens retained. Filled circles: VGC variants; hollow squares: "
                       f"baselines; orange diamonds: VGC-Adapt (ours, best); grey: other variants and baselines; dashed: Pareto frontier of the points shown; grey points below the axis are drawn as triangles on it.}}"
                       f"\\label{{fig:pareto-{k}-{ds}}}\\end{{figure}}")
    (out / "appendix_pareto.tex").write_text("\n".join(tex) + "\n")
    print("wrote", len(tex), "appendix plots")


if __name__ == "__main__":
    main()
