"""Draws the picture-first explainer figures with matplotlib, as vector PDFs in figs/.

One data unit = 1 cm, and each figure is sized to its printed size, so font sizes in
the PDF match the text. Colours are the Okabe-Ito palette. Numbers are the invented
book_flight example from the explainer (illustrative, not run).
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

matplotlib.rcParams["pdf.fonttype"] = 42      # embed TrueType text, keeps it editable
matplotlib.rcParams["font.family"] = "DejaVu Sans"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE, GREEN = "#0072B2", "#E69F00", "#009E73"
RED, SKY, PURPLE = "#D55E00", "#56B4E9", "#CC79A7"
GREY_LIGHT, GREY_MID = "#F2F2F2", "#B3B3B3"
PANEL_BG = "#F7F7F7"
CM = 1 / 2.54


def canvas(w_cm, h_cm, xlim, ylim):
    """Axes that fill the whole figure, one data unit = 1 cm."""
    fig = plt.figure(figsize=(w_cm * CM, h_cm * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), format="pdf")
    plt.close(fig)


# ---------------------------------------------------------------- helper map (step 2)
def helper_map():
    fig, ax = canvas(9.5, 11.9, (-0.6, 8.9), (-6.0, 5.9))

    def circle(xy, r, fc, label, tc="white", size=12):
        ax.add_patch(Circle(xy, r, facecolor=fc, edgecolor="none"))
        ax.text(xy[0], xy[1], label, ha="center", va="center", color=tc,
                fontsize=size, fontweight="bold", linespacing=1.2)

    circle((4, 4), 1.6, BLUE, "Tool\ndescription")
    circle((0.8, 0), 1.1, SKY, "origin", tc="black")
    circle((7.2, 0), 1.1, SKY, "destination", tc="black")
    circle((4, -3), 1.1, GREY_MID, "date", tc="black")

    def arrow(p, q):
        ax.annotate("", xy=q, xytext=p,
                    arrowprops=dict(arrowstyle="-|>,head_length=1.1,head_width=0.5",
                                    color=GREEN, lw=3.2, shrinkA=0, shrinkB=0))

    arrow((3.0, 2.75), (1.48, 0.86))
    arrow((4.99, 2.75), (6.52, 0.86))
    ax.text(1.2, 2.6, "helps a lot", color=GREEN, fontsize=11, fontweight="bold",
            ha="center", va="center")
    ax.text(6.9, 2.6, "helps a bit", color=GREEN, fontsize=11, fontweight="bold",
            ha="center", va="center")
    ax.text(4, -5.2, "The date has no helper arrow and is too risky\nto drop, so it stays.",
            ha="center", va="center", fontsize=11, color="black", linespacing=1.3)
    save(fig, "fig_helpers.pdf")


# ---------------------------------------------------------------- budget bar (step 3)
def budget_bar():
    fig, ax = canvas(15, 1.0, (0, 15), (-0.05, 0.95))
    ax.add_patch(FancyBboxPatch((0, 0), 15, 0.9, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=GREY_LIGHT, edgecolor="none"))
    ax.add_patch(FancyBboxPatch((0, 0), 4.5, 0.9, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=ORANGE, edgecolor="none"))
    ax.text(2.25, 0.45, "30%", ha="center", va="center", fontsize=10, fontweight="bold")
    ax.text(10.5, 0.45, "the rest must stay", ha="center", va="center", fontsize=10,
            fontweight="bold")
    save(fig, "fig_budget_bar.pdf")


# ---------------------------------------------------------------- solver panels (step 3)
def bar(ax, cx, y, colour, text_colour, label):
    ax.add_patch(FancyBboxPatch((cx - 2.3, y - 0.35), 4.6, 0.7,
                                boxstyle="round,pad=0,rounding_size=0.07",
                                facecolor=colour, edgecolor="none"))
    ax.text(cx, y, label, ha="center", va="center", fontsize=10, color=text_colour)


def thrown(ax, cx, y, label):
    ax.add_patch(FancyBboxPatch((cx - 2.3, y - 0.35), 4.6, 0.7,
                                boxstyle="round,pad=0,rounding_size=0.07",
                                facecolor="white", edgecolor="#6E6E6E",
                                linestyle=(0, (3, 2)), linewidth=1.0))
    ax.text(cx, y, label + "\nthrown away", ha="center", va="center", fontsize=9,
            color="#6E6E6E", linespacing=1.05)


def panels():
    fig, ax = canvas(17.0, 7.4, (0, 17.0), (0, 7.4))

    def frame(x0):
        ax.add_patch(FancyBboxPatch((x0, 0), 5.4, 7.4,
                                    boxstyle="round,pad=0,rounding_size=0.2",
                                    facecolor=PANEL_BG, edgecolor="black", linewidth=1.0))

    for x0 in (0, 5.8, 11.6):
        frame(x0)
    cx1, cx2, cx3 = 2.7, 8.5, 14.3

    # Panel 1: start, keep everything
    ax.text(cx1, 7.0, "1. Start: keep all", ha="center", va="center", fontsize=10, fontweight="bold")
    bar(ax, cx1, 6.0, BLUE, "white", "tool description · 14")
    bar(ax, cx1, 5.1, BLUE, "white", "origin · 6")
    bar(ax, cx1, 4.2, BLUE, "white", "destination · 6")
    bar(ax, cx1, 3.3, BLUE, "white", "date · 8")
    bar(ax, cx1, 2.4, ORANGE, "black", "cabin class · 5")
    bar(ax, cx1, 1.5, ORANGE, "black", "seat preference · 7")
    ax.text(cx1, 0.5, "saved 0 of 66", ha="center", va="center", fontsize=10, fontweight="bold")

    # Panel 2: best choice inside the budget (19 tokens)
    ax.text(cx2, 7.0, "2. Best choice", ha="center", va="center", fontsize=10, fontweight="bold")
    bar(ax, cx2, 6.0, BLUE, "white", "tool description · 14")
    thrown(ax, cx2, 5.1, "origin · 6")
    thrown(ax, cx2, 4.2, "destination · 6")
    bar(ax, cx2, 3.3, BLUE, "white", "date · 8")
    bar(ax, cx2, 2.4, ORANGE, "black", "cabin class · 5")
    thrown(ax, cx2, 1.5, "seat preference · 7")
    ax.text(cx2, 0.5, "saved 19 of 66 (29%)", ha="center", va="center", fontsize=10,
            fontweight="bold")

    # Panel 3: bad choice, breaks two arrows, over budget
    ax.text(cx3, 7.0, "3. Bad choice", ha="center", va="center", fontsize=10, fontweight="bold")
    thrown(ax, cx3, 6.0, "tool description · 14")
    thrown(ax, cx3, 5.1, "origin · 6")
    thrown(ax, cx3, 4.2, "destination · 6")
    bar(ax, cx3, 3.3, BLUE, "white", "date · 8")
    bar(ax, cx3, 2.4, ORANGE, "black", "cabin class · 5")
    bar(ax, cx3, 1.5, ORANGE, "black", "seat preference · 7")
    ax.text(cx3, 0.5, "saved 26: over budget,\nbreaks 2 arrows", ha="center", va="center",
            fontsize=10, fontweight="bold", linespacing=1.2)
    # red X marks for the two broken helper arrows, in the gap left of the bars
    for y in (5.1, 4.2):
        ax.text(11.85, y, "X", ha="center", va="center", color=RED, fontsize=14, fontweight="bold")
    save(fig, "fig_panels.pdf")


# ---------------------------------------------------------------- three helper faces (step 4)
def face(colour, name):
    fig, ax = canvas(0.9, 0.9, (-0.45, 0.45), (-0.45, 0.45))
    ax.add_patch(Circle((0, 0), 0.45, facecolor=colour, edgecolor="none"))
    ax.add_patch(Circle((-0.18, 0.12), 0.07, facecolor="white", edgecolor="none"))
    ax.add_patch(Circle((0.18, 0.12), 0.07, facecolor="white", edgecolor="none"))
    x = np.linspace(-0.2, 0.2, 50)
    ax.plot(x, -0.14 - 0.1 * (1 - (x / 0.2) ** 2), color="white", lw=1.2, solid_capstyle="round")
    save(fig, name)

# ---------------------------------------------------------------- pipeline (section 2)
DONE, PLAN = "#DCF0E1", "#787878"   # same as the \\definecolor{done} and {plan} in explainer.tex


def pipeline():
    fig, ax = canvas(15.6, 4.6, (-1.4, 14.2), (-3.7, 0.8))
    W, H = 2.45, 0.95
    FS = 7.5

    def box(x, y, text, fc=DONE, ec="black", tc="black", dashed=False, h=H):
        ax.add_patch(FancyBboxPatch((x - W / 2, y - h / 2), W, h,
                                    boxstyle="round,pad=0,rounding_size=0.1",
                                    facecolor=fc, edgecolor=ec, linewidth=0.9,
                                    linestyle=(0, (3, 2)) if dashed else "-"))
        if text:
            ax.text(x, y, text, ha="center", va="center", fontsize=FS, color=tc, linespacing=1.15)

    def arrow(p, q, dashed=False, color="black"):
        ax.annotate("", xy=q, xytext=p,
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25",
                                    color=color, lw=1.1,
                                    linestyle=(0, (3, 2)) if dashed else "-",
                                    shrinkA=0, shrinkB=0))

    box(0, 0, "Schema\n$\\Sigma_k$")
    box(3.2, 0, "Atoms $\\mathcal{U}_k$\n(JSON walker)")
    box(6.4, 0, "Regenerate $\\hat{u}$\n(model $M$,\nclosed-book)")
    box(9.6, 0, "Judge $J$\n(4B; exact\nfor enums)")
    box(12.8, 0, "Scores $s(u)$\n(cached per tool)")
    box(12.8, -2.4, "Support edges\n$v\\to u$\n(Exp 42a)", fc="white", ec=PLAN, tc=PLAN, dashed=True)
    box(9.6, -2.4, "", h=2.1)
    ax.text(9.6, -1.62, "Solver at", ha="center", va="center", fontsize=FS)
    ax.text(9.6, -1.92, "budget $B$ / $H$", ha="center", va="center", fontsize=FS)
    ax.text(9.6, -2.24, "done: threshold $\\tau$,", ha="center", va="center", fontsize=FS)
    ax.text(9.6, -2.5, "kind-aware", ha="center", va="center", fontsize=FS)
    ax.text(9.6, -2.92, "planned: ILP,", ha="center", va="center", fontsize=FS-0.8, color=PLAN)
    ax.text(9.6, -3.14, "arborescence,", ha="center", va="center", fontsize=FS-0.8, color=PLAN)
    ax.text(9.6, -3.36, "beam", ha="center", va="center", fontsize=FS, color=PLAN)
    box(6.4, -2.4, "Compressed\nschema\n$\\Sigma^{comp}_k$")
    box(3.2, -2.4, "Model $M$\n(tool calls)")
    box(0, -2.4, "Metric\naccuracy,\ntokens saved")

    for x in (0, 3.2, 6.4, 9.6):
        arrow((x + W / 2, 0), (x + 3.2 - W / 2, 0))
    arrow((12.8, -0.475), (12.8, -2.4 + 0.475), dashed=True, color=PLAN)
    arrow((11.4, -0.475), (10.4, -1.35))
    arrow((12.8 - W / 2, -2.4), (9.6 + W / 2, -2.4))
    arrow((9.6 - W / 2, -2.4), (6.4 + W / 2, -2.4))
    arrow((6.4 - W / 2, -2.4), (3.2 + W / 2, -2.4))
    arrow((3.2 - W / 2, -2.4), (0 + W / 2, -2.4))
    save(fig, "fig_pipeline.pdf")


if __name__ == "__main__":
    helper_map()
    budget_bar()
    panels()
    pipeline()
    face(BLUE, "face_blue.pdf")
    face(GREEN, "face_green.pdf")
    face(PURPLE, "face_purple.pdf")
    print("wrote", sorted(os.listdir(OUT)))
