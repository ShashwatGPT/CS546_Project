"""Exp 41 (2026-11-30, no model calls): a common-sense lens -- what does the model rebuild each atom from?

Tags per atom (BFCL, RoTBench, noisy RoTBench; the atoms with a per-atom harm estimate in exp39_atoms.csv):
  structural      enum, enum value, default or optional property (rebuilt from types and structure, if at all)
  name            a text atom whose content words mostly (>= 50%) appear in the tool's or the parameter's name
  world           not name-derivable, and the model knows the tool from its name alone (Exp 32 familiarity >= 0.8)
  task-specific   none of the above
Per dataset x model: share of atoms per tag, mean rebuild score, mean per-atom harm (Exp 5 estimator, from Exp 39),
and the share VGC deletes at tau 0.8. The question: are the atoms the model rebuilds easily (name, world) also the
ones safe to delete, and where does that break?

    python3 examples/exp41_lens.py  ->  runs/analysis/exp41_lens.csv
"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
STRUCT = {"enum", "enum_value", "default", "optional_property"}
STOP = set("the a an of to for and or in on with by is are be this that it as at from your you can will use used using get set "
           "value values name names number string type list default e g i".split())
SLUG = {"qwen2.5_7b": "qwen2.5_7b-instruct-q8_0", "llama3.1_8b": "llama3.1_8b-instruct-q8_0", "qwen2.5_14b": "qwen2.5_14b-instruct-q8_0",
        "qwen2.5_32b": "qwen2.5_32b-instruct-q8_0", "llama3.3_70b": "llama3.3_70b-instruct-q4_K_M"}


def words(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(s))
    return [w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP and len(w) > 2]


tools = {}
for d in ("bfcl", "rotbench", "rotbench_noisy"):
    for t in load_tasks(d, ROOT / "data"):
        for tool in t.tools:
            tools.setdefault((d, tool.get("name")), tool)


def value(tool, path):
    node = tool
    parts = path.split("/")
    for i, p in enumerate(parts):
        if isinstance(node, list):
            node = node[int(p)]
        elif isinstance(node, dict) and p in node:
            node = node[p]
        elif isinstance(node, str) and p.isdigit():
            return node   # a sentence index: the whole parent text is close enough for word overlap
        else:
            return None
    return node


fam = {}
for short, slug in SLUG.items():
    p = ROOT / f"runs/vgc/{slug}/familiarity.jsonl"
    if p.exists():
        for r in map(json.loads, open(p)):
            fam[(short, r["name"])] = r.get("score", 0) or 0

rows = list(csv.DictReader(open(ROOT / "runs/analysis/exp39_atoms.csv")))
agg = defaultdict(lambda: defaultdict(list))
for r in rows:
    tool = tools.get((r["dataset"], r["tool"]))
    if tool is None:
        continue
    kind = r["kind"]
    if kind in STRUCT:
        tag = "structural"
    else:
        txt = value(tool, r["path"])
        ws = words(txt) if isinstance(txt, str) else []
        parts = r["path"].split("/")
        names = set(words(tool.get("name", ""))) | (set(words(parts[2])) if len(parts) > 2 and parts[0] == "parameters" else set())
        if ws and sum(w in names for w in ws) / len(ws) >= 0.5:
            tag = "name"
        elif fam.get((r["model"], tool.get("name")), 0) >= 0.8:
            tag = "world"
        else:
            tag = "task-specific"
    a = agg[(r["dataset"], r["model"], tag)]
    a["score"].append(float(r["score"]))
    a["harm"].append(float(r["harm"]))
out = []
for (d, m, tag), a in sorted(agg.items()):
    n_all = sum(len(v["score"]) for (dd, mm, _), v in agg.items() if dd == d and mm == m)
    out.append({"dataset": d, "model": m, "tag": tag, "atoms": len(a["score"]), "share": round(len(a["score"]) / n_all, 4),
                "mean_score": round(sum(a["score"]) / len(a["score"]), 3), "share_deleted_at_0.8": round(sum(s >= 0.8 for s in a["score"]) / len(a["score"]), 3),
                "mean_harm": round(sum(a["harm"]) / len(a["harm"]), 4)})
with open(ROOT / "runs/analysis/exp41_lens.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out:
    print(r)
