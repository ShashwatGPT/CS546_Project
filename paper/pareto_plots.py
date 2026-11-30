"""Pareto plots for the paper, from the same points as AnalysisVGC Fig 2.1 (plots/fig21_data.json, exported from the page).

x = schema tokens retained (%), y = the dataset's main metric. Marker shape = family (filled circles: VGC variants;
hollow squares: baselines); colour = method, one colour per method in every plot (palette checked for distance under
normal vision and simulated deuteranopia/protanopia/tritanopia: every same-shape pair >= 15 OKLab units for normal vision).
VGC-Adapt (ours, best) is highlighted with a thick line, a large marker and a labelled callout. Dashed staircase and
ringed points: the Pareto frontier over ALL plotted points including uncompressed (verified in frontier()).
Retrieval (changes the catalogue) and the opaque-name probes (a diagnostic) are left out; VGC-Adapt is the label-free
probe's choice (one point per panel).
Writes plots/pareto_bfcl_all.pdf (main paper: BFCL, 5 panels, one per text column, common legend in the 6th cell) and
plots/pareto_<model>_<dataset>.pdf + plots/appendix_pareto.tex (appendix: one full-width, more detailed plot per
model x dataset, with operating-point labels and a takeaway in each caption).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter, MaxNLocator

HERE = Path(__file__).resolve().parent
D = json.load(open(HERE / "plots/fig21_data.json"))
MODELS = [("q7", "Qwen2.5-7B"), ("l8", "Llama-3.1-8B"), ("q14", "Qwen2.5-14B"), ("q32", "Qwen2.5-32B"), ("l70", "Llama-3.3-70B")]
SETS = [("bfcl", "BFCL", "argument accuracy"), ("metatool", "MetaTool", "tool-selection accuracy"),
        ("rotbench", "RoTBench", "content filling"), ("rotbench_noisy", "Noisy RoTBench", "content filling"),
        ("toolqa_A", "ToolQA, 13 tools", "end-to-end success"), ("toolqa_B", "ToolQA, 25 tools", "end-to-end success")]
SKIP = ("Retrieval", "Retrieval + VGC", "Opaque names + VGC", "Opaque names, uncompressed")
# (data name, legend label, colour, group)   group: vgc = filled circle, best = VGC-Adapt, base = hollow square
SERIES = [("VGC", "VGC", "#257de0", "vgc"), ("VGC text-only", "VGC text-only", "#84b9f3", "vgc"),
          ("Kind-aware VGC", "Kind-aware VGC", "#00b894", "vgc"), ("Greedy VGC (Exp 33)", "Iterative VGC", "#0e3d7e", "vgc"),
          ("VGC-Adapt (Exp 35/36)", "VGC-Adapt (ours, best)", "#f47230", "best"),
          ("Random deletion", "Random deletion", "#008a17", "base"), ("Lowest-score-first", "Lowest-score-first", "#333333", "base"),
          ("First-k", "First-k", "#7570b3", "base"), ("Last-k", "Last-k", "#b10f6f", "base"),
          ("LLMLingua-2", "LLMLingua-2", "#ee7fac", "base"), ("Selective-Context", "Selective-Context", "#ec4647", "base"),
          ("EASYTOOL rewrite", "EASYTOOL", "#f2a600", "base"), ("No descriptions", "No descriptions", "#01665e", "base")]
STYLE = {f: (lab, col, grp) for f, lab, col, grp in SERIES}
GREY = "#9c9c9c"


def x_of(p):
    return 100 * (1 - p["s"])


def points(key, detailed=False):
    pts = [p for p in D.get(key, []) if p["m"] not in SKIP and p.get("c") != "adapt_labelled"]
    if not detailed:   # main figure: the named methods only
        pts = [p for p in pts if p["m"] in STYLE or p["m"] == "none"]
    return pts


def frontier(pts):
    """Upper-left Pareto set over all points: p is on it iff no other point has accuracy >= p's with tokens retained <=
    p's (strictly better in one). Sorted from the uncompressed side; checked below."""
    dom = lambda q, p: x_of(q) <= x_of(p) and q["a"] >= p["a"] and (x_of(q) < x_of(p) or q["a"] > p["a"])
    fr = sorted([p for p in pts if not any(q is not p and dom(q, p) for q in pts)], key=lambda p: -x_of(p))
    for i, p in enumerate(fr):
        assert not any(dom(q, p) for q in pts)
        assert i == 0 or (x_of(p) <= x_of(fr[i - 1]) and p["a"] < fr[i - 1]["a"])
    return fr


def op_label(p):
    c = p.get("c", "")
    if "@" in c:
        return c.split("@")[1].split()[0]
    return {"no_desc": "", "easytool": ""}.get(c, "")


def draw(ax, pts, title=None, fs=7, labels=False, callout=True):
    xs = [x_of(p) for p in pts]
    lo = max(0, min(xs) - 3)
    for p in pts:   # unnamed variants/baselines (appendix only): small grey
        if p["m"] in STYLE or p["m"] == "none":
            continue
        ax.scatter([x_of(p)], [p["a"]], s=8, marker="o" if "VGC" in p["m"] or "judge" in p["m"] or "keepstruct" in p["m"] else "s",
                   c=GREY, alpha=0.5, linewidths=0, zorder=1)
    fr = frontier(pts)
    X, Y = [101.0, x_of(fr[0])], [fr[0]["a"], fr[0]["a"]]
    for p in fr[1:]:
        X += [x_of(p), x_of(p)]
        Y += [Y[-1], p["a"]]
    ax.plot(X, Y, ls=(0, (3, 2)), lw=0.9, c="#191919", alpha=0.6, zorder=2)
    ax.scatter([x_of(p) for p in fr], [p["a"] for p in fr], s=58, facecolors="none", edgecolors="#191919", linewidths=0.8, zorder=8)
    adapt = None
    for fam, lab, col, grp in SERIES:
        fp = sorted([p for p in pts if p["m"] == fam], key=x_of)
        if not fp:
            continue
        X, Y = [x_of(p) for p in fp], [p["a"] for p in fp]
        if grp == "best":
            ax.plot(X, Y, c=col, lw=2.2, zorder=5)
            ax.scatter(X, Y, s=70, marker="o", c=col, edgecolors="black", linewidths=1.0, zorder=9)
            adapt = fp[0]
        elif grp == "vgc":
            ax.plot(X, Y, c=col, lw=1.0, zorder=3)
            ax.scatter(X, Y, s=22, marker="o", c=col, edgecolors="white", linewidths=0.5, zorder=4)
        else:
            ax.plot(X, Y, c=col, lw=0.8, ls=(0, (1, 1.2)), zorder=3)
            ax.scatter(X, Y, s=22, marker="s", c="white", edgecolors=col, linewidths=1.2, zorder=4)
        if labels:
            for p in fp:
                t = op_label(p)
                if t:
                    ax.annotate(t, (x_of(p), p["a"]), xytext=(2.5, 2.5), textcoords="offset points", fontsize=5, color=col, zorder=10)
    nn = [p for p in pts if p["m"] == "none"]
    ax.scatter([x_of(p) for p in nn], [p["a"] for p in nn], s=90, marker="*", c="#191919", edgecolors="white", linewidths=0.6, zorder=9)
    ax.set_xlim(lo, 102)
    key = [p["a"] for p in pts if p["m"] in STYLE or p["m"] == "none"] + [p["a"] for p in fr]
    y0, y1 = min(key), max(key)
    pad = max(0.008, 0.1 * (y1 - y0))
    ax.set_ylim(y0 - pad, y1 + pad)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax.yaxis.set_major_locator(MaxNLocator(4))
    if adapt is not None and callout:   # callout: label in the lower part of the panel, leader line to the point
        # place the label where it covers no plotted point: try a grid of positions (axes fraction), prefer near the point
        yl = ax.get_ylim()
        P = [((x_of(p) - lo) / (102 - lo), (p["a"] - yl[0]) / (yl[1] - yl[0])) for p in pts]
        xa, ya = (x_of(adapt) - lo) / (102 - lo), (adapt["a"] - yl[0]) / (yl[1] - yl[0])
        w, h = (0.30 if fs < 8 else 0.2), 0.13
        best = None
        for tx in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
            for ty in (0.05, 0.2, 0.35, 0.5, 0.65):
                n = sum(tx - 0.05 <= px <= tx + w + 0.05 and ty - 0.06 <= py <= ty + h + 0.06 for px, py in P)
                d = ((tx + w / 2 - xa) ** 2 + (ty + h / 2 - ya) ** 2) ** 0.5
                if d < 0.12:
                    continue
                cand = (n, d)
                if best is None or cand < best[0]:
                    best = (cand, tx, ty)
        _, tx, ty = best
        ax.annotate("VGC-Adapt (ours)", xy=(x_of(adapt), adapt["a"]), xytext=(tx, ty), textcoords="axes fraction",
                    fontsize=fs, fontweight="bold", color="#b8501a", zorder=11,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#f47230", lw=0.8),
                    arrowprops=dict(arrowstyle="-|>", color="#b8501a", lw=0.9, shrinkB=5))
    ax.grid(alpha=0.25, lw=0.5)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=fs)
    if title:
        ax.set_title(title, fontsize=fs + 1, fontweight="bold")
    return fr, adapt


def legend_handles(present=None, detailed=False):
    H = []
    for fam, lab, col, grp in SERIES:
        if present is not None and fam not in present:
            continue
        if grp == "best":
            H.append(Line2D([], [], c=col, lw=2.2, marker="o", ms=7, mfc=col, mec="black", label=lab))
        elif grp == "vgc":
            H.append(Line2D([], [], c=col, lw=1.0, marker="o", ms=5, mfc=col, mec="white", label=lab))
        else:
            H.append(Line2D([], [], c=col, lw=0.8, ls=(0, (1, 1.2)), marker="s", ms=5, mfc="white", mec=col, mew=1.2, label=lab))
    if detailed:
        H.append(Line2D([], [], ls="none", marker="o", ms=4, mfc=GREY, mec=GREY, alpha=0.6, label="other VGC variants / baselines"))
    H.append(Line2D([], [], ls="none", marker="*", ms=9, mfc="#191919", mec="white", label="uncompressed"))
    H.append(Line2D([], [], c="#191919", lw=0.9, ls=(0, (3, 2)), alpha=0.6, marker="o", ms=7, mfc="none", mec="#191919",
                    label="Pareto frontier (ringed)"))
    return H


def style_legend(leg):
    for t in leg.get_texts():
        if t.get_text().startswith("VGC-Adapt"):
            t.set_fontweight("bold")


NAME = {"VGC-CEE (rule-only)": "rule-only VGC", "VGC-CEE (behavioural)": "behaviour-gated VGC", "keepstruct": "VGC with structure kept",
        "Kind ablation": "kind ablation", "Three-sample judge": "VGC with a three-sample judge", "70B judge": "VGC with the 70B judge",
        "Transferred VGC": "transferred VGC", "Verifier-guided compression (Exp 34)": "verifier-guided LLMLingua-2",
        "History-aware VGC": "history-aware VGC", "Contrastive verifier": "contrastive verifier", "none": "uncompressed"}


TAU = "$\\tau$"


def pname(p):
    if p["m"] in STYLE:
        n = STYLE[p["m"]][0].replace(" (ours, best)", "")
        n = n[0].lower() + n[1:] if n.startswith(("Random", "Lowest", "No ", "Kind", "Iterative")) else n
    else:
        n = NAME.get(p["m"], p["m"])
    t = op_label(p)
    if t and p["m"] in STYLE:
        kind = TAU if ("VGC" in p["m"] or "Greedy" in p["m"]) else "ratio"
        n += f" ({kind} {t})"
    return n


def takeaway(pts, fr, adapt, metric):
    none = next(p for p in pts if p["m"] == "none")
    on = [p for p in fr if p["m"] != "none"]
    if len(on) > 4:   # the most informative: both ends of the frontier and two points in between
        idx = sorted({0, len(on) // 3, (2 * len(on)) // 3, len(on) - 1})
        on = [on[i] for i in idx]
    pts_txt = [f"{pname(p)} at {100 * p['s']:.0f}\\% saved ({p['a']:.3f})" for p in on]
    s = f"Uncompressed: {none['a']:.3f}. "
    if pts_txt:
        s += "The frontier runs through " + (", ".join(pts_txt[:-1]) + " and " + pts_txt[-1] if len(pts_txt) > 1 else pts_txt[0]) + ". "
    safe = [p for p in pts if p["m"] != "none" and p["a"] >= none["a"] - 0.01]
    if safe:
        best = max(safe, key=lambda p: p["s"])
        s += f"The largest saving within 1 point of uncompressed is {pname(best)} at {100 * best['s']:.0f}\\%. "
    if adapt is not None:
        d = 100 * (adapt["a"] - none["a"])
        s += f"VGC-Adapt saves {100 * adapt['s']:.0f}\\% at {d:+.1f} points".replace("at -", "at $-$") + (", on the frontier." if adapt in fr else ".")
    return s


def main():
    out = HERE / "plots"
    # main paper: BFCL, 5 panels, 2 per row (one per text column), common legend in the sixth cell
    fig, axes = plt.subplots(3, 2, figsize=(7.0, 5.0))
    flat = axes.ravel()
    for i, (ax, (k, name)) in enumerate(zip(flat, MODELS)):
        draw(ax, points(f"{k}|bfcl"), name, fs=7.5)
        if i >= 3:
            ax.set_xlabel("schema tokens retained (%)", fontsize=7.5)
        if i % 2 == 0:
            ax.set_ylabel("argument accuracy", fontsize=7.5)
    flat[5].axis("off")
    hs = legend_handles()
    leg = flat[5].legend(handles=hs, loc="center", fontsize=7, frameon=False, ncol=2, handlelength=2.2, columnspacing=1.0,
                         title="filled circles: VGC variants   hollow squares: baselines", title_fontsize=7)
    style_legend(leg)
    fig.tight_layout(h_pad=1.2, w_pad=2.0)
    fig.savefig(out / "pareto_bfcl_all.pdf", bbox_inches="tight")
    plt.close(fig)
    # appendix: one detailed full-width plot per model x dataset
    tex = []
    for ds, dname, metric in SETS:
        for k, name in MODELS:
            pts = points(f"{k}|{ds}", detailed=True)
            if not pts:
                continue
            fig, ax = plt.subplots(figsize=(7.0, 2.3))
            fr, adapt = draw(ax, pts, f"{dname} · {name}", fs=8, labels=True)
            ax.set_xlabel("schema tokens retained (%)", fontsize=8.5)
            ax.set_ylabel(metric, fontsize=8.5)
            hs = legend_handles({p["m"] for p in pts}, detailed=True)
            fig.tight_layout(rect=(0, 0.22, 1, 1))
            leg = fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 0.0), fontsize=6.8, frameon=False,
                             ncol=min(7, len(hs)), handlelength=1.8, columnspacing=0.8)
            style_legend(leg)
            fn = f"pareto_{k}_{ds}.pdf"
            fig.savefig(out / fn, bbox_inches="tight")
            plt.close(fig)
            tex.append(f"\\begin{{figure}}[H]\\centering\\includegraphics[width=\\textwidth]{{plots/{fn}}}"
                       f"\\caption{{{dname}, {name}: {metric} against schema tokens retained; numbers next to points are the operating "
                       f"point ($\\tau$ or ratio). {takeaway(pts, fr, adapt, metric)}}}\\label{{fig:pareto-{k}-{ds}}}\\end{{figure}}")
    blocks = ["\n".join(tex[i:i + 3]) + "\n\\clearpage" for i in range(0, len(tex), 3)]   # three plots per page
    (out / "appendix_pareto.tex").write_text("\n".join(blocks) + "\n")
    print("wrote", len(tex), "appendix plots")


if __name__ == "__main__":
    main()
