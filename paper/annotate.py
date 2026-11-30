"""Add highlight annotations with comments to vgc.pdf -> vgc_annotated.pdf, and write notes.json for the annotator page.
Each entry: (kind, page or None, quote, comment). kind: dilek (purple), add (light green), del (light red).
The quote is matched on the page's characters with whitespace and hyphens removed (pdfminer char boxes)."""
import json, re, sys, unicodedata
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar, LTTextContainer, LTTextLine
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject, NumberObject,
                           TextStringObject)

DILEK = "Dilek Hakkani-Tür"
C = [
 ("dilek", 1, "each schema component is hidden, the model regenerates it from the rest of the schema, and a judge scores the reconstruction.",
  "Dilek: This description is very vague. What is the order they are regenerated?\n\nResolution: Rewrote the sentence (struck text replaced by the green text after it). Atoms are not regenerated in sequence: each atom is hidden on its own with every other atom present, so the order does not matter, and the scores are computed once per model (Section 4, Algorithm 1)."),
 ("dilek", 1, "A component is deleted when",
  "Dilek: component of what? description? how do you define a component?\n\nResolution: The abstract now names the unit, an atom: a description sentence, a whole description, a parameter description, an enum or one enum value, a default, or an optional property. Tool names, property keys, types and required flags are never candidates (Appendix B.1)."),
 ("dilek", 1, "its score",
  "Dilek: and what is its score?\n\nResolution: The score is the judge's 0-1 fidelity of the regenerated atom against the original: exact match for enums and defaults, an LLM judge (Qwen3.5-4B) for text. Stated in the abstract; Appendix C."),
 ("dilek", None, "We measure the reconstruction fidelity of each schema component by hiding it",
  "Dilek: Shouldn't the approach be iterative? I mean, maybe u1 and u2 are redundant and the model may not be able to recover either one of them if the other is removed. So, what about removing u2 first as it has the highest score, then re-computing scores for all of u1, u3, u4, (without u2) and removing the next one with the highest score? This is still a greed approach, but it should avoid the elimination of too much info.\n\nResolution: Implemented and run (Exp 33, BFCL, Qwen2.5-7B and Llama-3.1-8B, 753 tools). The iterative rule deletes slightly more than the independent one (Qwen: 24.1% vs 21.5% of tokens at tau 0.8) and is not more accurate: no difference at tau 0.95-0.7 (Holm p >= .44), 5.0-5.8 points worse at 0.5. Reported in the caption, Section 6.8 and Appendix B.2."),
 ("dilek", None, "prediction of safe compressibility unexplored",
  "Dilek: Has anyone worked on optimizing the tool descriptions for performance?\n\nResolution: Yes; the paragraph now cites them (green): EASYTOOL, DRAFT, DocsChisel, Lee et al. (2026), Guo et al. (2026), and the MCP description-quality studies. They rewrite documentation and judge by end-task accuracy; none asks what a given model can already recover. EASYTOOL is also a baseline in our experiments."),
 ("dilek", None, "requiring no extra model calls.",
  "Dilek: There is one assumption: the model can perform similarly if it passes this recovery test. But it is not guaranteed. I think it would help to mention this, and maybe we can also test this assumption.\n\nResolution: Stated as an explicit Assumption paragraph (green, below) and tested: every compressed schema is scored on task accuracy; against random and lowest-score-first deletion at the same saving (Section 6.2, Table 3: VGC beats random by 4.0-8.5 points on 7B/8B BFCL, not on MetaTool or noisy RoTBench); on a held-out catalogue; and end to end on ToolQA."),
 ("dilek", None, "We additionally measure downstream task performance on tool-use benchmarks such as ToolQA",
  "Dilek: Yes pls. I think this will especially be important.\n\nResolution: Done: all 800 ToolQA easy questions, Qwen2.5-7B and Llama-3.1-8B, few-shot ReAct agent, 13- and 25-tool catalogues (Section 6.7, Table 6). Light VGC changes success by -1.8 to +3.0 points (no significant difference); random deletion and last-k at the same saving are equally safe; tau 0.5 and no descriptions cost Qwen 6.5-9.6 points."),
 # qualifying comments on deletions (light red)
 ("del", None, "would be", "Deleted: the method is implemented and evaluated, so the conditional goes."),
 ("del", None, "and GPT-4.1-mini", "Deleted: GPT-4.1-mini was never run. All five target models are open models served locally with Ollama."),
 ("del", None, "We expect accuracy to decrease monotonically as aggression increases.", "Deleted: the results contradict it on RoTBench, where removing optional properties raises accuracy (green text)."),
 ("del", None, "ian t", "Typo, replaced by 'of it'."),
 ("del", None, "paritioning", "Typo, replaced by 'partitioning'."),
 ("del", None, "Peakedness is defined in Dong et al.", "Deleted: we did not compute peakedness. Familiarity was measured directly (description written from the name alone, judged against the real one)."),
 ("del", None, "Experimental Evaluation", "Renamed: the evaluation is now reported in its own Results section; this section is the setup."),
 # qualifying comments on additions (light green)
 ("add", None, "Contributions.", "New: contribution list for the 8-page draft. Every number in this draft comes from the committed analysis files on branch shashwat_runs (runs/analysis/)."),
 ("add", None, "Assumption.", "New, answers Dilek's comment on the recovery-test assumption."),
 ("add", None, "The 0.5 threshold was chosen on the four main datasets", "Caveat to keep: the probe threshold was set after seeing these datasets, then frozen (commit ad73156) for the held-out catalogue."),
 ("add", None, "measured at about 3 hours per model", "Filled 2026-11-30 from the unit logs: held-out scoring (hoscore) took 3.1 h for Llama 8B on one H100 (00:49-03:53, 2026-11-26) for 11,349 atoms; the 16 h figure for all benchmarks is an estimate from that rate."),
 ("add", None, "about 818 GPU-hours", "Filled 2026-11-30 from sacct (GPUs x elapsed, since 2026-10-01): sg129 vgc-pool 41.6 h IllinoisComputes + 755.7 h secondary; ag175 ToolQA full run 20.5 h secondary. cs498 jobs of the same user are a different project and are excluded."),
 ("add", None, "VGC-Adapt is the uncompressed accuracy plus its mean paired change.", "VGC-Adapt row: from runs/analysis/exp36_pareto.csv; its MetaTool row equals kind-aware VGC because MetaTool has no optional properties."),
 ("add", None, "comparable to ReAct with GPT-3.5 in the ToolQA paper", "Checked 2026-11-30 against arXiv 2306.13304v1, Table 3 (easy): ReAct (GPT-3.5) 36.8 average (Flight 48, Coffee 81, Agenda 24, Yelp 64, DBLP 23, SciREX 2, GSM8K 23, Airbnb 29); ReAct (GPT-3) 43.1."),
 ("add", None, "Why the best method changes by", "New section: summarises AnalysisVGC Sections 10.1 and 11 (hypotheses H1-H5 checked by Exp 1-5)."),
 ("add", None, "Atoms are scored one at a time; the jointly", "New Limitations section (required by ACL, not counted in the 8 pages)."),
 ("add", None, "References", "The proposal's reference list appeared twice with different formatting and had six incomplete, uncited entries (MemSkill, ReasoningBank, SkillCraft, SkillNet, SkillOS, Recursive Language Models) and a stray character after the ToolQA entry. It is regenerated from one BibTeX file with only cited works."),
 ("add", None, "The interlingua schema, shown on a sample tool.", "New (Shashwat, 2026-11-30): the interlingua schema is now a figure instead of a table: a sample tool (get_weather) drawn as nested, colour-coded boxes (a tool description holds its sentences, an optional property holds its enum and default, an enum holds its values), with a legend that carries the old table's information (atom kind, deletable or not, atom counts). The per-benchmark statistics are in Appendix D (Table 7)."),
 ("add", None, "The method has four practical properties.", "New (Shashwat, 2026-11-30): the four properties in the contributions. Each is stated as the results support it: training-free; the procedure transfers across model families, but compressed schemas transfer only in part (E20); lossless to 14-22% of BFCL schema tokens and breaking at 21-32%, while RoTBench improves up to about 48% saved (Exp 38); cheap at query time because verification runs once per model and tool and the result is cached (about 3 GPU-hours per model for 11,349 atoms)."),
 ("add", None, "BFCL argument accuracy against schema tokens retained, per model.", "New (Shashwat, 2026-11-30): Pareto plots. This per-model BFCL figure replaces the averaged frontier figure in the main paper; Appendix H has one full-width plot per model and dataset (24), generated from the same points as AnalysisVGC Fig 2.1 by paper/pareto_plots.py. Replaces the plot pages appended to the PDF earlier, which were not in the LaTeX source."),
 ("add", None, "Baselines in detail", "New: Appendices F and G merge the 'Baselines in detail' and 'VGC variants in detail' pages that were added to this PDF at 21:12 CST (text kept, one count corrected: plain VGC at tau 0.8 keeps 3 of the 6 atoms, not 4) and add, per Shashwat's comment, a diagram for every baseline and variant: the final interlingua of the running example in the same colours as Figure 2, with deleted atoms dashed and rewritten text marked."),
 ("add", None, "Connectors.", "New: 3-4 line summary of the dataset-to-interlingua connectors; the details per dataset are in Appendix D."),
 ("add", None, "Per model and dataset: accuracy", "Filled 2026-11-30: generated from runs/baselines/summary.csv (8 conditions x 5 models x 4 datasets)."),
]
COL = {"dilek": (0.80, 0.70, 1.0), "add": (0.70, 0.93, 0.74), "del": (1.0, 0.72, 0.72)}
AUTH = {"dilek": DILEK, "add": "Revision note", "del": "Revision note"}

def norm(t):
    return unicodedata.normalize("NFKC", t)

def chars(path):
    pages = []
    for layout in extract_pages(path):
        cs = []
        def walk(o):
            if isinstance(o, LTChar):
                for ch in norm(o.get_text()):
                    if not re.match(r"[\s­-]", ch):
                        cs.append((ch, o.x0, o.y0, o.x1, o.y1))
            elif hasattr(o, "__iter__"):
                for x in o:
                    walk(x)
        walk(layout)
        pages.append(cs)
    return pages

def find(pages, page, quote):
    q = re.sub(r"[\s­-]", "", norm(quote).replace("'", "’"))
    q2 = re.sub(r"[\s­-]", "", norm(quote))
    hits = []
    for pi, cs in enumerate(pages):
        if page is not None and pi != page - 1:
            continue
        s = "".join(c[0] for c in cs)
        for qq in {q, q2}:
            i = s.find(qq)
            while i >= 0:
                hits.append((pi, i, len(qq)))
                i = s.find(qq, i + 1)
    return hits

def quads(cs):
    lines = []
    for c in cs:
        for L in lines:
            if abs(L["y0"] - c[2]) < 2.5 and c[1] >= L["x0"] - 60 and c[1] <= L["x1"] + 60:
                L["x0"] = min(L["x0"], c[1]); L["x1"] = max(L["x1"], c[3]); L["y0"] = min(L["y0"], c[2]); L["y1"] = max(L["y1"], c[4]); break
        else:
            lines.append({"x0": c[1], "x1": c[3], "y0": c[2], "y1": c[4]})
    return lines

def main():
    src, out = "vgc.pdf", "vgc_annotated.pdf"
    pages = chars(src)
    r = PdfReader(src); w = PdfWriter(); w.append(r)
    notes, missing = [], []
    for k, (kind, page, quote, comment) in enumerate(C):
        hits = find(pages, page, quote)
        if not hits:
            missing.append(quote); continue
        pi, i, n = hits[0]
        lines = quads(pages[pi][i:i + n])
        pg = w.pages[pi]; H = float(pg.mediabox.height); W = float(pg.mediabox.width)
        qp, xs, ys = [], [], []
        for L in lines:
            x0, x1, y0, y1 = L["x0"] - 0.5, L["x1"] + 0.5, L["y0"] - 1.0, L["y1"] + 0.8
            qp += [x0, y1, x1, y1, x0, y0, x1, y0]; xs += [x0, x1]; ys += [y0, y1]
        rect = [min(xs), min(ys), max(xs), max(ys)]
        col = COL[kind]
        ops = "/GS0 gs %.3f %.3f %.3f rg " % col + " ".join(
            "%.2f %.2f %.2f %.2f re f" % (L["x0"] - 0.5 - rect[0], L["y0"] - 1.0 - rect[1], L["x1"] - L["x0"] + 1, L["y1"] - L["y0"] + 1.8) for L in lines)
        ap = DecodedStreamObject(); ap.set_data(ops.encode())
        ap.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
                   NameObject("/BBox"): ArrayObject([FloatObject(0), FloatObject(0), FloatObject(rect[2] - rect[0]), FloatObject(rect[3] - rect[1])]),
                   NameObject("/Resources"): DictionaryObject({NameObject("/ExtGState"): DictionaryObject({NameObject("/GS0"): DictionaryObject({
                       NameObject("/BM"): NameObject("/Multiply"), NameObject("/ca"): FloatObject(0.55)})})})})
        apref = w._add_object(ap)
        annot = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Highlight"),
            NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
            NameObject("/QuadPoints"): ArrayObject([FloatObject(v) for v in qp]),
            NameObject("/C"): ArrayObject([FloatObject(v) for v in col]), NameObject("/CA"): FloatObject(0.55),
            NameObject("/T"): TextStringObject(AUTH[kind]), NameObject("/Contents"): TextStringObject(comment),
            NameObject("/F"): NumberObject(4), NameObject("/AP"): DictionaryObject({NameObject("/N"): apref})})
        ref = w._add_object(annot)
        if "/Annots" not in pg: pg[NameObject("/Annots")] = ArrayObject()
        pg["/Annots"].append(ref)
        frac = [[(L["x0"] - 0.5) / W, 1 - (L["y1"] + 0.8) / H, (L["x1"] - L["x0"] + 1) / W, (L["y1"] - L["y0"] + 1.8) / H] for L in lines]
        notes.append({"k": k, "kind": kind, "page": pi + 1, "quote": quote, "comment": comment, "rects": [[round(v, 5) for v in f] for f in frac]})
    w.write(out)
    json.dump(notes, open("notes.json", "w"), ensure_ascii=False, indent=1)
    print(len(notes), "annotations;", "missing:", missing)

main()
