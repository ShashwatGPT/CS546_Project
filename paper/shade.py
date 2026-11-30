"""Light-yellow background under everything that could change if greedy thresholding is swapped for Graph-VGC (ILP):
vgc.pdf -> vgc_shaded.pdf. Line-level shading decided per paragraph, paragraphs assigned to sections in reading order.
Rule (Shashwat, 2026-11-30): yellow is a conservative superset; white only for what is independent of how deletion is
chosen (motivation, related work, datasets, baseline definitions, interlingua/atom definitions, metrics, judges, the
human-label study, connectors, references). Figures/tables inside yellow sections get a yellow frame."""
import re
from pdfminer.high_level import extract_pages
from pdfminer.layout import LAParams, LTTextBox, LTTextLine, LTFigure, LTImage
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, NameObject

FROZEN = ("Title", "Related Work", "Reconstruction Judges", "Connectors", "References", "Ethics Statement", "Atomization",
          "Partitioning into atoms")
KEYWORD = ("Introduction", "Research Questions", "Baselines in detail")
# Setup: dataset and metric definitions stay white; only the lines with clauses that can change are shaded
SETUP = re.compile(r"τ|Sweep|interpolat|GPU|hour|H100|A100|A6000|VGC|verif|threshold|budget|matched|scor|regenerat|rebuild|judge|cach|probe|aggress", re.I)   # paragraph keyword rule
INTRO = re.compile(r"VGC|τ|threshold|aggression|\d+(\.\d+)?\s?%|Contributions|verifier|We propose|regenerat|rebuild|delet", re.I)
KEY = re.compile(r"VGC|τ|threshold|aggress|verif|regenerat|rebuild|score|saving|saved|\d+(\.\d+)?\s?%|accuracy|frontier|probe|kind-aware|budget|vgc", re.I)
HEAD = re.compile(r"^(\d+(\.\d+)?|[A-Z](\.\d+)?)\s+([A-Z][A-Za-z][^\n]{1,80})$")
NAMED = ("Abstract", "Limitations", "Ethics Statement", "References")


def heading(t):
    t = t.strip()
    if t in NAMED:
        return t
    m = HEAD.match(t)
    if m and len(t) < 70 and not re.search(r"\d{2,}|[,;:.]$|%", t[2:]):
        return m.group(4)
    return None


def main():
    src, out = "vgc.pdf", "vgc_shaded.pdf"
    r = PdfReader(src); w = PdfWriter(); w.append(r)
    sec, shaded, white = "Title", 0, {}
    for pi, layout in enumerate(extract_pages(src, laparams=LAParams(line_margin=0.4))):
        W, H = layout.width, layout.height
        lines, figs = [], []
        def walk(o):
            if isinstance(o, LTTextLine):
                lines.append(o)
            elif isinstance(o, (LTFigure, LTImage)):
                if o.width > 40 and o.height > 25:
                    figs.append(o)
            elif hasattr(o, "__iter__") and not isinstance(o, LTFigure):
                for x in o:
                    walk(x)
        walk(layout)
        span = lambda o: o.x0 < W * 0.45 and o.x1 > W * 0.55
        wide = sum(1 for l in lines if span(l)) > 0.5 * max(1, len(lines))   # one-column page
        def key(o):
            if wide: return (0, -o.y1)
            if span(o): return (0 if o.y1 > H / 2 else 3, -o.y1)
            return (1 if o.x0 < W / 2 else 2, -o.y1)
        lines.sort(key=key)
        # paragraphs: a new one starts after a heading, after a vertical gap, or at an indented first line
        paras, cur, prev = [], None, None
        for l in lines:
            t = l.get_text().strip()
            if not t:
                continue
            nm = heading(t)
            colleft = min((x.x0 for x in lines if key(x)[0] == key(l)[0]), default=l.x0)
            new = (nm is not None or cur is None or prev is None or key(prev)[0] != key(l)[0]
                   or prev.y0 - l.y1 > 0.9 * (l.y1 - l.y0) or (l.x0 - colleft > 6 and prev.x0 - colleft < 3))
            if nm is not None:
                paras.append({"sec": nm, "lines": [l], "head": True}); sec = nm; cur = None; prev = l; continue
            if new:
                cur = {"sec": sec, "lines": [], "head": False}; paras.append(cur)
            cur["lines"].append(l); prev = l
        rects = []
        judge = False
        for p in paras:
            t = " ".join(x.get_text().strip() for x in p["lines"])
            s = p["sec"]
            if p["head"]:
                judge = False
            if t.startswith("Is the judge right?"):
                judge = True
            elif t[:30] and not p["head"] and judge and re.match(r"^[A-Z][A-Za-z -]{2,40}[.?] ", t):
                judge = False
            if p["head"]:
                yellow = not any(s.startswith(f) for f in FROZEN) and not any(s.startswith(f) for f in KEYWORD)
                if s.startswith(("Introduction", "Research Questions", "Baselines in detail", "Experimental")):
                    yellow = False
                if s in ("Abstract",):
                    yellow = True
            elif any(s.startswith(f) for f in FROZEN):
                yellow = False
            elif s.startswith("Introduction"):
                yellow = bool(INTRO.search(t))
            elif any(s.startswith(f) for f in KEYWORD):
                yellow = bool(KEY.search(t))
            elif s.startswith("The Approach") and t.startswith("Definition 1"):
                yellow = False
            else:
                yellow = True
            if judge:
                yellow = False
            if s.startswith("Experimental") and not p["head"]:
                if t.startswith("Implementation."):
                    yellow = True   # the scoring procedure: changes entirely
                else:
                    hit = [l for l in p["lines"] if SETUP.search(l.get_text())]
                    white[s] = white.get(s, 0) + 1
                    for l in hit:
                        rects.append((l.x0 - 1.2, l.y0 - 0.8, l.x1 - l.x0 + 2.4, l.y1 - l.y0 + 1.6))
                    continue
            if not yellow:
                white[s] = white.get(s, 0) + 1
                continue
            for l in p["lines"]:
                rects.append((l.x0 - 1.2, l.y0 - 0.8, l.x1 - l.x0 + 2.4, l.y1 - l.y0 + 1.6))
        frames = []
        for f in figs:   # a figure takes the decision of the nearest caption/paragraph below or above it
            near = min(paras, key=lambda p: min(abs(p["lines"][0].y1 - f.y0), abs(p["lines"][-1].y0 - f.y1))
                       + (0 if (span(f) or key(p["lines"][0])[0] == key(f)[0]) else 1e4), default=None)
            if near is None:
                continue
            ys = any(abs(r_[1] - near["lines"][0].y0 + 0.8) < 0.01 for r_ in rects)
            if ys:
                frames.append((f.x0 - 2, f.y0 - 2, f.width + 4, f.height + 4))
        if not rects and not frames:
            continue
        ops = ["q 1 0.957 0.62 rg"] + [f"{x:.2f} {y:.2f} {a:.2f} {b:.2f} re f" for x, y, a, b in rects] + ["Q"]
        border = ["q 0.96 0.78 0.1 RG 1.8 w"] + [f"{x:.2f} {y:.2f} {a:.2f} {b:.2f} re S" for x, y, a, b in frames] + ["Q"]
        under = DecodedStreamObject(); under.set_data("\n".join(ops).encode())
        over = DecodedStreamObject(); over.set_data("\n".join(border).encode())
        pg = w.pages[pi]
        raw = pg.raw_get("/Contents")
        arr = ArrayObject([w._add_object(under)])
        obj = raw.get_object()
        if isinstance(obj, ArrayObject):
            arr += [x for x in obj]
        else:
            arr.append(raw)
        arr.append(w._add_object(over))
        pg[NameObject("/Contents")] = arr
        shaded += len(rects)
        if pi == 0:
            pass
    w.write(out)
    print("shaded lines:", shaded)
    print("white paragraphs by section:", white)


if __name__ == "__main__":
    main()
