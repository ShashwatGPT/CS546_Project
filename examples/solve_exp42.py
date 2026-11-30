"""Exp 42b and Exp 47 (HANDOFF 3c, AnalysisVGC 10b/10c): Graph-VGC solved exactly per tool, the arborescence, and beam
search against the exact optimum. CPU only: it reads the 42a edges and stored scores and makes no model calls.

Per tool, one keep variable x_u per atom (AnalysisVGC Eq 2-4):
  Eq 2  max  sum_u own(u) (1 - x_u)                                   tokens saved
  Eq 3  s.t. (1 - x_u) <= r_u + sum_{v in S(u)} x_v                    a dropped atom is rebuilt from the prior or a kept supporter
  Eq 4       sum_u h_u (1 - x_u) <= H,   x_u = 1 if u pins a value the model uses (Exp 39, label-free)
  S(u): supporters of u, the 42a support edges v -> u (drop > delta in 2 of 3 samples). r_u = 1 when u's stored
  independent score is >= --min-score (0.5, the 42a candidate cut) and S(u) is empty; an atom below it is kept.
  h_u: Exp 5's per-atom harm (runs/analysis/exp39_atoms.csv, from the random-deletion rows), else the mean harm per
  character of its kind for that model and dataset times its length, else 0; a negative harm counts as 0, and every
  atom also costs MU * tokens * (1 - score + 0.05) (MU = 1e-3), a small rebuild-risk term, so that a high enough
  lambda deletes nothing (without it, atoms with zero measured harm would be deleted at every budget).
  Nesting: deleting an atom deletes everything inside it; own(u) = tokens(u) minus the tokens of the atoms directly
  inside it (so nested atoms are not counted twice). Tokens: the target model's tokenizer on the atom's text (JSON
  for non-text atoms), as examples/exp37_optimality.py.
The harm budget H is set for the whole dataset through its Lagrangian: each tool maximises own-tokens minus lambda * harm,
and lambda is bisected so that the dataset saves a target share of its tools' schema tokens. Conditions:
  graph_ilp_h10, graph_ilp_h20, graph_ilp_h30   the exact optimum at 10/20/30% of schema tokens saved (unique tools)
  graph_arb                                      Eq 1: minimum arborescence (Chu-Liu/Edmonds) rooted at the contract:
     each leaf atom hangs off the root at the cost of its tokens (kept), off the root for free if its score is
     >= --arb-score (0.8, plain VGC's default) and no measured edge says it needs a supporter, or off a supporter for
     free (a 42a edge). Mutually supporting atoms form a cycle that the algorithm breaks by keeping the cheapest one;
     chains are allowed and their depth is reported. Locked atoms (Exp 39) and atoms with nested atoms are kept.
Solver: exact branch and bound written here (BFCL tools have at most 21 atoms; most RoTBench tools under 30); with PuLP
installed it is used instead for tools over --bb-max atoms (or when B&B hits its node cap), otherwise those tools
fall back to beam width 16 and are flagged in the solver column (not exact). Exp 47: on every tool, at the lambda of the 20% condition, beam search over deletion sets with width
B in {1, 2, 4, 8, 16} against the exact optimum -> runs/analysis/exp47_beam.csv (with atom count and depth).

Tables are written like examples/build_next.py (runs/vgc/<model>/compressed_tools_extra*.json, token_counts_extra*.json,
existing entries must stay identical), and the condition names are registered in vgc/baselines.py (NEXT_KINDS).
Also writes runs/analysis/exp42_solutions.<model>.<dataset>.csv (per tool and condition: deleted atoms, saving, harm,
feasible, solver) and exp42_knee.<model>.<dataset>.csv (the saving curve over lambda: the solution path).

    python3 examples/solve_exp42.py --model qwen2.5:7b-instruct-q8_0 --dataset bfcl [--dry-run]
(token counting needs `transformers` or `tokenizers` with the model's tokenizer in the HF cache; see build_next.py)
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
import fcntl
import glob
import json
import os
from pathlib import Path
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.score_vgc import atom_from, read_lines, slug, unique_tools
from vgc import ToolSchema, ToolSchemaAtomizer, shards
from vgc.core import coarsest, is_within

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("VGC_DATA_ROOT", "data")
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs")
MU = 1e-3   # weight of the rebuild-risk term in the deletion cost (see build_problem)
TARGETS = {"graph_ilp_h10": 0.10, "graph_ilp_h20": 0.20, "graph_ilp_h30": 0.30}
BEAMS = (1, 2, 4, 8, 16)


# ---------------------------------------------------------------- the per-tool problem
class Problem:
    """One tool: atoms 0..n-1 with own tokens, harm, deletable flag, supporters and nesting."""

    def __init__(self, atoms, own, harm, deletable, supporters, inside):
        self.atoms, self.own, self.harm, self.deletable = atoms, own, harm, deletable
        self.sup = supporters            # i -> set of j (j supports i); empty: rebuilt from the prior (if deletable)
        self.inside = inside             # i -> set of j nested inside i (deleted with i)
        self.n = len(atoms)

    def closure(self, d):
        """d plus everything nested inside it (transitively)."""
        out, stack = set(d), list(d)
        while stack:
            for j in self.inside[stack.pop()]:
                if j not in out:
                    out.add(j); stack.append(j)
        return out

    def feasible(self, d):
        d = self.closure(d)
        for i in d:
            if not self.deletable[i]:
                return False
            if self.sup[i] and not (self.sup[i] - d):
                return False
        return True

    def value(self, d, lam):
        d = self.closure(d)
        return sum(self.own[i] - lam * self.harm[i] for i in d)


def solve_exact(p, lam, node_cap=300_000, fallback=16):
    """Branch and bound over delete/keep decisions; returns (best deleted set, value, exact flag)."""
    w = [p.own[i] - lam * p.harm[i] for i in range(p.n)]
    order = sorted(range(p.n), key=lambda i: -w[i])
    best = [set(), 0.0]
    nodes = [0]
    pos_suffix = [0.0] * (p.n + 1)
    for k in range(p.n - 1, -1, -1):
        pos_suffix[k] = pos_suffix[k + 1] + max(0.0, w[order[k]])

    def rec(k, deleted, kept, val):
        nodes[0] += 1
        if nodes[0] > node_cap:
            raise TimeoutError
        if val + pos_suffix[k] <= best[1] + 1e-9:
            return
        if k == p.n:
            if p.feasible(deleted) and val > best[1]:
                best[0], best[1] = set(deleted), val
            return
        i = order[k]
        if i in deleted:            # forced by a deleted ancestor
            rec(k + 1, deleted, kept, val)
            return
        # delete i (and what is inside it) if allowed and no kept atom is inside it
        add = p.closure({i})
        if all(p.deletable[j] for j in add) and not (add & kept):
            nd = deleted | add
            # prune: a deleted atom whose supporters are all deleted already
            ok = all(not p.sup[j] or (p.sup[j] - nd) for j in nd)
            if ok:
                rec(k + 1, nd, kept, val + sum(w[j] for j in add - deleted))
        # keep i: its ancestors must stay too, which order + 'add & kept' enforces
        rec(k + 1, deleted, kept | {i}, val)

    try:
        rec(0, set(), set(), 0.0)
        return best[0], best[1], True
    except TimeoutError:
        d, v = solve_beam(p, lam, fallback)
        return d, v, False


def solve_pulp(p, lam):
    import pulp
    m = pulp.LpProblem("graphvgc", pulp.LpMaximize)
    x = [pulp.LpVariable(f"x{i}", cat="Binary") for i in range(p.n)]   # 1 = keep
    m += pulp.lpSum((p.own[i] - lam * p.harm[i]) * (1 - x[i]) for i in range(p.n))
    for i in range(p.n):
        if not p.deletable[i]:
            m += x[i] == 1
        elif p.sup[i]:
            m += (1 - x[i]) <= pulp.lpSum(x[j] for j in p.sup[i])
        for j in p.inside[i]:
            m += (1 - x[i]) <= (1 - x[j])
    m.solve(pulp.PULP_CBC_CMD(msg=0))
    d = {i for i in range(p.n) if x[i].value() < 0.5}
    return d, p.value(d, lam), True


def solve_beam(p, lam, width):
    """Deletion sets grown one atom at a time, the `width` best feasible sets kept per step; the best set seen."""
    frontier = [frozenset()]
    best, bestv = frozenset(), 0.0
    seen = {frozenset()}
    while frontier:
        cand = []
        for d in frontier:
            for i in range(p.n):
                if i in d:
                    continue
                nd = frozenset(p.closure(d | {i}))
                if nd in seen:
                    continue
                seen.add(nd)
                if p.feasible(nd):
                    cand.append((p.value(nd, lam), nd))
        cand.sort(key=lambda t: -t[0])
        frontier = [d for _, d in cand[:width]]
        for v, d in cand[:1]:
            if v > bestv:
                best, bestv = d, v
    return set(best), bestv


FALLBACK = 16


def solve(p, lam, bb_max):
    if p.n <= bb_max:
        d, v, exact = solve_exact(p, lam, fallback=FALLBACK)
        if exact:
            return d, v, "bb"
    try:
        d, v, _ = solve_pulp(p, lam)
        return d, v, "pulp"
    except ImportError:
        d, v = solve_beam(p, lam, FALLBACK)
        return d, v, f"beam{FALLBACK}"


# ---------------------------------------------------------------- Chu-Liu/Edmonds
def edmonds(nodes, root, edges):
    """Minimum arborescence. edges: list of (u, v, w) for u -> v. Returns the set of chosen edge indices."""
    min_in = {}
    for k, (u, v, w) in enumerate(edges):
        if v != root and u != v and (v not in min_in or w < edges[min_in[v]][2]):
            min_in[v] = k
    missing = [v for v in nodes if v != root and v not in min_in]
    if missing:
        raise ValueError(f"no in-edge for {missing}")
    cycle = None
    done = set()
    for start in nodes:
        path, v = [], start
        while v != root and v not in done and v not in path:
            path.append(v)
            v = edges[min_in[v]][0]
        if v != root and v in path:
            cycle = path[path.index(v):]
            break
        done.update(path)
    if cycle is None:
        return set(min_in.values())
    cyc = set(cycle)
    c = ("contracted", id(cycle))
    new_edges, back = [], []
    for k, (u, v, w) in enumerate(edges):
        if u in cyc and v in cyc:
            continue
        if v in cyc:
            new_edges.append((u, c, w - edges[min_in[v]][2]))
        elif u in cyc:
            new_edges.append((c, v, w))
        else:
            new_edges.append((u, v, w))
        back.append(k)
    chosen = {back[k] for k in edmonds([x for x in nodes if x not in cyc] + [c], root, new_edges)}
    entering = next(k for k in chosen if edges[k][1] in cyc)
    chosen |= {min_in[v] for v in cycle if v != edges[entering][1]}
    return chosen


def solve_arb(p, scores, arb_score, leaves, cap=1):
    """Eq 1 on the tool's leaf atoms; returns (deleted set, longest chain of free edges before the depth cap).
    cap=None returns the uncapped arborescence (chains allowed)."""
    R = "R"
    edges = []
    for i in leaves:
        edges.append((R, i, float(p.own[i]) + 1e-6))                            # keep i: costs its tokens
        if p.deletable[i] and scores[i] >= arb_score and not p.sup[i]:
            edges.append((R, i, 0.0))                                           # rebuilt from the prior
        if p.deletable[i]:
            edges += [(j, i, 0.0) for j in p.sup[i] if j in leaves]              # rebuilt from a supporter
    chosen = edmonds([R] + list(leaves), R, edges)
    parent = {edges[k][1]: (edges[k][0], edges[k][2]) for k in chosen}
    deleted = {i for i, (u, w) in parent.items() if w == 0.0}
    depth = 0
    for i in deleted:
        d, v = 0, i
        while v != R and v in deleted and d <= len(leaves):
            v = parent[v][0]; d += 1
        depth = max(depth, d)
    if cap is not None:
        # depth cap (AnalysisVGC 10b: "a depth cap is checked after solving"). A 42a edge v -> u means u is rebuilt
        # with v PRESENT, so with cap 1 a deleted atom needs a kept supporter (Eq 3): repair each violation by keeping
        # the cheapest of the atom and its deleted supporters, until none is left.
        while True:
            bad = [i for i in deleted if p.sup[i] and not (p.sup[i] - deleted)]
            if not bad:
                break
            i = bad[0]
            keep = min([i] + [j for j in p.sup[i] if j in deleted], key=lambda j: p.own[j])
            deleted.discard(keep)
    return deleted, depth


# ---------------------------------------------------------------- inputs
def load_edges(folder, dataset):
    """{fingerprint: {(v path, u path): edge bool}} from every 42a shard."""
    out = defaultdict(dict)
    for f in sorted(glob.glob(str(folder / f"exp42_edges.{dataset}.s*of*.jsonl"))):
        for r in read_lines(Path(f)):
            if r["type"] == "pair":
                out[r["fingerprint"]][(tuple(r["v"]["path"]), tuple(r["u"]["path"]))] = bool(r["edge"])
    return out


def load_harm(model, dataset):
    """Exp 5 per-atom harm and Exp 39 locks from exp39_atoms.csv: ({(tool, path): harm}, {(tool, path)}, {kind: harm/char})."""
    short = slug(model).split("-instruct")[0]
    harm, lock, per_char = {}, set(), defaultdict(list)
    p = ROOT / "runs/analysis/exp39_atoms.csv"
    if p.exists():
        for r in csv.DictReader(open(p)):
            if r["model"] != short or r["dataset"] != dataset:
                continue
            key = (r["tool"], r["path"])
            if r["harm"] != "":
                harm[key] = float(r["harm"])
                if float(r["chars"] or 0) > 0:
                    per_char[r["kind"]].append(float(r["harm"]) / float(r["chars"]))
            if r.get("constrains_self") == "1":
                lock.add(key)
    kind_rate = {k: sum(v) / len(v) for k, v in per_char.items() if v}
    return harm, lock, kind_rate


def build_problem(tool, scored, edges, harm, lock, kind_rate, ntok, min_score):
    from vgc.judges import atom_value
    schema = ToolSchema(tool)
    atoms = [a for a, _ in scored]
    scores = [s if s is not None else 0.0 for _, s in scored]
    idx = {tuple(a.path): i for i, a in enumerate(atoms)}
    inside = {i: {j for j, b in enumerate(atoms) if is_within(b.path, a.path)} for i, a in enumerate(atoms)}
    tok = []
    for a in atoms:
        v = atom_value(schema, a)
        tok.append(ntok(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))
    own = [max(0, tok[i] - sum(tok[j] for j in inside[i] if not any(j in inside[k] for k in inside[i] if k != j))) for i in range(len(atoms))]
    sup = {i: set() for i in range(len(atoms))}
    for (vp, up), e in edges.items():
        if e and vp in idx and up in idx:
            sup[idx[up]].add(idx[vp])
    h, raw, deletable = [], [], []
    for i, a in enumerate(atoms):
        key = (tool["name"], "/".join(map(str, a.path)))
        r = harm.get(key, kind_rate.get(a.kind, 0.0) * len(str(atom_value(schema, a))))
        raw.append(r)
        # cost used in Eq 4: measured harm (a negative harm, deleting helps, counts as 0) plus a small rebuild-risk
        # term mu * tokens * (1 - score), so every deletion costs something and the saving falls to 0 as lambda grows
        h.append(max(r, 0.0) + MU * own[i] * (1.0 - scores[i] + 0.05))
        deletable.append(scores[i] >= min_score and key not in lock)
    p = Problem(atoms, own, h, deletable, sup, inside)
    p.raw_harm = raw
    return p, scores, ntok(json.dumps(tool, ensure_ascii=False))


def lam_for(problems, target, bb_max, iters=24):
    """Bisect lambda so the unique tools save `target` of their schema tokens; returns (lambda, solutions)."""
    total = sum(t for _, t in problems.values())

    def run(lam):
        sol = {fp: solve(p, lam, bb_max) for fp, (p, _) in problems.items()}
        saved = sum(problems[fp][0].value(d, 0.0) for fp, (d, _, _) in sol.items())
        return saved / total, sol

    lo, hi = 0.0, 1.0
    s_lo, sol_lo = run(lo)
    if s_lo < target:
        return lo, sol_lo, s_lo
    while run(hi)[0] > target and hi < 1e9:
        hi *= 10
    s_hi, sol_hi = run(hi)
    for _ in range(iters):
        mid = (lo + hi) / 2
        s, sol = run(mid)
        if s > target:
            lo, sol_lo, s_lo = mid, sol, s
        else:
            hi, sol_hi, s_hi = mid, sol, s
    # the saving moves in steps (a whole atom at a time), so return whichever side lands closer to the target
    return (lo, sol_lo, s_lo) if abs(s_lo - target) <= abs(s_hi - target) else (hi, sol_hi, s_hi)


def main(argv=None, ntok=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--dataset", default="bfcl", choices=("bfcl", "rotbench"))
    ap.add_argument("--min-score", type=float, default=0.5)
    ap.add_argument("--arb-score", type=float, default=0.8)
    ap.add_argument("--bb-max", type=int, default=30)
    ap.add_argument("--allow-no-edges", action="store_true", help="solve with an empty graph (pipeline test only)")
    ap.add_argument("--pilot-edges", action="store_true",
                    help="use the Exp 33 sinks (Exp 37 pilot) as the graph instead of 42a edges: a dry-run test only")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    folder = RUNS / "vgc" / slug(args.model)
    if ntok is None:
        from examples.build_next import tokenizer_for
        tk = tokenizer_for(args.model)
        ntok = lambda s: len(tk.encode(s))
    edges = load_edges(folder, args.dataset)
    if args.pilot_edges:
        from examples.score_exp42_edges import exp33_sinks
        edges = {fp: {e: True for e in es} for fp, es in exp33_sinks(folder, args.dataset).items()}
    if not edges and not args.allow_no_edges:
        raise SystemExit(f"no 42a edges in {folder}/exp42_edges.{args.dataset}.s*of*.jsonl: run score_exp42_edges.py first "
                         f"(or --allow-no-edges to test the pipeline)")
    harm, lock, kind_rate = load_harm(args.model, args.dataset)
    tools = {fp: v[0] for fp, v in unique_tools([args.dataset]).items()}
    scored = {r["fingerprint"]: [(atom_from(s["atom"]), s["score"]) for s in r["scores"]]
              for r in read_lines(folder / "scores.jsonl") if r["fingerprint"] in tools}
    problems = {}
    for fp, sc in scored.items():
        p, sc_list, tool_tok = build_problem(tools[fp], sc, edges.get(fp, {}), harm, lock, kind_rate, ntok, args.min_score)
        problems[fp] = (p, tool_tok)
    n_edges = sum(sum(e.values()) for e in edges.values())
    print(f"exp42b {args.model} {args.dataset}: {len(problems)} tools, {n_edges} support edges "
          f"({sum(len(e) for e in edges.values())} pairs measured), {len(harm)} atoms with Exp 5 harm, {len(lock)} locked", flush=True)
    atomizer = ToolSchemaAtomizer()
    table, rows, knee = {}, [], []
    for lam in [0.0, 0.3, 3, 30, 300]:
        t0 = time.time()
        sol = {fp: solve(p, lam, args.bb_max) for fp, (p, _) in problems.items()}
        saved = sum(problems[fp][0].value(d, 0) for fp, (d, _, _) in sol.items())
        hsum = sum(sum(problems[fp][0].harm[i] for i in problems[fp][0].closure(d)) for fp, (d, _, _) in sol.items())
        knee.append({"lambda": lam, "saved_share": round(saved / sum(t for _, t in problems.values()), 4),
                     "harm": round(hsum, 4), "seconds": round(time.time() - t0, 2)})
    for cond, target in TARGETS.items():
        lam, sol, share = lam_for(problems, target, args.bb_max)
        print(f"  {cond}: lambda {lam:.4g}, saves {100 * share:.1f}% of unique-tool schema tokens "
              f"({sum(1 for _, _, s in sol.values() if s != 'bb')} tools not solved by exact B&B)", flush=True)
        table[cond] = {}
        for fp, (d, v, how) in sol.items():
            p = problems[fp][0]
            dd = p.closure(d)
            table[cond][fp] = atomizer.delete(ToolSchema(tools[fp]), coarsest([p.atoms[i] for i in dd])).to_dict()
            rows.append({"condition": cond, "fingerprint": fp, "tool": tools[fp]["name"], "lambda": round(lam, 6),
                         "atoms": p.n, "deleted": len(dd), "saved_tokens": p.value(d, 0), "harm": round(sum(p.raw_harm[i] for i in dd), 4),
                         "feasible": p.feasible(dd), "solver": how})
        if cond == "graph_ilp_h20":
            beam_rows = []
            for fp, (p, _) in problems.items():
                d0, v0, how = sol[fp]
                row = {"tool": tools[fp]["name"], "atoms": p.n, "depth": max((len(a.path) for a in p.atoms), default=0),
                       "exact": round(v0, 3), "exact_solver": how}
                for b in BEAMS:
                    t0 = time.time()
                    _, vb = solve_beam(p, lam, b)
                    row[f"beam{b}"] = round(vb, 3)
                    row[f"beam{b}_match"] = int(vb >= v0 - 1e-6)
                    row[f"beam{b}_ms"] = round(1000 * (time.time() - t0), 2)
                beam_rows.append(row)
    leaves_cond = {}
    for fp, (p, _) in problems.items():
        leaves = [i for i in range(p.n) if not p.inside[i]]
        d, depth = solve_arb(p, [s if s is not None else 0.0 for _, s in scored[fp]], args.arb_score, leaves)
        dd = p.closure(d)
        leaves_cond[fp] = atomizer.delete(ToolSchema(tools[fp]), coarsest([p.atoms[i] for i in dd])).to_dict()
        rows.append({"condition": "graph_arb", "fingerprint": fp, "tool": tools[fp]["name"], "lambda": "",
                     "atoms": p.n, "deleted": len(dd), "saved_tokens": p.value(d, 0), "harm": round(sum(p.raw_harm[i] for i in dd), 4),
                     "feasible": p.feasible(dd), "solver": f"edmonds depth {depth}"})
    table["graph_arb"] = leaves_cond
    arb_share = sum(r["saved_tokens"] for r in rows if r["condition"] == "graph_arb") / sum(t for _, t in problems.values())
    bad = sum(1 for r in rows if not r["feasible"])
    chains_before = sum(1 for r in rows if r["condition"] == "graph_arb" and not r["solver"].endswith("depth 0") and not r["solver"].endswith("depth 1"))
    print(f"  graph_arb: saves {100 * arb_share:.1f}% of unique-tool schema tokens after the depth-1 cap; "
          f"{chains_before} tools had a chain before the cap (a deleted atom whose supporter was deleted too)", flush=True)
    print(f"  all conditions: {bad} solutions violate Eq 3 (must be 0)", flush=True)
    if bad:
        raise SystemExit("a solution violates Eq 3: a bug")
    m47 = {b: sum(r[f"beam{b}_match"] for r in beam_rows) / max(1, len(beam_rows)) for b in BEAMS}
    print("  Exp 47 beam = exact share: " + ", ".join(f"B={b}: {100 * v:.1f}%" for b, v in m47.items()), flush=True)
    if args.dry_run:
        return 0
    an = ROOT / "runs/analysis"
    for name, data in ((f"exp42_solutions.{slug(args.model)}.{args.dataset}.csv", rows),
                       (f"exp42_knee.{slug(args.model)}.{args.dataset}.csv", knee),
                       (f"exp47_beam.{slug(args.model)}.{args.dataset}.csv", beam_rows)):
        with open(an / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    write_tables(args.model, [args.dataset], table)
    return 0


def write_tables(model, datasets, table):
    """compressed_tools_extra / token_counts_extra shards, as examples/build_next.py writes them."""
    from examples.build_next import tokenizer_for
    from examples.build_tier1 import changed_entries
    from examples.run_baselines import tokenizer_label
    from vgc.benchmarks import load_tasks, messages, tool_block
    tokenizer = tokenizer_for(model)
    folder = RUNS / "vgc" / slug(model)
    counts = {}
    for d in datasets:
        counts[d] = {}
        for c, by_fp in table.items():
            rows = {}
            for task in load_tasks(d, DATA):
                comp = [by_fp.get(ToolSchema(t).fingerprint(), t) for t in task.tools]
                system, user = messages(task, comp)
                rows[task.id] = [len(tokenizer.encode(tool_block(task, comp))),
                                 len(tokenizer.encode(system)) + len(tokenizer.encode(user)) + sum(len(tokenizer.encode(x)) for _, x in task.history)]
            counts[d][c] = rows
    base = json.loads((DATA / "baselines/token_counts.json").read_text())[tokenizer_label(model)]
    for d in datasets:
        none = sum(r[0] for r in base[d]["none"].values())
        for c in table:
            print(f"  {model} {d} {c}: saves {100 * (1 - sum(r[0] for r in counts[d][c].values()) / none):.2f}% of schema tokens (task-weighted)")
    with (folder / ".build.lock.tmp").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = shards.load(folder, "compressed_tools_extra")
        changed = changed_entries(old, table)
        if changed:
            raise SystemExit(f"{len(changed)} existing entries would change, e.g. {changed[:3]}; remove the old graph_* "
                             f"entries first if the edges were re-measured")
        merged = {c: dict(v) for c, v in old.items()}
        for c, v in table.items():
            merged.setdefault(c, {}).update(v)
        old_counts = shards.load(folder, "token_counts_extra", depth=2)
        for d, by_c in old_counts.items():
            for c, rows in by_c.items():
                counts.setdefault(d, {}).setdefault(c, rows)
        shards.write(folder, "compressed_tools_extra", merged, ensure_ascii=False)
        shards.write(folder, "token_counts_extra", counts, depth=2)


if __name__ == "__main__":
    sys.exit(main())
