"""Statistics over per-atom score tables, organised by the research questions.

An entry is `(schema, scores)`: a tool schema and its `{Atom: score}` table, which is what
`Pipeline.run_pipeline` returns as `CompressionResult.atom_scores`. Every function takes a list of entries
and returns flat rows (dicts of scalars) that print with `render_table` or export with `to_csv`.

    RQ1  which components are redundant        kind_table, level_table, histogram, parent_child
    RQ2  accuracy against compression          sweep_table, plateaus  (accuracy comes from the evaluation harness)
    RQ3  compressibility against familiarity   tool_table, spearman    (peakedness comes from the harness)

Sizes are characters of the rendered schema until real LLM calls report token counts.
"""
from __future__ import annotations

import csv
import math
import random
from collections import Counter, defaultdict
from statistics import fmean, median
from typing import Dict, Iterable, List, Sequence, Tuple

from .atomizer import Atomizer
from .config import HYPERPARAMETERS
from .core import Atom, children_of, deletions_at
from .schema import Schema

Entry = Tuple[Schema, Dict[Atom, float]]
Row = Dict[str, object]


def atom_chars(schema: Schema, atoms: Iterable[Atom], atomizer: Atomizer) -> Dict[Atom, int]:
    """Characters of the rendered schema saved by deleting each atom on its own."""
    full = len(schema.render())
    return {a: full - len(atomizer.delete(schema, [a]).render()) for a in atoms}


def _summary(scores: Sequence[float], taus: Sequence[float]) -> Row:
    row: Row = {"n": len(scores), "mean": fmean(scores), "median": median(scores), "min": min(scores), "max": max(scores)}
    for tau in taus:
        row[f"pass@{tau}"] = sum(s >= tau for s in scores) / len(scores)
    return row


# ---------------------------------------------------------------------------------------------------- RQ1

def kind_table(entries: Iterable[Entry], atomizer: Atomizer, taus: Sequence[float] = HYPERPARAMETERS.stats_taus) -> List[Row]:
    """Per atom kind: how many atoms, score mean, median, min, max, the share passing each tau, and the mean size.

    A high mean score and pass rate with a large mean size marks a component that is both redundant and worth deleting.
    """
    scores, sizes = defaultdict(list), defaultdict(list)
    for schema, table in entries:
        chars = atom_chars(schema, table, atomizer)
        for atom, score in table.items():
            scores[atom.kind].append(score)
            sizes[atom.kind].append(chars[atom])
    return [{"kind": kind, **_summary(scores[kind], taus), "mean_chars": fmean(sizes[kind])} for kind in sorted(scores)]


def level_table(entries: Iterable[Entry], taus: Sequence[float] = HYPERPARAMETERS.stats_taus) -> List[Row]:
    """Per tree level: the same summary, to see whether coarse or fine atoms are more recoverable."""
    scores = defaultdict(list)
    for _, table in entries:
        for atom, score in table.items():
            scores[atom.level].append(score)
    return [{"level": level, **_summary(scores[level], taus)} for level in sorted(scores)]


def histogram(entries: Iterable[Entry], bins: int = 10, kind: str | None = None) -> List[Row]:
    """How scores are spread over [0, 1], overall or for one kind. A U-shape means atoms are either recoverable or not."""
    counts = Counter()
    for _, table in entries:
        for atom, score in table.items():
            if kind is None or atom.kind == kind:
                counts[min(int(score * bins), bins - 1)] += 1
    total = sum(counts.values()) or 1
    return [{"from": b / bins, "to": (b + 1) / bins, "n": counts[b], "share": counts[b] / total} for b in range(bins)]


def parent_child(entries: Iterable[Entry], taus: Sequence[float] = HYPERPARAMETERS.stats_taus) -> List[Row]:
    """Per parent kind: parent score against the mean of its children, and how often every child passes while the parent fails.

    That last count is where the pipeline spares the weakest child: deleting all children would remove the parent's content
    although the parent's own score failed.
    """
    parents = defaultdict(list)
    for _, table in entries:
        atoms = list(table)
        for atom in atoms:
            kids = children_of(atoms, atom)
            if kids:
                parents[atom.kind].append((table[atom], [table[k] for k in kids]))
    rows = []
    for kind in sorted(parents):
        pairs = parents[kind]
        row: Row = {"parent_kind": kind, "n": len(pairs), "mean_parent": fmean(p for p, _ in pairs),
                    "mean_children": fmean(fmean(c) for _, c in pairs)}
        for tau in taus:
            row[f"leak@{tau}"] = sum(p < tau <= min(c) for p, c in pairs)
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------------------------------- RQ2

def sweep_table(entries: Iterable[Entry], atomizer: Atomizer, taus: Sequence[float]) -> List[Row]:
    """Per tau: atoms deleted (as the pipeline's independent rule picks them), and size before and after.

    Join each row with accuracy from the evaluation harness to draw accuracy against compression.
    """
    entries = list(entries)
    rows = []
    for tau in taus:
        before = after = deleted = 0
        by_kind = Counter()
        per_tool = []
        for schema, table in entries:
            chosen = deletions_at(table, tau)
            kept = len(atomizer.delete(schema, chosen).render())
            full = len(schema.render())
            before, after, deleted = before + full, after + kept, deleted + len(chosen)
            by_kind.update(a.kind for a in chosen)
            per_tool.append(1 - kept / full)
        rows.append({"tau": tau, "tools": len(entries), "atoms_deleted": deleted, "chars_before": before,
                     "chars_after": after, "saved": 1 - after / before if before else 0.0,
                     "mean_tool_saved": fmean(per_tool) if per_tool else 0.0,
                     **{f"deleted_{k}": by_kind[k] for k in sorted({a.kind for _, t in entries for a in t})}})
    return rows


def plateaus(rows: Sequence[Row], key: str = "chars_after") -> List[Row]:
    """Runs of consecutive sweep rows where compression did not change: the flat stretches of the curve."""
    out, start = [], 0
    for i in range(1, len(rows) + 1):
        if i == len(rows) or rows[i][key] != rows[start][key]:
            if i - start > 1:
                out.append({"tau_from": rows[start]["tau"], "tau_to": rows[i - 1]["tau"], "steps": i - start, key: rows[start][key]})
            start = i
    return out


# ---------------------------------------------------------------------------------------------------- RQ3

def tool_table(entries: Iterable[Entry], atomizer: Atomizer, taus: Sequence[float]) -> List[Row]:
    """Per tool: atom count, mean score, size saved at each tau, and `compressibility`, the mean saving over the tau grid.

    Join `compressibility` with each tool's name peakedness and use `spearman` to ask whether familiar names compress more.
    """
    rows = []
    for schema, table in entries:
        full = len(schema.render())
        saved = []
        for tau in taus:
            chosen = deletions_at(table, tau)
            saved.append(1 - len(atomizer.delete(schema, chosen).render()) / full)
        rows.append({"tool": schema.name, "atoms": len(table), "mean_score": fmean(table.values()) if table else 0.0,
                     **{f"saved@{tau}": s for tau, s in zip(taus, saved)}, "compressibility": fmean(saved)})
    return rows


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Spearman rank correlation, with ties given their average rank; 0.0 when either side is constant."""
    def ranks(values):
        order = sorted(range(len(values)), key=values.__getitem__)
        out, i = [0.0] * len(values), 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
                j += 1
            for k in range(i, j + 1):
                out[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return out
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("need two sequences of the same length, at least 2")
    rx, ry = ranks(list(xs)), ranks(list(ys))
    mx, my = fmean(rx), fmean(ry)
    dx, dy = sum((a - mx) ** 2 for a in rx) ** 0.5, sum((b - my) ** 2 for b in ry) ** 0.5
    return 0.0 if not dx or not dy else sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (dx * dy)


# ---------------------------------------------------------------------------------------------------- downstream accuracy

def bootstrap_ci(values: Sequence[float], samples: int = HYPERPARAMETERS.bootstrap_samples, seed: int = 0,
                 level: float = 0.95) -> Tuple[float, float]:
    """Percentile bootstrap interval for the mean of `values` (per-task 0/1 outcomes give an accuracy interval)."""
    values = list(values)
    if not values:
        raise ValueError("need at least one value")
    rng = random.Random(seed)
    n = len(values)
    means = sorted(fmean(rng.choices(values, k=n)) for _ in range(samples))
    lo = means[int((1 - level) / 2 * samples)]
    hi = means[min(samples - 1, int((1 + level) / 2 * samples))]
    return lo, hi


def paired_delta_ci(after: Sequence[float], before: Sequence[float],
                    samples: int = HYPERPARAMETERS.delta_bootstrap_samples, seed: int = 0,
                    level: float = 0.95) -> Tuple[float, float]:
    """Paired percentile bootstrap interval for mean(after) - mean(before): tasks are resampled together."""
    diffs = [a - b for a, b in zip(after, before)]
    if len(diffs) != len(after) or len(after) != len(before) or not diffs:
        raise ValueError("need two nonempty sequences of the same length")
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(samples))
    return means[int((1 - level) / 2 * samples)], means[min(samples - 1, int((1 + level) / 2 * samples))]


def spearman_ci(xs: Sequence[float], ys: Sequence[float], samples: int = HYPERPARAMETERS.bootstrap_samples,
                seed: int = 0, level: float = 0.95) -> Tuple[float, float]:
    """Percentile bootstrap interval for Spearman's ρ, resampling (x, y) pairs."""
    pairs = list(zip(xs, ys))
    rng = random.Random(seed)
    rhos = []
    for _ in range(samples):
        draw = rng.choices(pairs, k=len(pairs))
        rhos.append(spearman([x for x, _ in draw], [y for _, y in draw]))
    rhos.sort()
    return rhos[int((1 - level) / 2 * samples)], rhos[min(samples - 1, int((1 + level) / 2 * samples))]


def interpolate(points: Sequence[Tuple[float, float]], x: float):
    """Piecewise-linear y at `x` through `points` (x, y), sorted by x; None outside their range."""
    points = sorted(points)
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[0][1] if points and x == points[0][0] else None


def pareto(points: Sequence[Tuple[float, float]]) -> List[bool]:
    """For (saving, accuracy) points: True when no other point is at least as good on both and better on one."""
    return [not any(s2 >= s and a2 >= a and (s2 > s or a2 > a) for s2, a2 in points) for s, a in points]


def mcnemar(gained: int, lost: int) -> float:
    """Exact two-sided McNemar p-value for paired outcomes: `gained` tasks flip wrong to right, `lost` right to wrong."""
    n = gained + lost
    if n == 0:
        return 1.0
    k = min(gained, lost)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


# ---------------------------------------------------------------------------------------------------- output

def to_markdown(rows: Sequence[Row], digits: int = 3) -> str:
    """Rows as a Markdown table."""
    if not rows:
        return "(no rows)"
    headers = list(rows[0])
    cell = lambda v: f"{v:.{digits}f}" if isinstance(v, float) else ("" if v is None else str(v))
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(cell(r.get(h)) for h in headers) + " |" for r in rows]
    return "\n".join(lines)

def render_table(rows: Sequence[Row], digits: int = 2) -> str:
    """Rows as an aligned text table."""
    if not rows:
        return "(no rows)"
    headers = list(rows[0])
    cells = [[f"{r[h]:.{digits}f}" if isinstance(r[h], float) else str(r[h]) for h in headers] for r in rows]
    widths = [max(len(h), *(len(c[i]) for c in cells)) for i, h in enumerate(headers)]
    line = lambda parts: "  ".join(p.ljust(w) for p, w in zip(parts, widths)).rstrip()
    return "\n".join([line(headers), line(["-" * w for w in widths]), *(line(c) for c in cells)])


def to_csv(rows: Sequence[Row], path: str) -> None:
    """Write rows to a CSV file; columns are the union of the rows' keys, in first-seen order."""
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)


def report(entries: Iterable[Entry], atomizer: Atomizer, taus: Sequence[float] = HYPERPARAMETERS.tau_sweep,
           stats_taus: Sequence[float] = HYPERPARAMETERS.stats_taus) -> str:
    """All the tables in one text report."""
    entries = list(entries)
    sweep = sweep_table(entries, atomizer, taus)
    sections = [
        ("Scored atoms", [{"tools": len(entries), "atoms": sum(len(t) for _, t in entries), "model_calls": sum(len(t) for _, t in entries)}]),
        ("RQ1  by component kind", kind_table(entries, atomizer, stats_taus)),
        ("RQ1  by tree level", level_table(entries, stats_taus)),
        ("RQ1  score distribution", histogram(entries)),
        ("RQ1  parent against children (leak: every child passes, parent fails)", parent_child(entries, stats_taus)),
        ("RQ2  compression along the tau sweep", sweep),
        ("RQ2  flat stretches of the sweep", plateaus(sweep)),
        ("RQ3  per tool", tool_table(entries, atomizer, stats_taus)),
    ]
    return "\n\n".join(f"== {title}\n{render_table(rows)}" for title, rows in sections)
