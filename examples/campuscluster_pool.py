"""Work units of experiment 10 still missing after the Mac run, and who holds them (examples/campuscluster_worker.sbatch).

Each unit (examples/campuscluster_unit.sh) writes its own files, so workers on different nodes never write the same
file. State lives in a pool directory on a shared file system (Lustre, mounted with flock): claims/<unit> holds the
claiming job id and its restart count, done/<unit> marks a finished unit, failed/<unit> counts failures. Every change
happens under one flock. A claim is stale, and the unit claimable again, when its job is no longer running or was
requeued since (secondary preempts by requeueing). Scoring units only go to a worker on SCORING_GPU, so each model's
noisy atoms are all judged on one GPU type. Standard library only.

    python3 examples/campuscluster_pool.py POOL claim JOBID RESTARTS GPU [MEM_MIB]   # prints the unit claimed, or nothing
    python3 examples/campuscluster_pool.py POOL done|release|fail UNIT
    python3 examples/campuscluster_pool.py POOL paths UNIT                  # the files the unit writes (to commit)
    python3 examples/campuscluster_pool.py POOL datasets UNIT               # the datasets of a tier-1 unit
    python3 examples/campuscluster_pool.py POOL remaining KIND...           # units of these kinds still to do
    python3 examples/campuscluster_pool.py POOL status                      # counts; exit 0 while work remains
"""
from __future__ import annotations

import fcntl
from pathlib import Path
import re
import subprocess
import sys

MODELS = {"qwen": "qwen2.5_7b-instruct-q8_0", "llama": "llama3.1_8b-instruct-q8_0"}
SCORING_GPU = "H100"
# E21 (TODOs.md 3b), larger models, in this order; the GPU memory each needs (weights, KV for 4 x 8,192 tokens, judge).
LARGE = {"q14": ("qwen2.5_14b-instruct-q8_0", 40000), "q32": ("qwen2.5_32b-instruct-q8_0", 45000),
         "l70": ("llama3.3_70b-instruct-q4_K_M", 79000)}
SLUGS = {**MODELS, **{k: v[0] for k, v in LARGE.items()}}
BASE = ("none", "first@0.75", "first@0.5", "first@0.25", "last@0.75", "last@0.5", "last@0.25", "llmlingua2@0.75",
        "llmlingua2@0.5", "llmlingua2@0.25", "no_desc")
VGC = ("vgc@0.95", "vgc@0.9", "vgc@0.8", "vgc@0.7", "vgc@0.5", "vgc_text@0.95", "vgc_text@0.9", "vgc_text@0.8",
       "vgc_text@0.7", "vgc_text@0.5", "drop_description", "drop_param_description", "drop_optional_property")
MAX_FAILURES = 3


# Finished on the Mac (runs/baselines/qwen2.5_7b-instruct-q8_0/rotbench_noisy/, 1,225 rows each): not run again.
DONE_ON_MAC = {("qwen", c) for c in BASE[:9]}


# Tier 1 of TODOs.md 3b (examples/build_tier1.py): E18 random and inverse deletion, E20 transfer, E12 kind-aware.
TIER1 = tuple([f"random@{t:g}_s{s}" for t in (0.95, 0.8, 0.5) for s in (0, 1, 2)]
              + [f"inverse@{t:g}" for t in (0.95, 0.8, 0.5)]
              + [f"xfer_{m}@{t:g}" for m in ("vgc", "vgc_text") for t in (0.95, 0.8, 0.5)]
              + ["vgc_kind_a", "vgc_kind_b"])
CLEAN = ("metatool", "bfcl", "rotbench")
E15B = tuple(f"{m}_j70b@{t:g}" for m in ("vgc", "vgc_text") for t in (0.95, 0.8, 0.5))
E11 = tuple(f"vgc_k3@{t:g}" for t in (0.95, 0.9, 0.8, 0.7, 0.5))
E13 = tuple(f"vgc_contrast@{t:g}" for t in (0.95, 0.8, 0.5))
E16 = ("opaque_none",) + tuple(f"opaque_vgc@{t:g}" for t in (0.95, 0.8, 0.5))
E22 = tuple(f"bm25top{k}{s}" for k in (5, 10) for s in ("", "_vgc_text@0.8"))
E16S = ("opaque_scrub_none",) + tuple(f"opaque_scrub_vgc@{t:g}" for t in (0.95, 0.8, 0.5))
E22D = tuple(f"dense{k}{s}" for k in (5, 10) for s in ("", "_vgc_text@0.8")) + ("dense10_vgc@0.5",)
# E21 follow-up (BFCL only, Qwen 14B/32B): RQ1 ablations, E12's vgc_kind_b and VGC with enums/defaults protected
E21K = ("drop_description", "drop_param_description", "drop_optional_property", "drop_enum", "drop_default",
        "vgc_kind_b", "vgc_keepstruct@0.8", "vgc_keepstruct@0.5")
E21K_MODELS = ("q14", "q32")
# keepstruct for the reference models and Llama 70B (BFCL only: RoTBench has no enum or default atoms to keep)
E21KS = ("vgc_keepstruct@0.8", "vgc_keepstruct@0.5")
E21KS_MODELS = ("qwen", "llama", "l70")
E24 = ("easytool",) + tuple(f"selective_context@{r:g}" for r in (0.75, 0.5, 0.25))
SMALL_KINDS = ("tqprep", "tqscore", "tq", "tqr", "tqf", "hobase", "hoscore", "ho", "gdscore", "gdbuild", "gd", "vlscore", "vlbuild", "vl")
SCORING_KINDS = ("score", "e21score", "e15bjudge", "e11judge", "x10score", "nr15score", "exp32fam", "gdscore", "vlscore")  # units that judge atoms: SCORING_GPU only (tqscore and hoscore score a whole model in one unit, so any GPU: 2026-11-25, the H100s are a day away)
# Extensions at scale (2026-11-09) for the E21 models: noisy RoTBench (exp 10), E18 controls, E12 and E24
E18 = TIER1[:12]  # random@τ_s<k>, inverse@τ
E12 = ("vgc_kind_a", "vgc_kind_b")
X_KINDS = ("x10score", "x10", "x18", "x12", "x24rewrite", "x24", "x16", "x22", "x14", "x18n", "x14n")  # keyed by a LARGE model: memory as E21
HIST = tuple(f"hist_{m}@{t:g}" for m in ("vgc", "vgc_text") for t in (0.95, 0.8, 0.5))  # E14, RoTBench only
# Next round (AnalysisVGC 10.3, 2026-11-15), tables from examples/build_next_round.py and build_light_baselines.py:
# nr_<m>_<cond> runs <cond> on nr_datasets(<m>, <cond>); Exp 12 (keepstruct on RoTBench) is not run: RoTBench has no
# enum, enum value or default atoms, so vgc_keepstruct@τ is vgc@τ there. drop_enum / drop_default are likewise `none`
# on RoTBench, so Exp 11 runs them on BFCL (Llama 70B) only.
NR_SAVINGS = {"rotbench": (0.11, 0.22, 0.33), "rotbench_noisy": (0.11, 0.22, 0.33), "metatool": (0.14, 0.29),
              "bfcl": (0.07, 0.13)}
NR6 = tuple(f"vgcs_{m}@{v:g}" for m in ("text", "kind_b") for v in sorted({v for vs in NR_SAVINGS.values() for v in vs}))
NR7 = ("vgc_kind_d03", "vgc_kind_d06", "vgc_kind_d07")
NR8 = ("last@0.9", "llmlingua2@0.9", "selective_context@0.9")
NR9 = ("easytool_last@0.75", "easytool_last@0.5")
NR10 = tuple(f"{r}{k}" for r in ("bm25top", "dense") for k in (3, 20, 40))
NR11 = ("drop_description", "drop_param_description", "drop_optional_property", "drop_enum", "drop_default")
NR13 = ("vgc_kind_b_dropopt",)
NR14 = tuple(f"random_ns@{t:g}_s{s}" for t in (0.8, 0.5) for s in (0, 1, 2))
NR15 = ("vgc_cn@0.8", "vgc_cn@0.5")  # after nr15score_<m> (examples/score_clean_names.py)
# Exp 22 (2026-11-20): retrieval front-end + kind-aware VGC on MetaTool, k in {3, 5, 10, 20}; no new tables or scoring
# Exp 18-19 (2026-11-20): VGC-CEE (rule-only) tables from examples/build_rule_only.py (unit rulebuild, CPU), all 5
# models. vgc_kind_b_slimopt is vgc_kind_b_dropopt on RoTBench (no enums or defaults there), so it runs on BFCL only
NR18 = ("vgc_kind_b_slimopt", "vgc_kind_b_rmopt", "vgc_kind_b_fmt", "vgc_kind_b_short")
# Exp 26 (2026-11-25): the held-out catalogue (BFCL v3 live_simple + live_multiple, examples/fetch_heldout.py), read from
# data_heldout/ and written to runs_heldout/ (VGC_DATA_ROOT, VGC_RUNS_ROOT). 7B/8B only. hobase builds the text
# baselines' tables, hoscore_<m> scores the atoms and builds the VGC and rule-only tables, ho_<m>_<cond> evaluates.
HO_MODELS = ("qwen", "llama")
HO_TEXT = ("none", "first@0.5", "last@0.5", "llmlingua2@0.5", "no_desc")
HO_VGC = ("vgc@0.95", "vgc@0.8", "vgc@0.5", "vgc_text@0.8", "drop_optional_property", "vgc_kind_b", "vgc_kind_b_slimopt",
          "vgc_kind_b_rmopt", "vgc_kind_b_fmt", "vgc_kind_b_short")
# ToolQA end to end (2026-11-25, docs/toolqa_plan.md; inputs frozen in data_toolqa/ by examples/fetch_toolqa.py, results in
# runs_toolqa/). tqprep builds the offline tables and retrieval embeddings; tqscore_<m> scores the 13 tool schemas and
# builds the 8 conditions of both catalogues; tq_<m>_<A|B> runs the pilot (80 questions) under all 8 conditions.
TQ_MODELS = ("qwen", "llama")
# ToolQA with the few-shot agent (2026-11-26, examples/run_toolqa.py --agent react): tqr_<m>_<A|B> reruns the pilot.
# Full run (2026-11-27): tqf_<m>_<A|B>_<cond> runs all 800 easy questions under one condition, after that catalogue's
# pilot unit (same folder: the pilot's 80 rows are reused, and two units never write one condition file).
TQ_CONDITIONS = ("none", "vgc@0.8", "vgc_kind_b", "vgc@0.5", "no_desc", "random@s", "vgc_text@0.8", "last@s")
# Exp 33 (2026-11-25): iterative greedy deletion with re-scoring (examples/score_vgc_greedy.py), BFCL, 7B/8B.
# gdscore_<m>_<i> builds shard i of the deletion paths, gdbuild the vgc_greedy@τ tables, gd_<m>_<cond> evaluates.
GD_SHARDS = 6
# Exp 34 (2026-11-25): verifier-guided compression (examples/score_vgc_compress.py), MetaTool/BFCL/RoTBench, 7B/8B.
# vlscore_<m>_<i> scores shard i of the LLMLingua-2 candidates, vlbuild the vgc_ll@τ / vgc_lld@τ tables, vl_<m>_<cond> evaluates.
VL_SHARDS = 3
VL = ("vgc_ll@0.8", "vgc_ll@0.5", "vgc_lld@0.8", "vgc_lld@0.5")
VL_DATASETS = ("metatool", "bfcl", "rotbench")
GD = ("vgc_greedy@0.95", "vgc_greedy@0.9", "vgc_greedy@0.8", "vgc_greedy@0.7", "vgc_greedy@0.5")
NR22 = tuple(f"{r}{k}_vgc_kind_b" for r in ("bm25top", "dense") for k in (3, 5, 10, 20))
# Exp 16 (stage 2): VGC-CEE on Qwen 7B and Llama 8B at Exp 6's budgets; scoring by examples/score_cee.py, noisy RoTBench
# in 6 shards; ceebuild makes the vgccee@s tables (cee_matching.json); exp16gate applies the pre-stated gate
CEE = tuple(f"vgccee@{v:g}" for v in sorted({v for vs in NR_SAVINGS.values() for v in vs}))
CEE_SCORE = tuple(f"ceescore_{k}_{d}" for k in MODELS for d in ("metatool", "bfcl", "rotbench")) + tuple(
    f"ceescore_{k}_rotbench_noisy_s{i}" for k in MODELS for i in range(6))
ALL4 = ("metatool", "bfcl", "rotbench", "rotbench_noisy")


def nr_datasets(key, condition):
    """Datasets a next-round condition runs on for model `key` (empty: not run). Budget-matched conditions whose
    target the builder could not reach on a dataset (runs/vgc/<model>/next_round_matching.json) are left out there."""
    if condition.startswith(("vgcs_", "random_ns")):
        if condition.startswith("vgcs_"):
            target = float(condition.partition("@")[2])
            datasets = tuple(d for d in ALL4 if target in NR_SAVINGS[d])
        else:
            datasets = ("bfcl",) if key in LARGE else ()
        path = Path(__file__).resolve().parent.parent / "runs/vgc" / SLUGS[key] / "next_round_matching.json"
        import json
        matching = json.loads(path.read_text()) if path.exists() else {}
        return tuple(d for d in datasets if d in matching and condition in matching[d]
                     and not matching[d][condition].get("skipped"))
    if condition in NR10 + NR22:
        return ("metatool",)
    if condition in NR18:
        return ("bfcl",) if condition == "vgc_kind_b_slimopt" else ("bfcl", "rotbench", "rotbench_noisy")
    if condition in NR11:
        if key not in LARGE:
            return ()
        rot = ("rotbench", "rotbench_noisy") if condition in NR11[:3] else ()
        return rot + (("bfcl",) if key == "l70" else ())
    if condition in NR13:
        return ("rotbench", "rotbench_noisy")
    if condition in NR15:
        return ("rotbench_noisy",)
    if condition.startswith("vgccee@"):
        if key not in MODELS:
            return ()
        target = float(condition.partition("@")[2])
        path = Path(__file__).resolve().parent.parent / "runs/vgc" / SLUGS[key] / "cee_matching.json"
        import json
        matching = json.loads(path.read_text()) if path.exists() else {}
        return tuple(d for d in ALL4 if target in NR_SAVINGS[d] and d in matching and condition in matching[d]
                     and not matching[d][condition].get("skipped"))
    return ALL4


def tier1_datasets(condition, noisy=False):
    """Datasets a tier-1 condition runs on: vgc_text, and so its transfer, is reported on BFCL and RoTBench only."""
    if noisy:
        return ("rotbench_noisy",)
    return CLEAN[1:] if condition.startswith("xfer_vgc_text") else CLEAN


def units():
    """[(unit, dependencies)] in priority order: experiment 10 (scoring first, the longest chain), then tier 1.

    Tier-1 tables for the clean datasets are committed before the pool runs them; for rotbench_noisy, t1nbuild adds them
    once both models' noisy tools are scored.
    """
    out = [(f"score_{m}", ()) for m in MODELS]
    out += [(f"base_{m}_{c}", ()) for c in BASE for m in MODELS if (m, c) not in DONE_ON_MAC]
    out += [(f"vgc_{m}_{c}", (f"score_{m}",)) for c in VGC for m in MODELS]
    out += [(f"peak_{m}", ()) for m in MODELS]
    exp10 = tuple(u for u, _ in out)
    out += [("rerun", exp10), ("check", exp10 + ("rerun",))]
    t1 = [(f"t1_{m}_{c}", ()) for c in TIER1 for m in MODELS]
    t1n = [("t1nbuild", ("score_qwen", "score_llama"))] + [(f"t1n_{m}_{c}", ("t1nbuild",)) for c in TIER1 for m in MODELS]
    tier1 = tuple(u for u, _ in t1 + t1n)
    out += t1 + t1n + [("t1rerun", tier1)]
    out += [("e18stats", tier1 + ("t1rerun",))]  # E18/E20 paired tests (CPU, examples/e18_paired.py)
    for key in LARGE:  # E21: the clean datasets; VGC scoring of their tools with the same judge
        out += [(f"e21score_{key}", ())]
        out += [(f"e21base_{key}_{c}", ()) for c in BASE]
        out += [(f"e21vgc_{key}_{c}", (f"e21score_{key}",)) for c in VGC[:10]]
        out += [(f"e21peak_{key}", ())]
    # e21kbuild: vgc_kind_b and vgc_keepstruct@τ tables (examples/build_e21_kinds.py); drop_<kind> come from e21score
    out += [("e21kbuild", tuple(f"e21score_{key}" for key in E21K_MODELS))]
    out += [(f"e21k_{key}_{c}", ("e21kbuild",)) for c in E21K for key in E21K_MODELS]
    # e21ksbuild writes the 7B/8B extra tables, as e15bbuild and e11build do: those wait for it
    out += [("e21ksbuild", ("e21score_l70",))]
    out += [(f"e21ks_{key}_{c}", ("e21ksbuild",)) for c in E21KS for key in E21KS_MODELS]
    # E15b: the clean atoms re-judged by Llama-3.3-70B (same regenerations); E11: 3 sampled judgements by the same judge
    out += [(f"e15bjudge_{m}", ()) for m in MODELS]
    out += [("e15bbuild", tuple(f"e15bjudge_{m}" for m in MODELS) + ("e21ksbuild",))]
    out += [(f"e15b_{m}_{c}", ("e15bbuild",)) for c in E15B for m in MODELS]
    # E24: EASYTOOL-style rewrites by each target model, and Selective-Context (GPT-2 self-information)
    out += [("e24sc", ())] + [(f"e24rewrite_{m}", ()) for m in MODELS]
    out += [("e24build", tuple(f"e24rewrite_{m}" for m in MODELS))]
    out += [(f"e24_{m}_{c}", ("e24build",) if c == "easytool" else ("e24sc",)) for c in E24 for m in MODELS]
    out += [(f"e11judge_{m}", ()) for m in MODELS]
    out += [("e11build", tuple(f"e11judge_{m}" for m in MODELS) + ("e21ksbuild",))]
    out += [(f"e11_{m}_{c}", ("e11build",)) for c in E11 for m in MODELS]
    # E13 (MetaTool): the contrastive test by each target model, then vgc_contrast@τ
    out += [(f"e13contrast_{m}", ()) for m in MODELS] + [("e13build", tuple(f"e13contrast_{m}" for m in MODELS))]
    out += [(f"e13_{m}_{c}", ("e13build",)) for c in E13 for m in MODELS]
    out += [(f"e14_{m}_{c}", ()) for c in HIST for m in MODELS]  # tables from build_tier1 (clean) and t1nbuild (noisy)
    out += [(f"e14n_{m}_{c}", ("t1nbuild",)) for c in HIST for m in MODELS]
    # E16 opaque names (BFCL, MetaTool) and E22 BM25 retrieval (MetaTool): t3build adds their token counts
    out += [("t3build", ())]
    out += [(f"e16_{m}_{c}", ("t3build",)) for c in E16 for m in MODELS]
    out += [(f"e22_{m}_{c}", ("t3build",)) for c in E22 for m in MODELS]
    # E16 with names scrubbed from descriptions too, and E22 with a dense retriever: t3bbuild adds their token counts
    out += [("t3bbuild", ())]
    out += [(f"e16_{m}_{c}", ("t3bbuild",)) for c in E16S for m in MODELS]
    out += [(f"e22_{m}_{c}", ("t3bbuild",)) for c in E22D for m in MODELS]
    # Extensions at scale: scoring first (the longest chain), then the rewrites, then the conditions. The E18/E12 tables
    # of the large models were built by examples/build_tier1.py --models before these units were added.
    out += [(f"x10score_{key}", ()) for key in LARGE] + [(f"x24rewrite_{key}", ()) for key in LARGE]
    out += [("x24build", tuple(f"x24rewrite_{key}" for key in LARGE))]
    out += [(f"x18_{key}_{c}", ()) for c in E18 for key in LARGE]
    out += [(f"x12_{key}_{c}", ()) for c in E12 for key in LARGE]
    out += [(f"x24_{key}_{c}", ("x24build",) if c == "easytool" else ()) for c in E24 for key in LARGE]
    out += [(f"x10_{key}_{c}", ()) for c in BASE for key in LARGE]
    out += [(f"x10_{key}_{c}", (f"x10score_{key}",)) for c in VGC[:10] for key in LARGE]
    # More at scale (2026-11-10): E16 opaque names, E22 retrieval and E14 on clean RoTBench (their tables were built by
    # x24build), then E18/E12 and E14 on rotbench_noisy once x18nbuild has the large models' noisy tables
    # 2026-11-11 (Shashwat): the plain baselines and plain VGC (x10, every large model) finish before anything below
    vanilla = tuple(u for u, _ in out if u.startswith("x10_"))
    out += [(f"x16_{key}_{c}", vanilla) for c in E16 + E16S for key in LARGE]
    out += [(f"x22_{key}_{c}", vanilla) for c in E22 + E22D for key in LARGE]
    out += [(f"x14_{key}_{c}", vanilla) for c in HIST for key in LARGE]
    # E24 on rotbench_noisy for every model: EASYTOOL rewrites of the noisy tools, Selective-Context rebuilt with
    # rotbench_noisy (committed entries must be kept); the large models' easytool table comes with x18nbuild
    # The 7B/8B part runs on ICRN (2026-11-11: its 16 GiB GPU slice fits only those models), so it is not held back by
    # the large models' plain runs; x24nsc and x24nbuild (small, any GPU / CPU) stay here and feed it
    out += [(f"x24nrewrite_{key}", () if key in MODELS else vanilla) for key in SLUGS] + [("x24nsc", ())]
    out += [("x18nbuild", tuple(f"x10score_{key}" for key in LARGE) + tuple(f"x24nrewrite_{key}" for key in LARGE)
             + vanilla)]
    out += [("x24nbuild", tuple(f"x24nrewrite_{key}" for key in MODELS))]
    out += [(f"x18n_{key}_{c}", ("x18nbuild",)) for c in E18 + E12 for key in LARGE]
    out += [(f"x14n_{key}_{c}", ("x18nbuild",)) for c in HIST for key in LARGE]
    out += [(f"x24n_{key}_{c}", ("x24nsc",) if c != "easytool" else ("x18nbuild",) if key in LARGE else ("x24nbuild",))
            for c in E24 for key in SLUGS]
    # Next round (2026-11-15): every condition for every model, where nr_datasets runs it (tables already committed)
    light = (Path(__file__).resolve().parent.parent / "runs/text_baselines/light_baselines.json").exists()
    # 2026-11-15 (Shashwat): what unblocks stage 2 first (Exp 6, then 7, 13, 14), then the rest
    for c in NR6 + NR7 + NR13 + NR14:
        out += [(f"nr_{key}_{c}", ()) for key in SLUGS if nr_datasets(key, c)]
    # 2026-11-15, 22:30 CST: Exp 6, 7, 13 and 14 are done, so the two chains that hold other work back go next, ahead
    # of the remaining single evaluations (Exp 8-11): Exp 15's scoring (only an H100 takes it) and stage 2, whose gate
    # decides whether Exp 17-25 run at all.
    # Exp 15: the clean-name rebuild and judging (H100, like the other scoring), then vgc_cn@τ
    out += [(f"nr15score_{key}", ()) for key in SLUGS]
    # Stage 2 (2026-11-15, Shashwat): VGC-CEE scoring has no dependencies; its evaluation waits for ceebuild, and the
    # gate for the evaluations and Exp 6's 7B/8B budget-matched VGC
    out += [(u, ()) for u in CEE_SCORE] + [("ceebuild", CEE_SCORE)]
    cee = [f"nr_{key}_{c}" for c in CEE for key in MODELS]
    out += [(u, ("ceebuild",)) for u in cee]
    exp6 = tuple(f"nr_{key}_{c}" for c in NR6 for key in MODELS if nr_datasets(key, c))
    out += [("exp16gate", tuple(cee) + exp6)]
    out += [(f"nr_{key}_{c}", (f"nr15score_{key}",)) for c in NR15 for key in SLUGS]
    for c in (NR8 if light else ()) + NR9 + NR10 + NR11:  # NR8 once its tables exist
        out += [(f"nr_{key}_{c}", ()) for key in SLUGS if nr_datasets(key, c)]
    # Exp 32 (RQ3, 2026-11-16, Shashwat): familiarity of every clean tool for each target model (name -> description,
    # scored by the judge, so H100 like the other scoring); the analysis also reads E16's rows. Exp 30 and Exp 31 make
    # no model calls and are not units.
    out += [("exp22build", ())] + [(f"nr_{key}_{c}", ("exp22build",)) for c in NR22 for key in SLUGS]  # token counts first
    out += [("rulebuild", ())] + [(f"nr_{key}_{c}", ("rulebuild",)) for c in NR18 for key in SLUGS]
    out += [(f"exp32fam_{key}", ()) for key in SLUGS]
    out += [("tqprep", ())] + [(f"tqscore_{k}", ()) for k in TQ_MODELS]
    out += [(f"tq_{k}_{c}", ("tqprep", f"tqscore_{k}")) for c in ("A", "B") for k in TQ_MODELS]
    out += [(f"tqr_{k}_{c}", ("tqprep", f"tqscore_{k}")) for c in ("A", "B") for k in TQ_MODELS]
    out += [(f"tqf_{k}_{c}_{x}", (f"tqr_{k}_{c}",)) for x in TQ_CONDITIONS for c in ("A", "B") for k in TQ_MODELS]
    out += [("hobase", ())] + [(f"hoscore_{k}", ("hobase",)) for k in HO_MODELS]
    out += [(f"ho_{k}_{c}", ("hobase",)) for c in HO_TEXT for k in HO_MODELS]
    out += [(f"ho_{k}_{c}", (f"hoscore_{k}",)) for c in HO_VGC for k in HO_MODELS]
    out += [(f"gdscore_{k}_{i}", ()) for i in range(GD_SHARDS) for k in MODELS]
    out += [("gdbuild", tuple(f"gdscore_{k}_{i}" for i in range(GD_SHARDS) for k in MODELS))]
    out += [(f"gd_{k}_{c}", ("gdbuild",)) for c in GD for k in MODELS]
    out += [(f"vlscore_{k}_{i}", ()) for i in range(VL_SHARDS) for k in MODELS]
    out += [("vlbuild", tuple(f"vlscore_{k}_{i}" for i in range(VL_SHARDS) for k in MODELS))]
    out += [(f"vl_{k}_{c}", ("vlbuild",)) for c in VL for k in MODELS]
    out += [("exp32stats", tuple(f"exp32fam_{key}" for key in SLUGS))]
    return out


def fits(unit, gpu, memory):
    """Whether a worker on `gpu` with `memory` MiB may run `unit`: scoring on SCORING_GPU only, E21 by model size."""
    kind, _, rest = unit.partition("_")
    if kind in SCORING_KINDS and SCORING_GPU not in gpu:
        return False
    if kind == "e15bjudge":
        return memory >= LARGE["l70"][1]
    if kind in ("e21kbuild", "e21ksbuild", "x24build", "x18nbuild", "x24nbuild", "x24nsc", "ceebuild", "rulebuild", "exp22build", "exp16gate", "exp32stats", "gdbuild", "vlbuild"):  # CPU only (tables and token counts)
        return True
    if kind in ("x24nrewrite", "x24n"):  # every model; the large ones by size
        key = rest.partition("_")[0]
        return key not in LARGE or memory >= LARGE[key][1]
    if kind in ("nr", "nr15score", "exp32fam"):  # by model size, as E21
        key = rest.partition("_")[0]
        return key not in LARGE or memory >= LARGE[key][1]
    if kind in X_KINDS:
        return memory >= LARGE[rest.partition("_")[0]][1]
    if kind.startswith("e21"):
        key = rest.partition("_")[0]
        return key not in LARGE or memory >= LARGE[key][1]
    return True


def extra_files(model, stems=("compressed_tools_extra", "token_counts_extra")):
    """runs/vgc/<model>/<stem>.json and every further shard there is now (<stem>2.json, ...; vgc/shards.py)."""
    folder = Path(__file__).resolve().parent.parent / "runs" / "vgc" / model
    out = []
    for stem in stems:
        pattern = re.compile(re.escape(stem) + r"([2-9]|[1-9]\d+)?\.json")
        found = sorted((int(m.group(1) or 1), p.name) for p in folder.glob(f"{stem}*.json")
                       for m in [pattern.fullmatch(p.name)] if m)
        out += [f"runs/vgc/{model}/{name}" for _, name in found] or [f"runs/vgc/{model}/{stem}.json"]
    return out


def unit_paths(unit):
    """The files a unit writes, to commit when it finishes."""
    kind, _, rest = unit.partition("_")
    key, _, condition = rest.partition("_")
    model = SLUGS.get(key)
    meta = [f"runs/baselines/{model}/run_meta.json"]
    if kind in ("e21base", "e21vgc"):
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in CLEAN] + meta
    if kind == "e21kbuild":
        return [f for k in E21K_MODELS for f in extra_files(LARGE[k][0])]
    if kind in ("e21k", "e21ks"):
        return [f"runs/baselines/{model}/bfcl/{condition}.jsonl"] + meta
    if kind == "e21ksbuild":
        return [f for k in E21KS_MODELS for f in extra_files(SLUGS[k])]
    if kind == "e21score":
        return [f"runs/vgc/{model}"]
    if kind == "e21peak":
        return [f"runs/peakedness/{model}.jsonl"]
    if kind in ("base", "vgc"):
        return [f"runs/baselines/{model}/rotbench_noisy/{condition}.jsonl"] + meta
    if kind in ("e16", "e22"):
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl"
                for d in (("bfcl", "metatool") if kind == "e16" else ("metatool",))] + meta
    if kind == "t3bbuild":
        return ([f for m in MODELS.values() for f in extra_files(m, ("token_counts_extra",))]
                + ["runs/vgc/e16_scrub.json", "runs/text_baselines/dense_retrieval.json"])
    if kind == "t3build":
        return [f for m in MODELS.values() for f in extra_files(m, ("token_counts_extra",))]
    if kind == "e13":
        return [f"runs/baselines/{model}/metatool/{condition}.jsonl"] + meta
    if kind == "e13contrast":
        return [f"runs/vgc/{model}/contrast.jsonl"]
    if kind == "e13build":
        return [f for m in MODELS.values() for f in extra_files(m)]
    if kind == "e24sc":
        return ["runs/text_baselines"]
    if kind == "e24rewrite":
        return [f"runs/vgc/{model}/easytool.jsonl"]
    if kind == "e24build":
        return [f for m in MODELS.values() for f in extra_files(m)]
    if kind in ("e15b", "e11", "e24"):
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in CLEAN] + meta
    if kind in ("e15bjudge", "e11judge"):
        return [f"runs/vgc/{model}/scores_{'j70b' if kind == 'e15bjudge' else 'k3'}.jsonl"]
    if kind in ("e15bbuild", "e11build"):
        return [f for m in MODELS.values() for f in extra_files(m)] + ["runs/vgc/judge_agreement.json"]
    if kind in ("e14", "e14n"):
        return [f"runs/baselines/{model}/{'rotbench_noisy' if kind == 'e14n' else 'rotbench'}/{condition}.jsonl"] + meta
    if kind in ("t1", "t1n"):
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in tier1_datasets(condition, kind == "t1n")] + meta
    if kind == "score":
        return [f"runs/vgc/{model}"]
    if kind == "peak":
        return [f"runs/peakedness/{model}.jsonl"]
    if kind == "t1nbuild":
        return [f for m in MODELS.values() for f in extra_files(m) + [f"runs/vgc/{m}/tier1_matching.json"]]
    if kind == "e18stats":
        return ["runs/baselines/e18_paired.csv", "runs/baselines/e20_matched.csv", "runs/baselines/e13_matched.csv",
                "runs/baselines/e21_matched.csv"]
    if kind in ("rerun", "t1rerun"):
        return ["runs/baselines"]
    if kind == "x10score":
        return [f"runs/vgc/{model}"]
    if kind == "x10":
        return [f"runs/baselines/{model}/rotbench_noisy/{condition}.jsonl"] + meta
    if kind in ("x18", "x12", "x24"):
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in CLEAN] + meta
    if kind == "x16":
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in ("bfcl", "metatool")] + meta
    if kind == "x22":
        return [f"runs/baselines/{model}/metatool/{condition}.jsonl"] + meta
    if kind == "x14":
        return [f"runs/baselines/{model}/rotbench/{condition}.jsonl"] + meta
    if kind == "x24nrewrite":
        return [f"runs/vgc/{model}/easytool.jsonl"]
    if kind == "x24nsc":
        return ["runs/text_baselines"]
    if kind == "x24nbuild":
        return [f for m in MODELS.values() for f in extra_files(m) + [f"runs/vgc/{m}/tier1_matching.json"]]
    if kind in ("x18n", "x14n", "x24n"):
        return [f"runs/baselines/{model}/rotbench_noisy/{condition}.jsonl"] + meta
    if kind == "nr":
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in nr_datasets(key, condition)] + meta
    if kind == "ceescore":
        d, _, shard = rest.partition("_")[2].rpartition("_s") if "_s" in rest.partition("_")[2] else (rest.partition("_")[2], "", "")
        return [f"runs/vgc/{model}/cee_harm_{d}" + (f".s{shard}of6" if shard else "") + ".jsonl"]
    if kind == "ceebuild":
        return [f for m in MODELS.values() for f in extra_files(m) + [f"runs/vgc/{m}/cee_matching.json"]]
    if kind == "rulebuild":
        return [f for m in SLUGS.values() for f in extra_files(m) + [f"runs/vgc/{m}/rule_only_savings.json"]]
    if kind == "exp22build":
        return [f for m in SLUGS.values() for f in extra_files(m, ("token_counts_extra",))]
    if kind == "tqprep":
        return ["runs_toolqa/prep.json"]
    if kind == "tqscore":
        return [f"runs_toolqa/vgc/{model}", f"runs_toolqa/catalogues/{model}"]
    if kind == "tq":
        return [f"runs_toolqa/baselines/{model}/toolqa_{condition}"]
    if kind == "tqr":
        return [f"runs_toolqa/fewshot/{model}/toolqa_{condition}"]
    if kind == "tqf":
        return [f"runs_toolqa/fewshot/{model}/toolqa_{condition[0]}/{condition[2:]}.jsonl"]
    if kind == "hobase":
        return ["data_heldout/baselines"]
    if kind == "hoscore":
        return [f"runs_heldout/vgc/{model}"]
    if kind == "ho":
        return [f"runs_heldout/baselines/{model}/bfcl/{condition}.jsonl", f"runs_heldout/baselines/{model}/run_meta.json"]
    if kind == "vlscore":
        return [f"runs/vgc/{model}/compress/s{condition}of{VL_SHARDS}.jsonl"]
    if kind == "vlbuild":
        return [f for m in MODELS.values() for f in extra_files(m) + [f"runs/vgc/{m}/compress_stats.json"]]
    if kind == "vl":
        return [f"runs/baselines/{model}/{d}/{condition}.jsonl" for d in VL_DATASETS] + meta
    if kind == "gdscore":
        return [f"runs/vgc/{model}/greedy/bfcl.s{condition}of{GD_SHARDS}.jsonl"]
    if kind == "gdbuild":
        return [f for m in MODELS.values() for f in extra_files(m) + [f"runs/vgc/{m}/greedy_stats.json"]]
    if kind == "gd":
        return [f"runs/baselines/{model}/bfcl/{condition}.jsonl"] + meta
    if kind == "exp16gate":
        return ["runs/analysis/exp16_gate.csv", "runs/analysis/exp16_gate.txt"]
    if kind == "exp32fam":
        return [f"runs/vgc/{model}/familiarity_gen.jsonl", f"runs/vgc/{model}/familiarity.jsonl"]
    if kind == "exp32stats":
        return ["runs/analysis/exp32_familiarity.csv", "runs/analysis/exp32_familiarity.md",
                "runs/analysis/exp32_familiarity_tools.csv"]
    if kind == "nr15score":
        return [f"runs/vgc/{model}/regenerations_cn.jsonl", f"runs/vgc/{model}/scores_cn.jsonl"] + extra_files(model)
    if kind == "x18nbuild":
        return [f for k in LARGE for f in extra_files(LARGE[k][0]) + [f"runs/vgc/{LARGE[k][0]}/tier1_matching.json"]]
    if kind == "x24rewrite":
        return [f"runs/vgc/{model}/easytool.jsonl"]
    if kind == "x24build":
        return [f for k in LARGE for f in extra_files(LARGE[k][0]) + [f"runs/vgc/{LARGE[k][0]}/tier1_matching.json"]]
    return []


def job_state(job):
    """(state, restarts) of a Slurm job, or (None, None) when Slurm no longer knows it."""
    try:
        text = subprocess.run(["scontrol", "-o", "show", "job", job], capture_output=True, text=True).stdout
    except OSError:
        return None, None
    fields = dict(w.split("=", 1) for w in text.split() if "=" in w)
    return fields.get("JobState"), fields.get("Restarts")


def main(argv) -> int:
    pool, command, args = Path(argv[0]), argv[1], argv[2:]
    for sub in ("claims", "done", "failed"):
        (pool / sub).mkdir(parents=True, exist_ok=True)
    with (pool / "pool.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        done = {p.name for p in (pool / "done").iterdir()}
        failures = {p.name: len(p.read_text().splitlines()) for p in (pool / "failed").iterdir()}
        if command == "claim":
            job, restarts, gpu = args[:3]
            memory = int(float(args[3])) if len(args) > 3 else 0
            lane = args[4] if len(args) > 4 else "A"  # packed workers (PACK=1) run lanes A and B in one job
            small = len(args) > 5 and args[5] == "small"  # lane B: next-round and VGC-CEE scoring units of the 7B/8B models only
            # 2026-11-26: four lanes on one H100 ran the judge's runner out of GPU memory (failed scorings were kept
            # as score 0). Lanes C and D of workers already queued get no unit; one extra lane (B) at most.
            if lane in ("C", "D"):
                return 0
            for unit, deps in units():
                # extra lanes: 7B/8B units only (next round, VGC-CEE scoring, and since 2026-11-25 every kind of
                # Exp 26, ToolQA, Exp 33 and Exp 34, which only use the 7B/8B models)
                if small and not ((unit.startswith(("nr_", "ceescore_")) and unit.split("_")[1] in MODELS)
                                  or unit.split("_")[0] in SMALL_KINDS):
                    continue
                if unit in done or failures.get(unit, 0) >= MAX_FAILURES or not all(d in done for d in deps):
                    continue
                if (pool / "offloaded" / unit).exists():  # run elsewhere (examples/offload_worker.sh), marked done here
                    continue
                if not fits(unit, gpu, memory):
                    continue
                claim = pool / "claims" / unit
                if claim.exists():
                    holder, held_restarts, held_lane = (claim.read_text().split() + ["", "", "A"])[:3]
                    state, now_restarts = job_state(holder)
                    if state == "RUNNING" and now_restarts == held_restarts \
                            and (holder, held_restarts, held_lane) != (job, restarts, lane):
                        continue  # held by a live worker, or by this job's other lane
                claim.write_text(f"{job} {restarts}\n" if lane == "A" else f"{job} {restarts} {lane}\n")
                print(unit)
                return 0
            return 0
        unit = args[0] if args else None
        if command == "done":
            (pool / "done" / unit).touch()
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "release":
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "fail":
            with (pool / "failed" / unit).open("a") as stream:
                stream.write(" ".join(args[1:]) + "\n")
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "paths":
            print(" ".join(unit_paths(unit)))
        elif command == "remaining":  # how many units of these kinds are not done (and not given up)
            kinds = set(args)
            print(sum(1 for u, _ in units() if u.partition("_")[0] in kinds and u not in done
                      and failures.get(u, 0) < MAX_FAILURES))
        elif command == "large":  # units left (not done, not given up) that a 48 GB A40 cannot run: keep H100s coming
            print(sum(1 for u, _ in units() if u not in done and failures.get(u, 0) < MAX_FAILURES
                      and not fits(u, "NVIDIA A40", 46068)))
        elif command == "datasets":  # the datasets a tier-1 unit runs on
            kind, _, rest = unit.partition("_")
            if kind == "nr":
                key, _, condition = rest.partition("_")
                print(" ".join(nr_datasets(key, condition)))
            else:
                print(" ".join(tier1_datasets(rest.partition("_")[2], kind == "t1n")))
        elif command == "status":
            names = [u for u, _ in units()]
            stuck = [u for u in names if u not in done and failures.get(u, 0) >= MAX_FAILURES]
            claims = sorted(p.name for p in (pool / "claims").iterdir())
            print(f"{len(done)}/{len(names)} done, {len(claims)} claimed {claims}, gave up on {stuck}")
            return 0 if len(done) + len(stuck) < len(names) else 1
        else:
            raise SystemExit(f"unknown command {command}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
