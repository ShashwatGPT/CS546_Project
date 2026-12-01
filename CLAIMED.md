# Claimed runs

Who is running what, so two people (or two AI sessions) never run the same unit on the shared Campus Cluster
allocations. **Claim before you start; mark done when the result files are pushed.** The runs to claim are listed in
`HANDOFF.md` (sections 2, 3b and 3c).

## How to claim

1. `git pull` on `shashwat_runs`, then add one row per unit to the table below (status `running`), commit only this
   file, and push. If the push is rejected, `git fetch` + `git merge origin/shashwat_runs`, check nobody claimed the
   same unit in the meantime, and push again. No force-push.
2. **Who to write as "claimed by":**
   - A Claude session used by Shashwat (signed in as `guptashashwatme`) writes **`shashwat`**, whichever cluster
     account the job runs on (for example Ameya's or Anushka's allocation).
   - Any other session (any person, any AI assistant): **ask your user who they are** and write their first name
     (for example `anushka`, `ameya`, `ishwar`, `atharva`). Do not guess.
3. Fill in the **account** the job is charged to (`sg129`, Anushka's, Ameya's, ...) and the job id(s).
4. When the result files are committed and pushed, set status to `done` and add the commit. If you stop early, set
   `stopped` and say what is left, so someone else can resume (most runs resume from their partial files).

Statuses: `running`, `done`, `stopped`, `failed`. One row per unit = one (experiment, model, dataset or catalogue,
condition set) as written in HANDOFF.md.

| Claimed by | Account | Experiment / unit (as in HANDOFF.md) | Model | Status | Started (CST) | Job id(s) | Commit / notes |
|---|---|---|---|---|---|---|---|
| shashwat | ag175-ic (Anushka), IllinoisComputes-GPU or scavenger | 3c Exp 43 rewrite (rewrite_nbr) + Exp 44 vgc_crit + Exp 45 xq14/xq32 + Exp 49 adapt_t* (bfcl, rotbench, rotbench_noisy); 4 lanes on 1 GPU | qwen2.5:7b | stopped | 2026-11-30 | 12839122 | examples/next_lanes.sbatch; cancelled while pending: moved to Mac (Pro: qwen2.5:7b, Air: llama3.1:8b), 2026-11-30 |
| shashwat | ajangam2-ic (Ameya), IllinoisComputes-GPU or scavenger | 3c Exp 43 rewrite (rewrite_nbr) + Exp 44 vgc_crit + Exp 45 xl70 + Exp 49 adapt_t* (bfcl, rotbench, rotbench_noisy); 4 lanes on 1 GPU | llama3.1:8b | running | 2026-11-30 | 12839123 | examples/next_lanes.sbatch; kept pending 2026-11-30: Air Llama 8B POC hit the memory guard (runs/poc/2026-11-30_macair_llama8b.md); cancel once a Mac can run Llama 8B |
| shashwat | ag175-ic (Anushka), IllinoisComputes-GPU or scavenger | 3b A: ToolQA core (score 13 tools, build, run_toolqa react, catalogues A+B: none vgc@0.8 vgc_kind_b random@s) | qwen2.5:14b | done | 2026-11-30 | 12839387 | examples/next_lanes.sbatch; done 2026-12-01, core set (24 files, 800 rows each) |
| shashwat | ajangam2-ic (Ameya), IllinoisComputes-GPU or scavenger | 3b A: ToolQA core (score 13 tools, build, run_toolqa react, catalogues A+B: none vgc@0.8 vgc_kind_b random@s) | qwen2.5:32b | done | 2026-11-30 | 12839388 | examples/next_lanes.sbatch; done 2026-12-01, core set (24 files, 800 rows each) |
| shashwat | ajangam2-ic (Ameya), IllinoisComputes-GPU or scavenger | 3b A: ToolQA core (score 13 tools, build, run_toolqa react, catalogues A+B: none vgc@0.8 vgc_kind_b random@s) | llama3.3:70b | done | 2026-11-30 | 12839389 | examples/next_lanes.sbatch; done 2026-12-01, core set (24 files, 800 rows each) |
| shashwat | ajangam2-ic (Ameya), IllinoisComputes-GPU or scavenger | 3c Exp 43 MetaTool eval: nbr_rewrite, dense5_nbr_rewrite, dense10_nbr_rewrite (table: c275fd8 + dense counts) | llama3.1:8b | running | 2026-11-30 | 12843262 | examples/next_lanes.sbatch; requested by rc_macpro for Shashwat |
| shashwat | macpro (MacBook Pro M5 Pro, local Ollama) | 3c Exp 43 MetaTool: rewrite_nbr, build 43r, eval nbr_rewrite dense5_nbr_rewrite dense10_nbr_rewrite | qwen2.5:7b | done | 2026-11-30 09:45 | local | 004f89cf, 3bd4a0be |
| shashwat | macpro (MacBook Pro M5 Pro, local Ollama) | 3c Exp 44 vgc_crit (bfcl + held-out) | qwen2.5:7b | done | 2026-11-30 09:45 | local | 53b9e9d5 (BFCL vgc_crit row landed in 59805c41) |
| shashwat | macpro (MacBook Pro M5 Pro, local Ollama) | 3c Exp 45 xq14_vgc08 xq14_kindb xq32_vgc08 xq32_kindb (bfcl) | qwen2.5:7b | done | 2026-11-30 09:45 | local | 25ad6fb2 |
| shashwat | macpro (MacBook Pro M5 Pro, local Ollama) | 3c Exp 42a edges + 42b solve + 47 + graph_ilp_h10/h20/h30 graph_arb eval (bfcl, then rotbench) | qwen2.5:7b | stopped | 2026-11-30 09:45 | local | BFCL 42a done (6/6 shards, 15,140 rows; last e975289f); 42b/evals/RoTBench not run here: moved to CS546Project_Updates (05d49f54); edges kept in ~/Code/R_staging on the Mac Pro |
| shashwat | macpro (MacBook Pro M5 Pro, local Ollama) | 3c Exp 49 adapt_t095..t05 (bfcl, rotbench, rotbench_noisy) | qwen2.5:7b | done | 2026-11-30 09:45 | local | fbb4e9dd, 50aef683 |
| shashwat | macair (MacBook Air M2 16 GB, local Ollama 0.40.8 Metal, NUM_PARALLEL=2) | 3c Exp 42a edges + 42b solve + 47 + graph_ilp_h10/h20/h30 graph_arb eval (bfcl, then rotbench); judge qwen3.5:4b | llama3.1:8b | stopped | 2026-11-30 | 71533 | moved to Mac Pro (rc_macpro), s0 done + s1 partial handed over via iCloud |
