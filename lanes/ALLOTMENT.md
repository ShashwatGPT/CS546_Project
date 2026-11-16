# Division of the CS546 runs (AnalysisVGC 10.3)

Written by the coordinator (Campus Cluster session), 2026-11-16 00:40Z. One owner per unit. "CC" is Campus Cluster.
7B/8B = Qwen2.5-7B, Llama-3.1-8B; large = Qwen2.5-14B/32B, Llama-3.3-70B. Unit names are those of
`examples/campuscluster_pool.py`; the pool on Campus Cluster is the source of truth for what is done.

## By experiment

| Exp | What | Units left | Owner |
|---|---|---|---|
| 1–6, 28 | done | 0 | — |
| 7 | kind-aware τ curve (`vgc_kind_d03/d06/d07`) | 3 (large) | CC |
| 13 | `vgc_kind_b_dropopt` | 4 (Llama 8B, large) | CC (running) |
| 14 | `random_ns@τ_s<k>` on BFCL | 18 (large) | CC |
| 8 | r = 0.9 baselines (`last`, `llmlingua2`, `selective_context`) | 15 | 7B → Atharva_ICRN (3), 8B → Ishwar_ICRN (3), large → CC (9) |
| 9 | `easytool_last@0.75/0.5` | 10 | 7B/8B → Anushka_ICRN (4), large → CC (6) |
| 10 | retrieval k = 3/20/40 (`bm25top`, `dense`), MetaTool | 30 | BM25 7B → Atharva_ICRN (3), BM25 8B → Ishwar_ICRN (3), dense 7B/8B → Anushka_ICRN (6), large → CC (18) |
| 11 | `drop_<kind>` | 11 (large) | CC |
| 15 | clean-name rebuild: scoring `nr15score_<m>` (H100), then `vgc_cn@0.8/0.5` | 5 + 10 | scoring → CC; 7B/8B `vgc_cn` (4) → lanes once the scoring is pushed (allotment 2); large → CC |
| 16 | VGC-CEE pilot: `ceescore_*` (18), `ceebuild`, `vgccee@s` (14), gate | 34 | scoring, build, gate → CC; the 14 `vgccee@s` evaluations → lanes once `ceebuild` is pushed (allotment 2). Scoring shards may move to a lane that has finished its queue and run cleanly |
| 17–25 | only if the Exp 16 gate passes | not in the pool yet | 7B/8B evaluations → lanes; scoring, builds, large → CC |
| 26, 27 | held-out catalogue; CPU analysis | not in the pool yet | CC |

## Allotment 1 (2026-11-16 00:40Z): 22 units, all 7B/8B, no dependencies

| Lane | Units | Backup |
|---|---|---|
| Atharva_ICRN | `nr_qwen_bm25top3`, `nr_qwen_bm25top20`, `nr_qwen_bm25top40`, `nr_qwen_last@0.9`, `nr_qwen_llmlingua2@0.9`, `nr_qwen_selective_context@0.9` | CC from 2026-11-16 18:00Z if no check-in |
| Ishwar_ICRN | `nr_llama_bm25top3`, `nr_llama_bm25top20`, `nr_llama_bm25top40`, `nr_llama_last@0.9`, `nr_llama_llmlingua2@0.9`, `nr_llama_selective_context@0.9` | CC from 2026-11-16 18:00Z if no check-in |
| Anushka_ICRN | `nr_qwen_dense3`, `nr_qwen_dense20`, `nr_qwen_dense40`, `nr_qwen_easytool_last@0.75`, `nr_qwen_easytool_last@0.5`, `nr_llama_dense3`, `nr_llama_dense20`, `nr_llama_dense40`, `nr_llama_easytool_last@0.75`, `nr_llama_easytool_last@0.5` | CC from 2026-11-16 18:00Z if no check-in |

About 4 to 5 hours of an ICRN slice per lane. After check-in: a lane silent for 6 hours with units waiting loses the
units it has not started.

## Why this split

- An ICRN slice has about 16 GiB, so only the 7B/8B models fit; the large models, the H100 scoring and the builds
  (which need the venv and Hugging Face files) stay on Campus Cluster.
- The lanes get short, independent, resumable units first (a result every 10 to 90 minutes), so a lane is proven by
  its calibration and first unit before anything long depends on it.
- Campus Cluster's 7B/8B time goes to the Exp 16 scoring, which the rest of the D track waits on.

## Log

- 2026-11-16 00:40Z: branches created from `shashwat_runs`; allotment 1.
