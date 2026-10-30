"""Plot accuracy against schema tokens saved for every baseline and VGC: runs/baselines/accuracy_vs_savings.png.

Needs matplotlib (the .venv-baselines environment). Rows are models, columns datasets; each method is a line over its
kept ratios, and `none` and `no_desc` are gray reference points. Reads runs/baselines/summary.json.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")  # results root; another setting writes its own (e.g. runs_campuscluster)
MAIN = {"metatool": ("selection", "MetaTool · selection"), "bfcl": ("arguments", "BFCL · arguments (AST)"),
        "rotbench": ("cf", "RoTBench · content filling"),
        "rotbench_noisy": ("cf", "RoTBench noisy · content filling")}
METHODS = {"first": ("first-k tokens", "#2a78d6"), "last": ("last-k tokens", "#eb6834"),
           "llmlingua2": ("LLMLingua-2", "#1baf7a"), "vgc": ("VGC (ours, τ sweep)", "#eda100"),
           "vgc_text": ("VGC, text only (ours)", "#8f5bd6")}
MODELS = {"qwen2.5_7b-instruct-q8_0": "Qwen2.5-7B", "llama3.1_8b-instruct-q8_0": "Llama-3.1-8B"}
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=RUNS / "baselines")
    args = parser.parse_args(argv)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = json.loads((args.runs / "summary.json").read_text())
    # the two main models; E21's larger models do not run every dataset (Qwen 32B has no rotbench_noisy)
    models = [m for m in MODELS if any(r["model"] == m for r in rows)]
    datasets = [d for d in MAIN if any(r["dataset"] == d for r in rows)]
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": MUTED, "text.color": INK})
    fig, axes = plt.subplots(len(models), len(datasets), figsize=(3.6 * len(datasets), 2.9 * len(models)),
                             squeeze=False, facecolor=SURFACE)
    for i, model in enumerate(models):
        for j, dataset in enumerate(datasets):
            ax = axes[i][j]
            ax.set_facecolor(SURFACE)
            metric, title = MAIN[dataset]
            subset = [r for r in rows if r["model"] == model and r["dataset"] == dataset]
            if not subset:
                ax.set_visible(False)
                continue
            ref = {r["method"]: r for r in subset if r["method"] in {"none", "no_desc"}}
            for method, (label, color) in METHODS.items():
                points = sorted([r for r in subset if r["method"] == method], key=lambda r: r["schema_saved"])
                if not points:
                    continue
                if "none" in ref:
                    points = [ref["none"]] + points
                xs = [100 * r["schema_saved"] for r in points]
                ys = [r[metric] for r in points]
                ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=5,
                        markeredgecolor=SURFACE, markeredgewidth=1.5, label=label, zorder=3)
            for method, marker in (("none", "s"), ("no_desc", "D")):
                if method in ref:
                    r = ref[method]
                    ax.errorbar(100 * r["schema_saved"], r[metric], yerr=[[r[metric] - r[f"{metric}_lo"]],
                                [r[f"{metric}_hi"] - r[metric]]], fmt=marker, color=MUTED, markersize=6,
                                elinewidth=1, capsize=2, zorder=4,
                                label="no compression (95% CI)" if method == "none" else "no descriptions (95% CI)")
            ax.grid(color=GRID, linewidth=0.6)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            ax.set_xlim(-3, 100 * max(r["schema_saved"] for r in subset) * 1.35 + 3)
            ax.set_title(f"{MODELS.get(model, model)} · {title}", fontsize=9.5, color=INK, loc="left")
            if j == 0:
                ax.set_ylabel("accuracy")
            if i == len(models) - 1:
                ax.set_xlabel("schema tokens saved (%)")
    legend = {}
    for ax in axes.flat:  # a method can be missing from one panel (vgc_text has no MetaTool runs)
        for handle, label in zip(*ax.get_legend_handles_labels()):
            legend.setdefault(label, handle)
    order = [label for label, _ in METHODS.values()] + ["no compression (95% CI)", "no descriptions (95% CI)"]
    labels = [label for label in order if label in legend]
    handles = [legend[label] for label in labels]
    fig.legend(handles, labels, loc="upper center", ncol=len(labels), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = args.runs / "accuracy_vs_savings.png"
    fig.savefig(out, dpi=160, facecolor=SURFACE, bbox_inches="tight")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
