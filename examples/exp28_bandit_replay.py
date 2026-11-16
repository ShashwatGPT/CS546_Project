"""Exp 28 (AnalysisVGC 10.3): offline bandit replay over the existing conditions.

Can an agent that picks a compression condition online, per model and dataset, do as well as the best fixed method
chosen in hindsight? Arms are every condition with a result for every task (runs/baselines/<model>/<dataset>/*.jsonl);
the per-task outputs give every arm's reward on every task, so a policy can be replayed exactly. Reward of an arm on a
task: r = correct - λ · (schema tokens / none's schema tokens), with correct the main metric (MetaTool selection, BFCL
arguments, RoTBench cf), for λ = 0 (accuracy only, where none is hard to beat) and λ = 0.5 (half a point of accuracy
per 1% of the schema kept).

For each permutation of the tasks (20, fixed seeds) and explore share f ∈ {0.1, 0.2}:
    eps_greedy  the first f·N tasks pull arms uniformly at random; after that, the best mean so far, with ε = 0.05
    ucb1        UCB1 from the first task, bonus sqrt(2 ln t / n_a) (rewards in [-λ, 1])
Every policy keeps learning on every task it sees. Scored on the last (1 - f)·N tasks of the permutation: the policy's mean
reward, the best fixed arm on those same tasks (hindsight), and the per-task oracle (the best arm on each task).
Reported: mean over permutations, the 2.5/97.5 percentiles, the regret to the best fixed arm, and how often the
policy's most-pulled arm in the scored part is the hindsight-best arm. Descriptive (a replay, no test).

    python3 examples/exp28_bandit_replay.py   ->  runs/analysis/exp28_bandit_replay.csv, exp28_bandit_replay.md
"""
from __future__ import annotations

from collections import Counter
from math import log, sqrt
from pathlib import Path
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.e18_paired import MAIN, RUNS, load_rows, write

DATASETS = ("metatool", "bfcl", "rotbench", "rotbench_noisy")
LAMBDAS = (0.0, 0.5)
SHARES = (0.1, 0.2)
PERMUTATIONS = 20
EPS = 0.05
FIELDS = ["model", "dataset", "lambda", "policy", "explore_share", "arms", "n_scored", "policy_mean", "policy_lo",
          "policy_hi", "best_fixed_mean", "best_fixed_arm", "oracle_mean", "none_mean", "regret_mean", "regret_lo",
          "regret_hi", "top_arm_is_best_share"]


def run(policy, rewards, arms, order, share, rng):
    n_explore = int(share * len(order))
    sums, counts, picks = [0.0] * len(arms), [0] * len(arms), []
    for t, task in enumerate(order):
        if policy == "eps_greedy":
            if t < n_explore or rng.random() < EPS or not any(counts):
                a = rng.randrange(len(arms))
            else:
                a = max(range(len(arms)), key=lambda j: (sums[j] / counts[j]) if counts[j] else -1e9)
        else:
            untried = [j for j in range(len(arms)) if not counts[j]]
            a = untried[0] if untried else max(range(len(arms)), key=lambda j: sums[j] / counts[j]
                                               + sqrt(2 * log(t + 1) / counts[j]))
        r = rewards[task][a]
        sums[a] += r
        counts[a] += 1
        picks.append(a)
    return picks[n_explore:]


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def main():
    out = []
    models = sorted(p.name for p in (RUNS / "baselines").iterdir() if p.is_dir())
    for model in models:
        for dataset in DATASETS:
            folder = RUNS / "baselines" / model / dataset
            none = load_rows(RUNS, model, dataset, "none")
            if none is None:
                continue
            metric, ids = MAIN[dataset], sorted(none)
            arms, data = [], {}
            for path in sorted(folder.glob("*.jsonl")):
                rows = load_rows(RUNS, model, dataset, path.stem)
                if rows is not None and all(i in rows for i in ids):
                    arms.append(path.stem)
                    data[path.stem] = rows
            for lam in LAMBDAS:
                rewards = {i: [float(bool(data[c][i][metric]))
                               - lam * data[c][i]["schema_tokens"] / max(1, none[i]["schema_tokens"]) for c in arms]
                           for i in ids}
                none_idx = arms.index("none")
                for policy in ("eps_greedy", "ucb1"):
                    for share in SHARES:
                        pol, best, orc, nn, reg, hit, best_arms = [], [], [], [], [], 0, Counter()
                        for p in range(PERMUTATIONS):
                            order = ids[:]
                            random.Random(f"perm:{p}").shuffle(order)
                            rng = random.Random(f"{policy}:{share}:{p}:{lam}")
                            picks = run(policy, rewards, arms, order, share, rng)
                            scored = order[len(order) - len(picks):]
                            got = sum(rewards[i][a] for i, a in zip(scored, picks)) / len(scored)
                            means = [sum(rewards[i][a] for i in scored) / len(scored) for a in range(len(arms))]
                            b = max(range(len(arms)), key=lambda a: means[a])
                            pol.append(got); best.append(means[b]); reg.append(means[b] - got)
                            orc.append(sum(max(rewards[i]) for i in scored) / len(scored))
                            nn.append(means[none_idx])
                            best_arms[arms[b]] += 1
                            hit += Counter(picks).most_common(1)[0][0] == b
                        out.append({"model": model, "dataset": dataset, "lambda": lam, "policy": policy,
                                    "explore_share": share, "arms": len(arms), "n_scored": len(ids) - int(share * len(ids)),
                                    "policy_mean": sum(pol) / len(pol), "policy_lo": pct(pol, .025),
                                    "policy_hi": pct(pol, .975), "best_fixed_mean": sum(best) / len(best),
                                    "best_fixed_arm": best_arms.most_common(1)[0][0], "oracle_mean": sum(orc) / len(orc),
                                    "none_mean": sum(nn) / len(nn), "regret_mean": sum(reg) / len(reg),
                                    "regret_lo": pct(reg, .025), "regret_hi": pct(reg, .975),
                                    "top_arm_is_best_share": hit / PERMUTATIONS})
            print(model, dataset, len(arms), "arms", flush=True)
    path = RUNS / "analysis/exp28_bandit_replay.csv"
    write(out, FIELDS, path)
    lines = ["# Exp 28: offline bandit replay over existing conditions", "",
             "Reward = correct − λ·(schema tokens / none's). Scored on the tasks after the explore share; mean over 20 "
             "permutations (95% range in brackets). Best fixed = best single arm in hindsight on the same tasks.", "",
             "| model | dataset | λ | policy | explore | arms | policy | best fixed (arm) | oracle | none | regret |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['model'].split('-')[0]} | {r['dataset']} | {r['lambda']:g} | {r['policy']} | "
                     f"{r['explore_share']:g} | {r['arms']} | {r['policy_mean']:.3f} [{r['policy_lo']:.3f}, "
                     f"{r['policy_hi']:.3f}] | {r['best_fixed_mean']:.3f} ({r['best_fixed_arm']}) | {r['oracle_mean']:.3f} | "
                     f"{r['none_mean']:.3f} | {r['regret_mean']:+.3f} [{r['regret_lo']:+.3f}, {r['regret_hi']:+.3f}] |")
    path.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
