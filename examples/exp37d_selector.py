"""Exp 37d (2026-11-30, no model calls): a label-free per-tool selector among the stored compressions.

Exp 37's oracle (exp37_oracle.py) shows that choosing one stored condition per tool set could save 39-40% of BFCL
schema tokens and 58-59% of noisy RoTBench at no accuracy loss, against 7-22% and 46-47% for the best single condition.
The oracle uses the labels. This asks how much of that gap a selector reaches when it only sees features of the tools
and of the candidate compression, never the answer on the tool it is choosing for.

Data: the committed per-task rows (runs/baselines/<model>/<dataset>/<condition>.jsonl), the same candidates as the
oracle (every stored condition except hidden names, retrieval and history arms), and the model's own VGC scores.
Per (task, condition), features: the condition (one-hot), the token saving it gives on this task, and features of the
task's tools: atom counts per kind, the model's mean rebuild score per kind, the uncompressed schema size. Target:
ok = the condition is right on the task, or `none` is wrong on it (the oracle's no-loss condition).
Model: gradient boosting, trained and evaluated with 5-fold cross-validation grouped by tool set, so a tool set's own
outcomes never inform its choice. Selection: for each held-out task, the cheapest condition whose predicted
P(ok) >= pi (else `none`). Reported for a grid of pi: accuracy and saving on the held-out folds, against `none`, the
best single condition and the oracle. The pi that first reaches `none`'s accuracy is read off the same folds, so that
point is slightly optimistic; pi = 0.9 is reported as a fixed setting. A second rule picks, per task, the candidate
(including none) that maximises saving - lam * (1 - P(ok)), for a grid of lam; its no-loss point is the largest saving
whose held-out accuracy is at least none's (also read off the same folds). MetaTool is left out: every task sends the same
199 tools, so tool features cannot separate its tasks (it needs query features).

Needs scikit-learn and numpy.
    python3 examples/exp37d_selector.py  ->  runs/analysis/exp37d_selector.csv, exp37d_selector.md
"""
from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold

from examples.score_vgc import atom_from, read_lines
from vgc import ToolSchema, ToolSchemaAtomizer
from vgc.benchmarks import load_tasks

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/baselines"
V = ROOT / "runs/vgc"
METRIC = {"bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
MODELS = ("qwen2.5_7b-instruct-q8_0", "llama3.1_8b-instruct-q8_0", "qwen2.5_14b-instruct-q8_0",
          "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
SKIP = ("opaque", "bm25", "dense", "hist_", "xfer")
KINDS = ("description", "description_sentence", "param_description", "param_description_sentence", "enum",
         "enum_value", "default", "optional_property")
PIS = (0.5, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999)
LAMS = (0.5, 1, 2, 5, 10, 20, 50)   # expected-cost rule: maximise saving - lam * P(not ok)


def load(path):
    return {r["id"]: r for r in map(json.loads, open(path, encoding="utf-8"))}


def tool_features(tools, scores, atomizer):
    cnt = collections.Counter()
    ssum = collections.defaultdict(float)
    for tool in tools:
        sch = ToolSchema(tool)
        sc = scores.get(sch.fingerprint(), {})
        for a in atomizer.atomize(sch):
            cnt[a.kind] += 1
            if a in sc:
                ssum[a.kind] += sc[a]
    return [cnt[k] for k in KINDS] + [ssum[k] / cnt[k] if cnt[k] else -1.0 for k in KINDS] + [len(tools)]


def main():
    atomizer = ToolSchemaAtomizer()
    oracle = {(r["model"], r["dataset"]): r for r in csv.DictReader(open(ROOT / "runs/analysis/exp37_oracle.csv"))}
    out, md = [], ["# Exp 37d: a label-free per-tool selector among stored compressions", "",
                   "Selector trained with 5-fold CV grouped by tool set; savings are task-weighted schema tokens. "
                   "'no-loss point' = the smallest pi whose held-out accuracy is at least none's (read off the same "
                   "folds, slightly optimistic).", "",
                   "| model | dataset | none acc | best single (oracle file) | threshold rule, no-loss: saving (acc, pi) | expected-cost rule, no-loss: saving (acc, λ) | threshold pi=0.9: saving (acc) | per-tool-set oracle |",
                   "|---|---|---|---|---|---|---|---|"]
    for m in MODELS:
        scores_file = V / m / "scores.jsonl"
        scores = {r["fingerprint"]: {atom_from(s["atom"]): s["score"] for s in r["scores"]}
                  for r in read_lines(scores_file)} if scores_file.exists() else {}
        for d, metric in METRIC.items():
            folder = B / m / d
            if not (folder / "none.jsonl").exists():
                continue
            none = load(folder / "none.jsonl")
            tasks = {t.id: t for t in load_tasks(d, ROOT / "data") if t.id in none}
            ids = sorted(tasks)
            conds = {}
            for f in sorted(folder.glob("*.jsonl")):
                c = f.stem
                if c == "none" or c.startswith(SKIP):
                    continue
                rows = load(f)
                if set(ids) <= set(rows):
                    conds[c] = rows
            names = sorted(conds)
            tf = {i: tool_features(tasks[i].tools, scores, atomizer) for i in ids}
            group = {i: json.dumps(sorted(t.get("name", "") for t in tasks[i].tools)) for i in ids}
            X, y, meta = [], [], []
            for i in ids:
                t0 = none[i]["schema_tokens"]
                base_ok = not bool(none[i][metric])
                for j, c in enumerate(names):
                    r = conds[c][i]
                    onehot = [0] * len(names)
                    onehot[j] = 1
                    sv = 1 - r["schema_tokens"] / t0 if t0 else 0.0
                    X.append(tf[i] + [t0, sv] + onehot)
                    y.append(int(bool(r[metric]) or base_ok))
                    meta.append((i, c, r["schema_tokens"], bool(r[metric])))
            X, y = np.array(X, dtype=float), np.array(y)
            gids = np.array([group[i] for i, _, _, _ in meta])
            prob = np.zeros(len(y))
            for tr, te in GroupKFold(n_splits=5).split(X, y, gids):
                clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=0)
                clf.fit(X[tr], y[tr])
                prob[te] = clf.predict_proba(X[te])[:, 1]
            by_task = collections.defaultdict(list)
            for k, (i, c, tok, right) in enumerate(meta):
                by_task[i].append((tok, prob[k], right))
            T0 = sum(none[i]["schema_tokens"] for i in ids)
            acc0 = sum(bool(none[i][metric]) for i in ids) / len(ids)
            curve = []
            for pi in PIS:
                tok_sum, right = 0.0, 0
                for i in ids:
                    ok = [(tok, r) for tok, p, r in by_task[i] if p >= pi]
                    if ok:
                        tok, r = min(ok)
                        if tok >= none[i]["schema_tokens"]:
                            tok, r = none[i]["schema_tokens"], bool(none[i][metric])
                    else:
                        tok, r = none[i]["schema_tokens"], bool(none[i][metric])
                    tok_sum += tok
                    right += r
                curve.append({"pi": pi, "saving": 1 - tok_sum / T0, "acc": right / len(ids)})
            # expected-cost rule: per task, the candidate (including none) maximising saving - lam * (1 - P(ok))
            ecurve = []
            for lam in LAMS:
                tok_sum, right = 0.0, 0
                for i in ids:
                    t0 = none[i]["schema_tokens"]
                    best = (0.0, t0, bool(none[i][metric]))
                    for tok, p_, r in by_task[i]:
                        u = (1 - tok / t0 if t0 else 0.0) - lam * (1 - p_)
                        if u > best[0]:
                            best = (u, tok, r)
                    tok_sum += best[1]
                    right += best[2]
                ecurve.append({"lam": lam, "saving": 1 - tok_sum / T0, "acc": right / len(ids)})
            enl = [c for c in ecurve if c["acc"] >= acc0 - 1e-9]
            enl = max(enl, key=lambda c: c["saving"]) if enl else None
            noloss = next((c for c in sorted(curve, key=lambda c: c["pi"]) if c["acc"] >= acc0 - 1e-9), None)
            p9 = next(c for c in curve if c["pi"] == 0.9)
            o = oracle.get((m, d), {})
            for c in ecurve:
                out.append({"model": m, "dataset": d, "pi": f"lam={c['lam']}", "saving": round(c["saving"], 4), "acc": round(c["acc"], 4),
                            "acc_none": round(acc0, 4), "best_single_saving": o.get("best_single_saving", "") if (o := oracle.get((m, d), {})) else "",
                            "per_toolset_oracle": o.get("per_toolset_saving", "") if o else "", "conditions": len(names), "tasks": len(ids)})
            for c in curve:
                out.append({"model": m, "dataset": d, "pi": c["pi"], "saving": round(c["saving"], 4), "acc": round(c["acc"], 4),
                            "acc_none": round(acc0, 4), "best_single_saving": o.get("best_single_saving", ""),
                            "per_toolset_oracle": o.get("per_toolset_saving", ""), "conditions": len(names), "tasks": len(ids)})
            short = m.split("-instruct")[0]
            nl = f"{100 * noloss['saving']:.1f}% ({noloss['acc']:.3f}, π {noloss['pi']})" if noloss else "none reaches it"
            el = f"{100 * enl['saving']:.1f}% ({enl['acc']:.3f}, λ {enl['lam']})" if enl else "none reaches it"
            md.append(f"| {short} | {d} | {acc0:.3f} | {100 * float(o.get('best_single_saving', 0) or 0):.1f}% | {nl} | {el} | "
                      f"{100 * p9['saving']:.1f}% ({p9['acc']:.3f}) | {100 * float(o.get('per_toolset_saving', 0) or 0):.1f}% |")
            print(md[-1], flush=True)
    with open(ROOT / "runs/analysis/exp37d_selector.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    (ROOT / "runs/analysis/exp37d_selector.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
