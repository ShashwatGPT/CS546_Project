# Campus Cluster: finishing experiment 10 (noisy RoTBench)

**Mixed setting, by the user's decision (2026-10-28).** The Mac's rows are kept. Campus Cluster runs only what the Mac
had not finished, and writes it into the normal `runs/` root, next to them:

| Finished on the Mac (kept) | Run on Campus Cluster |
|---|---|
| Qwen `rotbench_noisy`: `none`, `first@0.75/0.5/0.25`, `last@0.75/0.5/0.25`, `llmlingua2@0.75/0.5` (1,225 rows each) | Qwen `llmlingua2@0.25`, `no_desc`; Llama all 11 baselines |
| VGC atom scores of every clean tool (`runs/vgc/<model>/`) | VGC scoring of the noisy tools only (already scored tools are reused); compress and token counts over all datasets, with the clean outputs checked byte-identical before the unit counts as done |
| Name peakedness of every clean tool | Peakedness of the noisy tools |
| | 13 VGC conditions per model; then failed rows (e.g. Qwen `last@0.5`, `rotbench_heavy_57`) dropped and rerun |

The software is pinned in [environment.lock.campuscluster.json](../environment.lock.campuscluster.json): Ollama
0.40.8 with the Mac's server settings, the same model digests for Qwen and Llama, Python and package versions, the
tokenizer revisions. Every worker checks it with
`python3 examples/check_environment.py --lock environment.lock.campuscluster.json`. The hardware differs from the Mac's
and varies between units: any GPU of at least 40 GB (H100, H200, A100, A40, RTX A6000) in `IllinoisComputes-GPU` or
`secondary`. VGC scoring runs on H100 only, so each model's noisy atoms are all judged on one GPU type. Each condition's
node, job, partition and GPU are in `runs/baselines/<model>/run_meta.json` (`slurm`) and in the unit's log in
`logs/units/`.

Other differences from the Mac rows:

- The judge for the noisy atoms is `qwen3.5:4b-nvfp4` on Ollama's MLX CUDA runner. The clean atoms were judged on the
  Mac by `qwen3.5:4b` (nvfp4, MLX runner on Metal, digest `7f3251fa…`). On Linux the plain tag resolves to a Q4_K_M
  GGUF (`d8b0f5e9…`), so the nvfp4 tag (`61aa3858…`) was used, the closest build. Before any atom is judged, each
  scoring unit runs a smoke test on 2 tools and logs the verdicts.
- Python 3.9.25 (`/usr/bin/python3`, RHEL 9.8) runs the experiment. `.venv-baselines` has the same pinned packages;
  torch 2.14.1 is the PyPI Linux wheel, a CUDA build, used only for tokenizers here.

## How

| Piece | Where |
|---|---|
| Ollama 0.40.8 | GitHub release tarballs `ollama-linux-amd64.tar.zst` + `ollama-linux-amd64-mlx.tar.zst` (sha256 in the lock), unpacked in user space; models in `$OLLAMA_MODELS` on scratch |
| Workers | `examples/campuscluster_worker.sbatch`: 1 GPU, 4 h limit, requeued if preempted, its own `ollama serve` on a free port. It claims units (`examples/campuscluster_pool.py`; state in `/scratch/sg129/vgc-pool`, flock on Lustre), runs them, commits each unit's own files, and stops claiming with < 25 min left. While units remain it keeps 6 workers pending on any allowed GPU plus 2 on secondary H100s for scoring |
| Units | `examples/campuscluster_unit.sh <unit>`: `score_<m>` (H100 only), 13 `base_<m>_<cond>`, 26 `vgc_<m>_<cond>` (after `score_<m>`), `peak_<m>`, then `rerun` and `check`: 45 in all, no two write the same file |
| Resume | Condition rows are checkpointed one per line, flushed, in `<cond>.rows.tmp` (git-ignored) and kept by the next run; scoring and peakedness skip finished tools; a line cut by a killed job is dropped (`repair_tail`). A claim whose job stopped running or was requeued is taken over; a unit cut by the time limit is released |

```sh
bash examples/campuscluster_worker.sbatch --top-up                # from the repo root: fill the pending pool
python3 examples/campuscluster_pool.py /scratch/sg129/vgc-pool status
grep -h "rotbench_noisy/" runs_campuscluster/logs/units/*.log     # one line per finished condition
```

A unit that fails three times is given up (`/scratch/sg129/vgc-pool/failed/<unit>`) and needs a look.

A worker whose Ollama finds no CUDA GPU claims nothing and exits; its node goes into
`/scratch/sg129/vgc-pool/bad_nodes` and later workers are submitted with `--exclude`. The first two workers
(2026-10-28, jobs 11887982 and 11887983) landed on ccc0390 and ccc0388, HGX A100 nodes (feature
`AE7763_100g_512G_A100`) where the NVSwitch fabric manager had failed and `cuInit` found no device. Ollama fell back to
the CPU, and the runs were stopped after 8 rows per condition. Those rows were deleted; the CPU produced no row in
`runs/`. That node feature is no longer requested.

Edit `examples/campuscluster_unit.sh` only by writing a new file and renaming it over the old one (`mv`). zsh reads a
script as it runs, so an edit in place reaches units already running: on 2026-10-29 one finished unit
(`vgc_qwen_vgc@0.95`) hit a parse error that way after its rows were written. It was claimed again, found its rows done
and was committed; the pool keeps the one failure on record.

Some replies fail the same way on every rerun: the model repeats itself at temperature 0 until Ollama aborts the reply
(HTTP 500, `{"error":"prediction aborted, token repeat limit reached"}`, reproduced on 2026-10-29 for Llama `last@0.75`
`rotbench_union_60` and `llmlingua2@0.75` `rotbench_slight_60`). Since then the row's error carries Ollama's reason. The
rerun units drop and rerun failed rows up to three times but keep rows with that reason (`drop_failed_rows.py --keep`),
and the check does not count them: they stay in the files, scored as wrong answers. The first `rerun` gave up after
three tries on 2026-10-29, because a rerun whose only rows fail again exits 1; it had dropped the failed rows of 11
files first, which were restored from git (nothing was committed) before it was queued again.
The second `rerun` (jobs 11904047, 11904265) also went wrong: one `run_baselines.py` call ran all 26 conditions, so a
condition whose only rerun row failed again stopped it before the later conditions, and the loop over models had grown
E21's models, so it scored Qwen 14B `none` and `first@*` on rotbench_noisy (committed in 44b6479; not part of any plan)
before its time ran out. The next job found nothing left to drop and stopped, leaving 10 rows missing from 9 files, and
the check failed three times. Since then rerun and check use only experiment 10's 48 files (`E10FILES`), run one
condition per call, and retry until the check passes.

Why not only IllinoisComputes-GPU (ag175-ic's allocation): job priority there is queue age plus partition only
(fair-share weight 0), and about 125 GPU jobs, many of them multi-day, are pending ahead, so a new 1-GPU job was
estimated to start on Nov 14, even with a 2 h limit. Workers ask for both partitions and start wherever a GPU frees
first. `ic-express` has only 20 GB MIG slices, and `scavenger` is preemptible with a different GPU mix.

Each finished unit commits its own files and its log under `.git/campuscluster.lock`. Rebuilding the summaries
(`summarize_baselines.py`, `plot_baselines.py`, `summarize_vgc.py`) took about 8 min per commit by 2026-10-30, longer
than most units, while the other workers waited for the lock. Since then a worker rebuilds them only when the last
rebuild (`$POOL/summaries.stamp`) is over an hour old, and after the last unit. Between rebuilds, `runs/baselines/summary.*`
can lag the result files by up to an hour. H100 workers stay pending while any unit an A40 cannot run remains
(`campuscluster_pool.py <pool> large`: scoring, and the 70B units of E21, E15b and E11), not only while scoring remains.

E21 follow-up (2026-10-30), BFCL: `examples/e21_deleted_by_kind.py` (no model calls) writes
`runs/vgc/e21_deleted_by_kind.csv` and `e21_top_templates.csv`; `examples/build_e21_kinds.py` (pool unit `e21kbuild`)
builds `vgc_kind_b` and `vgc_keepstruct@0.8/0.5` (no enum, enum value or default deleted, nor an optional property that
holds one) for Qwen 14B/32B; 16 units `e21k_<q14|q32>_<cond>` run those and the five `drop_<kind>` on BFCL.
`examples/e18_paired.py` also writes `e13_matched.csv` and `e21_matched.csv`; every matched row has `interpolated`.
keepstruct for Qwen 7B, Llama 8B and Llama 70B (BFCL only; RoTBench has no enum or default atoms, so keepstruct is
plain VGC there): `e21ksbuild` (`build_e21_kinds.py --keepstruct-only`) and 6 units `e21ks_<qwen|llama|l70>_<cond>`;
e15bbuild and e11build wait for e21ksbuild (same extra-table files). `e21_matched.csv` now has `comparison`
(`cross_model`: against the small model's curve; `own_curve`: keepstruct against the model's own vgc curve at
keepstruct's saving) and `ref_method`.

## Tier 1 of TODOs.md 3b, queued after experiment 10

`examples/build_tier1.py` (CPU, no model calls) builds the control schemas from the stored scores into
`runs/vgc/<model>/compressed_tools_extra.json` and `token_counts_extra.json`, read by run_baselines next to
`compressed_tools.json` (which `score_vgc.py --phase compress` rewrites, so the extra tables live apart and the Mac's
files stay untouched). `tier1_matching.json` has each control's target and achieved schema saving per dataset.

| Condition | Experiment | What |
|---|---|---|
| `random@τ_s{0,1,2}` | E18 | random deletable atoms (seeded per tool), VGC's parent/child rules, saving matched to `vgc@τ` per dataset (≤ 0.1 pp on the clean datasets; the build fails above 0.5 pp) |
| `inverse@τ` | E18 | lowest-scored atoms first, same matching |
| `xfer_vgc@τ`, `xfer_vgc_text@τ` | E20 | the other model's VGC schemas (`vgc_text` on BFCL and RoTBench only) |
| `vgc_kind_a`, `vgc_kind_b` | E12 | descriptions at τ 0.5 / 0.8, parameter descriptions at 0.9, enums, defaults and optional properties never |

τ ∈ {0.95, 0.8, 0.5}. Pool units: 40 `t1_<m>_<cond>` on metatool, bfcl and rotbench; `t1nbuild` (after both noisy
scoring units) and 40 `t1n_<m>_<cond>` on rotbench_noisy; `t1rerun`. E15: `examples/build_e15_sheet.py` wrote
`runs/labels/e15_sheet.csv`, 200 of Qwen's clean atoms, 8 from each of 25 kind × score-bin strata, with empty label
columns for two annotators.

Extra tables in shards (2026-10-30): `runs/vgc/<model>/compressed_tools_extra.json` (7B/8B) reached 80 MB, near
GitHub's 100 MB limit. `vgc/shards.py`: run_baselines reads every `compressed_tools_extra*.json` and
`token_counts_extra*.json` shard in numeric order (`extra.json`, `extra2.json`, ...) and fails if a condition (for
counts, a dataset/condition) is in two shards. build_tier1 and build_e21_kinds keep each condition in its shard, rewrite
only shards that change, and put new conditions in the newest shard, or a new one once it would pass 80 MB. Existing
files are unchanged. `pool paths` lists every shard. Workers submitted from now on check before each push: a tracked
file over 95 MB in HEAD prints `PUSH REFUSED` and nothing is pushed.

Noise floor (2026-10-30, no model calls): `examples/noise_floor.py` rebuilds every row's prompt as run_baselines does,
hashes it, and pairs conditions of one model and dataset whose prompts for a task are byte-identical (E14's hist_* on
tasks whose called tools VGC leaves alone, τ points or vgc/vgc_text tables that coincide, ...). Writes
`runs/baselines/noise_floor.csv` (per condition pair: where each ran from run_meta, setting same_node / different_node /
mac / mac_vs_cluster / mixed, n_identical, flips of the main metric, replies_differ, server_tokens_differ as a check,
acc and diff) and `noise_floor_summary.csv` (pooled per model, dataset and setting; pairs share tasks).

Uncommitted units (2026-10-30): two jobs hit the time limit while they waited for the commit lock, after their unit
was marked done (e14n_llama_hist_vgc@0.5, e22_qwen_bm25top10; committed by hand in 91391a6). Workers submitted from now
on mark a unit in `$POOL/uncommitted/` before waiting; each commit takes every marked unit's files, and a marker goes
once its unit's files are tracked and clean.

E16 (2026-10-30): `examples/e16_opaque.py` writes `runs/baselines/e16_opaque.csv` (Qwen 7B, Llama 8B; BFCL arguments,
MetaTool selection): what opaque names cost uncompressed, and VGC's drop with opaque names against its drop with real
names at each τ (difference of differences, sign-flip p, Holm over the 24 drop rows).

E15b (2026-10-31): `examples/e15b_judge.py` writes `runs/baselines/e15b_judge.csv`: each <method>_j70b@τ (built on the
Llama-3.3-70B judge's scores) against <method>@τ (the Qwen 4B judge's) at the same τ, and against the model's own
<method> curve interpolated at the j70b arm's saving (matched; Holm over the matched rows). The judges' agreement on the
atoms is in `runs/vgc/judge_agreement.json`.

E11 (2026-11-01): `examples/e11_k3.py` writes `runs/baselines/e11_k3.csv` (vgc_k3@τ, built on the mean of 3 sampled
judgements, against vgc@τ at the same τ and against the own vgc curve at vgc_k3's saving; Holm over the matched rows)
and `runs/baselines/e11_k3_savings.csv` (each grid's savings and its number of distinct savings). The pool finished
2026-11-01 (330/330 units).

E22 (2026-11-01): `examples/e22_retrieval.py` writes `runs/baselines/e22_retrieval.csv` (MetaTool selection): per
condition accuracy, schema tokens, saving against none, recall@k of the rebuilt retrieved set and accuracy on hit / missed
tasks; each retriever with VGC against the retriever alone (paired diff on all and on hit tasks, McNemar, Holm, extra
saving in tokens and %); each retriever against none.

E24 and E12 at matched savings (2026-11-09): `examples/e24_matched.py` writes `runs/baselines/e24_matched.csv`:
easytool and selective_context@r (E24) and vgc_kind_a/b (E12) against the model's own vgc (and vgc_text) curve
interpolated at the arm's saving; Holm within each family over the vgc rows. From 2026-11-09 results are pushed to
the branch `shashwat_runs` (created from shashwat_baselines at 9fee7c7).

## Status 2026-11-09 15:25 CST (scale extensions)

338 / 454 pool units done: 8 of the 124 extension units, all committed by the workers and pushed to `shashwat_runs`.
- Done: x24rewrite (EASYTOOL rewrites) for q14, q32 and l70; x18 random@0.95 for s0 and s1 on q14 and q32, and s0 on l70.
- Running: x18_l70_random@0.95_s1, x18_q14_random@0.95_s2, x24build (the EASYTOOL tables for the large models). Their
  partial files in the working tree are committed by the workers when each unit finishes.
- Queue (secondary only): 3 workers running, 6 pending (including 2 H100).
- Early fix: the 6 regular-GPU workers first failed their environment check because environment.lock.campuscluster.json
  still expected the branch shashwat_baselines; fixed in eb305c4, no unit lost.
- Worker commits for these units were titled "Noisy RoTBench (Campus Cluster): ..." whatever the unit; from now on
  they read "Campus Cluster units: ...".
- Preliminary (no paired tests yet; random@0.95 is matched to vgc@0.95's deletions) accuracy, vgc@0.95 vs random s0/s1:
  q14 BFCL 0.890 vs 0.887/0.875; q32 BFCL 0.910 vs 0.917/0.907; l70 BFCL 0.913 vs 0.875 (s0 only). MetaTool and RoTBench
  are within about 2 points everywhere. The full E18-at-scale analysis is run when all seeds and τ are in.

## E18 at scale (2026-11-09, runs/baselines/e18_scale.csv, examples/e18_scale.py)

All 36 x18 units are in. The E18 pairs on Qwen2.5-14B, Qwen2.5-32B and Llama-3.3-70B, clean datasets only (rotbench_noisy
is skipped until its runs land; Holm's correction is then over 36 instead of 27 rows per family, so p_holm will change).
Direct pairs at matched deletions, no saving_flag set, nothing interpolated.
- BFCL arguments: VGC beats random and lowest-score-first on Llama-3.3-70B at every τ (vs random +3.3/+4.1/+4.8 pts at
  τ 0.95/0.8/0.5, Holm 0.058/0.029/0.003; vs inverse +4.8/+6.2/+7.0, Holm 0.030/0.002/0.0003), and on Qwen2.5-14B at
  low τ (vs random +2.6 at 0.8 and +3.9 at 0.5, Holm 0.86 and 0.07; vs inverse +6.2 at 0.5, Holm 0.005). Qwen2.5-32B:
  no difference (all within 1.2 pts, Holm 1).
- MetaTool selection and RoTBench cf: no Holm-significant row for any model; MetaTool diffs within 1.7 pts, RoTBench
  within 4 pts with wide intervals.

## E12 and E24 at scale (2026-11-10, runs/baselines/e24_matched.csv)

All 22 x12/x24 units are in; e24_matched.csv now has 161 rows (65 for the 7B/8B, unchanged). Holm's correction is now
within each family separately for the 7B/8B and the large models (5811800), so the 7B/8B p_holm are as before.
Each arm against the model's own vgc curve at the arm's saving (interpolated; Holm over the large models' vgc rows):
- E12, kind-aware VGC: beats plain VGC on BFCL for every large model (kind_a/kind_b: Qwen 14B +6.3/+6.1, Qwen 32B
  +7.0/+6.5, Llama 70B +5.3/+3.7 pts; Holm 0.002 each). Against vgc_text the gain is 1-1.6 pts. MetaTool and RoTBench:
  no difference.
- E24, EASYTOOL rewrite: Llama 70B MetaTool +5.2 pts (Holm 0.003); Qwen 14B BFCL +2.8 (Holm 0.006), unlike the 7B/8B
  where EASYTOOL lost on BFCL. Other cells not significant.
- E24, Selective-Context: Llama 70B MetaTool +4.0 at r=0.75 and +5.3 at r=0.5 (Holm 0.003, 0.006); BFCL no difference
  from vgc, but below vgc_text at r=0.5/0.25 (Qwen 14B -3.4/-5.4, Qwen 32B -2.9/-4.1 pts; unadjusted p <= 0.002).
- Skipped (saving outside the own curve): selective_context@0.25 on RoTBench for all three, and on MetaTool for Llama 70B.

## More at scale, and E24 on noisy RoTBench (2026-11-10; 48bff57, bae7873)

157 more pool units (611 in all), secondary only:
- x16 (E16 opaque names, BFCL + MetaTool), x22 (E22 BM25/dense retrieval, MetaTool), x14 (E14 hist_*, RoTBench) for Qwen
  14B/32B and Llama 70B: 69 units, tables from x24build, no dependencies.
- x18nbuild (the large models' rotbench_noisy tables, after x10score_* and their noisy EASYTOOL rewrites), then x18n
  (E18 + E12 on rotbench_noisy, 42) and x14n (E14 on rotbench_noisy, 18).
- E24 on rotbench_noisy for all five models (prior methods were never run there): x24nrewrite_<m> (EASYTOOL rewrites of
  the 6,016 noisy tools), x24nsc (Selective-Context rebuilt with rotbench_noisy), x24nbuild (the 7B/8B tables), x24n (20).
- Every rebuild runs examples/check_tables_kept.py: an entry already committed that changes fails the unit.
Completeness check (2026-11-10): base, prior and VGC conditions are complete on the clean datasets for all five models
(MetaTool vgc_text only for the large models, by design); every file has every task; the 30 failed rows are all "token
repeat limit reached".
