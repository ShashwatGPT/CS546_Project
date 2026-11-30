"""TikZ drawings of the running get_weather example in the interlingua schema, colour-coded by component.

One layout, many states: each atom is kept, deleted (dashed outline, "deleted"), or rewritten (new text, marked).
Writes fig_interlingua.tex (the main-paper figure with legend) and panels/<name>.tex (one per baseline / variant).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
COL = {"contract": "cName", "desc": "cDesc", "sent": "cDescS", "pdesc": "cPdesc", "opt": "cOpt", "enum": "cEnum",
       "val": "cEnumV", "def": "cDef"}
INITIAL = {
    "s1": ("keep", "Current weather for a city."),
    "s2": ("keep", "Returns temperature and conditions."),
    "city": ("keep", "Name of the city"),
    "unit": ("keep", None),
    "enum": ("keep", None),
    "def": ("keep", None),
}
SCORES = {"s1": ".62", "s2": ".93", "city": ".97", "unit": ".55", "enum": ".41", "def": ".88"}


def esc(t):
    return t.replace("_", r"\_")


def box(x0, y0, x1, y1, colour, status, text="", label="", score=None, inner=r"\scriptsize"):
    """A component box. status: keep | del | mod."""
    out = []
    if status == "del":
        out.append(rf"\draw[{colour}!90!black,dashed,line width=0.6pt,fill=white] ({x0},{y0}) rectangle ({x1},{y1});")
        out.append(rf"\node[font=\scriptsize\itshape,text=black!45] at ({(x0 + x1) / 2},{(y0 + y1) / 2}) {{deleted}};")
    else:
        out.append(rf"\draw[{colour}!70!black,line width=0.5pt,fill={colour}] ({x0},{y0}) rectangle ({x1},{y1});")
        if text:
            w = abs(x1 - x0) - 0.15
            out.append(rf"\node[font={inner},text width={w:.2f}cm,align=center] at ({(x0 + x1) / 2},{(y0 + y1) / 2}) {{{text}}};")
        if status == "mod":
            out.append(rf"\node[font=\tiny\bfseries,fill=white,inner sep=0.8pt,anchor=north east] at ({x1},{y0}) {{rewritten}};")
    if label:
        out.append(rf"\node[font=\tiny,anchor=south west,inner sep=0.6pt] at ({x0},{y0}) {{{label}}};")
    if score:
        out.append(rf"\node[font=\tiny,anchor=north east,inner sep=0.8pt,text=black!70] at ({x1},{y1 + 0.28}) {{$s$={score}}};")
    return out


def draw(state, scores=False, note=None):
    S = {k: state.get(k, INITIAL[k]) for k in INITIAL}
    sc = (lambda k: SCORES[k]) if scores else (lambda k: None)
    o = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    # tool (contract) box
    o.append(r"\draw[black!55,line width=0.7pt,rounded corners=2pt] (0,0) rectangle (8,-5.25);")
    o += box(0.15, -0.15, 3.3, -0.6, "cName", "keep", r"\texttt{name: get\_weather}", inner=r"\scriptsize")
    # tool description with two sentences
    desc_deleted = S["s1"][0] == "del" and S["s2"][0] == "del"
    o += box(0.15, -0.95, 7.85, -2.05, "cDesc", "del" if desc_deleted else "keep", "", label="tool description")
    if not desc_deleted:
        o += box(0.3, -1.2, 3.95, -1.9, "cDescS", S["s1"][0], esc(S["s1"][1] or ""), score=sc("s1"))
        o += box(4.05, -1.2, 7.7, -1.9, "cDescS", S["s2"][0], esc(S["s2"][1] or ""), score=sc("s2"))
    # parameters
    o += box(0.15, -2.25, 7.85, -2.6, "cName", "keep", r"\texttt{parameters: type object, required [city]}", inner=r"\tiny")
    o.append(r"\draw[black!45,line width=0.5pt] (0.15,-2.8) rectangle (3.95,-5.1);")
    o += box(0.3, -2.95, 3.8, -3.35, "cName", "keep", r"\texttt{city: string} (required)", inner=r"\tiny")
    o += box(0.3, -3.65, 3.8, -4.95, "cPdesc", S["city"][0], esc(S["city"][1] or ""), label="parameter description", score=sc("city"))
    unit = S["unit"][0]
    if unit == "rm":    # optional property removed entirely (rmopt): key and type go too
        o.append(r"\draw[cOpt!90!black,dashed,line width=0.6pt] (4.05,-2.8) rectangle (7.85,-5.1);")
        o.append(r"\node[font=\scriptsize\itshape,text=black!45,align=center] at (5.95,-3.95) {optional property \texttt{unit}\\removed entirely\\(key, type, enum, default)};")
    elif unit == "del":   # optional property atom deleted: key and type stay, its content goes
        o.append(r"\draw[cOpt!90!black,dashed,line width=0.6pt] (4.05,-2.8) rectangle (7.85,-5.1);")
        o += box(4.2, -2.95, 7.7, -3.35, "cName", "keep", r"\texttt{unit: string} (optional)", inner=r"\tiny")
        o.append(r"\node[font=\scriptsize\itshape,text=black!45,align=center] at (5.95,-4.25) {enum and default\\deleted with the property};")
    else:
        o += box(4.05, -2.8, 7.85, -5.1, "cOpt", "keep", "", label="")
        o.append(r"\node[font=\tiny,anchor=north east,inner sep=0.8pt] at (7.85,-2.8) {optional property};")
        o += box(4.2, -2.95, 7.0, -3.35, "cName", "keep", r"\texttt{unit: string}", inner=r"\tiny")
        o += box(4.2, -3.65, 6.05, -4.95, "cEnum", S["enum"][0], "", label="enum", score=sc("enum"))
        if S["enum"][0] != "del":
            o += box(4.35, -3.95, 5.05, -4.65, "cEnumV", "keep", r"\texttt{c}")
            o += box(5.2, -3.95, 5.9, -4.65, "cEnumV", "keep", r"\texttt{f}")
        o += box(6.2, -3.65, 7.7, -4.95, "cDef", S["def"][0], r"\texttt{c}", label="default", score=sc("def"))
    if note:
        o.append(rf"\node[font=\scriptsize,anchor=north west,text width=7.8cm] at (0.1,-5.35) {{{note}}};")
    o.append(r"\end{tikzpicture}")
    return "\n".join(o)


LEGEND = r"""\begin{tabular}{@{}l l l r@{}}
\toprule
& component & atom kind (deletable?) & atoms\\\midrule
\swatch{cName} & call contract: name, keys, \texttt{type}, \texttt{required} & never an atom & --\\
\swatch{cDesc} & tool description & \texttt{description} (yes) & 7{,}646\\
\swatch{cDescS} & \quad its sentences (inside it) & \texttt{description\_sentence} (yes) & 2{,}726\\
\swatch{cPdesc} & parameter description & \texttt{param\_description} (yes) & 26{,}972\\
\swatch{cPdescS} & \quad its sentences (inside it) & \texttt{param\_description\_sentence} (yes) & 12{,}854\\
\swatch{cOpt} & optional property (holds its enum, default) & \texttt{optional\_property} (key, type kept) & 16{,}954\\
\swatch{cEnum} & enum & \texttt{enum} (yes) & 679\\
\swatch{cEnumV} & \quad its values (inside it) & \texttt{enum\_value} (yes) & 3{,}200\\
\swatch{cDef} & default & \texttt{default} (yes) & 1{,}363\\
\swatchd & other keywords (\texttt{format}, \texttt{maximum}, vendor fields) & passthrough (never) & --\\
\bottomrule
\end{tabular}"""


def main():
    (OUT / "panels").mkdir(exist_ok=True)
    (OUT / "fig_interlingua.tex").write_text(
        "\\begin{figure*}[t]\\centering\\color{addc}\n"
        "\\resizebox{0.62\\textwidth}{!}{" + draw({}, scores=True) + "}\\\\[4pt]\n"
        "{\\footnotesize\\color{black}" + LEGEND + "}\n"
        "\\caption{The interlingua schema, shown on a sample tool. Boxes nest as the schema does: a tool description contains its sentences, an optional property contains its enum and default, an enum contains its values. Colours mark the component kind (legend), and every source format is mapped into this form (Appendix~\\ref{app:connectors}). $s$: illustrative rebuild scores used in Appendices~\\ref{app:baselines}--\\ref{app:variants}. Atoms: counts over the unique tools of all six sources (8{,}074 tools).}\n"
        "\\label{fig:interlingua}\\end{figure*}\n")
    P = {
        # baselines (Appendix F)
        "firstk": ({"s1": ("mod", "Current weather for a city."), "s2": ("del", None), "city": ("mod", "Name of")}, "First-$k$, $r=0.5$: the first half of each description's tokens stays; enum and default untouched."),
        "lastk": ({"s1": ("del", None), "s2": ("mod", "Returns temperature and conditions."), "city": ("mod", "the city")}, "Last-$k$, $r=0.5$: the last half of each description stays."),
        "llmlingua": ({"s1": ("mod", "Current weather city."), "s2": ("mod", "Returns temperature conditions."), "city": ("mod", "Name city")}, "LLMLingua-2, $r=0.5$: a trained classifier keeps the tokens it rates most needed, in order."),
        "selctx": ({"s1": ("mod", "weather city"), "s2": ("mod", "temperature conditions"), "city": ("mod", "city")}, "Selective-Context, $r=0.5$: the most surprising words under GPT-2 stay, in order."),
        "easytool": ({"s1": ("mod", "Get current temperature and conditions for a city."), "s2": ("del", None), "city": ("mod", "City name")}, "EASYTOOL: the target model rewrites each description (it may also add words)."),
        "nodesc": ({"s1": ("del", None), "s2": ("del", None), "city": ("del", None)}, "No descriptions: every description goes; names, keys, types, enum and default stay."),
        "random": ({"s1": ("del", None), "enum": ("del", None), "def": ("del", None)}, "Random deletion (control): atoms drawn at random from VGC's pool until VGC's saving is matched (one seed shown)."),
        "lowest": ({"enum": ("del", None), "s1": ("del", None), "unit": ("del", None)}, "Lowest-score-first (control): the least rebuildable atoms go first (enum .41, optional property .55, first sentence .62)."),
        # variants (Appendix G)
        "vgc": ({"s2": ("del", None), "city": ("del", None), "def": ("del", None)}, "Plain VGC, $\\tau=0.8$: every atom with $s\\ge0.8$ goes (sentence .93, city description .97, default .88)."),
        "vgctext": ({"s2": ("del", None), "city": ("del", None)}, "Text-only VGC, $\\tau=0.8$: only description atoms may go; the default (.88) stays."),
        "kind": ({"s2": ("del", None), "city": ("del", None)}, "Kind-aware VGC: tool descriptions at $\\tau=0.8$, parameter descriptions at 0.9; enums, defaults, optional properties never go."),
        "adapt": ({"s2": ("del", None), "city": ("del", None), "unit": ("rm", None)}, "VGC-Adapt, probe fires (the model invents \\texttt{unit} values): kind-aware VGC plus every optional property removed entirely, key and type too."),
        "budget": ({"city": ("del", None)}, "Budget-matched VGC: atoms go in descending $s$ until a baseline's saving is reached (here after the city description, .97)."),
        "iterative": ({"s2": ("del", None), "city": ("del", None)}, "Iterative re-scoring: after each deletion the rest are re-scored; here the default drops to .74 once the city description is gone, so it stays."),
        "judges": ({"s2": ("del", None), "city": ("del", None)}, "Stronger judge (70B, or mean of 3 samples): scores move, e.g.\\ the default to .79, so it stays at $\\tau=0.8$."),
        "contrast": ({"city": ("del", None)}, "Contrastive check: the second sentence passes $\\tau$ but is kept, because without it the model picks the neighbouring \\texttt{get\\_forecast}."),
        "history": ({}, "History-aware VGC: \\texttt{get\\_weather} was already called in the conversation, so its full schema is sent; other tools get plain VGC."),
        "retrieval": ({}, "Retrieval (MetaTool): the schema is not edited; the whole tool is sent only if it is among the top-$k$ retrieved for the query."),
    }
    for name, (state, note) in P.items():
        (OUT / "panels" / f"{name}.tex").write_text(
            "\\begin{center}\\color{addc}\\resizebox{\\columnwidth}{!}{" + draw(state, note=note) + "}\\end{center}\n")
    print("wrote", len(P), "panels")


if __name__ == "__main__":
    main()
