"""Smoke test for Exp 42a/42b/47 (no Ollama, no tokenizer download): stub clients and a synthetic tool.

Checks: score_exp42_edges.py writes pair and baseline rows, detects a planted support edge and resumes without
re-measuring; the exact branch and bound equals brute force on random problems of up to 10 atoms and respects
locks, nesting and cover; beam never beats exact; the Chu-Liu/Edmonds arborescence is a valid tree, breaks a cycle
of mutual support by keeping one atom, and equals brute force on the arborescence objective.

    python3 examples/smoke_exp42.py
"""
from __future__ import annotations

import itertools
import json
import os
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples import score_exp42_edges as E
from examples import solve_exp42 as S
from vgc import ToolSchema, ToolSchemaAtomizer

TOOL = {"name": "get_weather", "description": "Get the current weather for a city. Returns temperature in Celsius.",
        "parameters": {"type": "object", "required": ["city"], "properties": {
            "city": {"type": "string", "description": "Name of the city, e.g. Paris."},
            "unit": {"type": "string", "description": "Temperature unit.", "enum": ["celsius", "fahrenheit"]}}}}


def run_42a():
    atomizer = ToolSchemaAtomizer()
    schema = ToolSchema(TOOL)
    atoms = list(atomizer.atomize(schema))
    scored = [(a, 0.9) for a in atoms]
    pairs = E.candidates(scored, 0.5)
    assert pairs, "no candidate pairs"
    calls = {"n": 0}

    class M:
        """Measurer stub: u's score is 1 unless (u = unit description, v = unit enum) are both masked."""
        def score(self, schema, masked, u, k):
            calls["n"] += 1
            paths = {tuple(a.path) for a in masked}
            planted = tuple(u.path) == ("parameters", "properties", "unit", "description") and \
                ("parameters", "properties", "unit", "enum") in paths
            return (0.1 if planted else 1.0), {"requests": 1}, {"requests": 1}

    class A: samples, delta = 3, 0.2
    rows = []
    E.measure_tool("fp", TOOL, pairs, set(), {}, M(), A, rows.append)
    pr = [r for r in rows if r["type"] == "pair"]
    edges = [(tuple(r["v"]["path"]), tuple(r["u"]["path"])) for r in pr if r["edge"]]
    assert edges == [(("parameters", "properties", "unit", "enum"), ("parameters", "properties", "unit", "description"))], edges
    assert all(len(r["samples"]) == 2 for r in pr), "early stop after two agreeing samples"
    first = calls["n"]
    done = {(r["fingerprint"], json.dumps(r["v"]["path"]), json.dumps(r["u"]["path"])) for r in pr}
    E.measure_tool("fp", TOOL, pairs, done, {}, M(), A, rows.append)
    assert calls["n"] == first, "resume re-measured finished pairs"
    print(f"42a ok: {len(pairs)} candidate pairs, planted edge found, {first} measurements, resume skips all")


def random_problem(n, rng):
    atoms = list(range(n))
    own = [rng.randint(0, 20) for _ in atoms]
    harm = [rng.random() * 5 for _ in atoms]
    deletable = [rng.random() > 0.2 for _ in atoms]
    sup = {i: {j for j in atoms if j != i and rng.random() < 0.15} for i in atoms}
    inside = {i: set() for i in atoms}
    for i in atoms:                       # a few nestings: i contains a later atom
        if rng.random() < 0.2 and i + 1 < n:
            inside[i].add(i + 1)
    return S.Problem(atoms, own, harm, deletable, sup, inside)


def brute(p, lam):
    best = 0.0
    for r in range(p.n + 1):
        for d in itertools.combinations(range(p.n), r):
            d = set(d)
            if p.closure(d) == d and p.feasible(d):
                best = max(best, p.value(d, lam))
    return best


def run_42b():
    rng = random.Random(7)
    for t in range(300):
        p = random_problem(rng.randint(1, 10), rng)
        lam = rng.choice([0.0, 0.5, 2.0])
        d, v, exact = S.solve_exact(p, lam)
        assert exact and p.feasible(p.closure(d)), "infeasible exact solution"
        assert abs(v - brute(p, lam)) < 1e-6, (t, v, brute(p, lam))
        for b in S.BEAMS:
            db, vb = S.solve_beam(p, lam, b)
            assert vb <= v + 1e-6 and p.feasible(db)
    print("42b ok: exact B&B = brute force on 300 random problems (n <= 10); beam <= exact; all feasible")


def arb_brute(p, scores, arb_score, leaves):
    """min total kept tokens over deletion sets where each deleted atom has a prior edge or a chain to a kept/prior atom."""
    best = None
    for r in range(len(leaves) + 1):
        for d in itertools.combinations(leaves, r):
            d = set(d)
            ok = True
            for i in d:   # reachable from the root through free edges: follow any supporter path to a kept atom or prior
                seen, stack, reach = set(), [i], False
                while stack:
                    x = stack.pop()
                    if x in seen:
                        continue
                    seen.add(x)
                    if p.deletable[x] and scores[x] >= arb_score and not p.sup[x]:
                        reach = True; break
                    for j in p.sup[x]:
                        if j in leaves:
                            if j not in d:
                                reach = True; break
                            stack.append(j)
                    if reach:
                        break
                if not (p.deletable[i] and reach):
                    ok = False; break
            if ok:
                cost = sum(p.own[i] for i in leaves if i not in d)
                best = cost if best is None else min(best, cost)
    return best


def run_arb():
    # two atoms that support each other and nothing else: exactly one must be kept (the cheaper one)
    p = S.Problem([0, 1], [5, 9], [0, 0], [True, True], {0: {1}, 1: {0}}, {0: set(), 1: set()})
    d, depth = S.solve_arb(p, [0.9, 0.9], 0.8, [0, 1])
    assert d == {1}, d   # keep atom 0 (5 tokens), delete atom 1 through it
    rng = random.Random(3)
    for t in range(200):
        n = rng.randint(1, 8)
        q = random_problem(n, rng)
        q.inside = {i: set() for i in range(n)}
        scores = [rng.random() for _ in range(n)]
        d, depth = S.solve_arb(q, scores, 0.5, list(range(n)), cap=None)
        cost = sum(q.own[i] for i in range(n) if i not in d)
        assert abs(cost - arb_brute(q, scores, 0.5, list(range(n)))) < 1e-6, (t, cost)
    for t in range(200):   # with the depth-1 cap every solution satisfies Eq 3
        n = rng.randint(1, 8)
        q = random_problem(n, rng)
        q.inside = {i: set() for i in range(n)}
        d, depth = S.solve_arb(q, [rng.random() for _ in range(n)], 0.5, list(range(n)))
        assert q.feasible(d), (t, d)
    print("arborescence ok: mutual-support cycle keeps the cheaper atom; Edmonds = brute force on 200 random graphs; "
          "the depth-1 cap always satisfies Eq 3")


def run_tables():
    """solve_exp42.build_problem + delete on the real atomizer, with a character-count tokenizer."""
    atomizer = ToolSchemaAtomizer()
    atoms = list(atomizer.atomize(ToolSchema(TOOL)))
    scored = [(a, 0.9) for a in atoms]
    edges = {(("parameters", "properties", "unit", "enum"), ("parameters", "properties", "unit", "description")): True}
    p, _, tt = S.build_problem(TOOL, scored, edges, {}, set(), {}, len, 0.5)
    d, v, exact = S.solve_exact(p, 0.0)
    dd = p.closure(d)
    names = {tuple(p.atoms[i].path) for i in dd}
    assert not (("parameters", "properties", "unit", "enum") in names and ("parameters", "properties", "unit", "description") in names)
    out = atomizer.delete(ToolSchema(TOOL), S.coarsest([p.atoms[i] for i in dd])).to_dict()
    assert out["name"] == TOOL["name"] and "city" in out["parameters"]["properties"]
    print(f"tables ok: {p.n} atoms, deletes {len(dd)}, never both ends of the planted edge; schema keeps the contract")


if __name__ == "__main__":
    run_42a()
    run_42b()
    run_arb()
    run_tables()
    print("smoke_exp42: all checks passed")
