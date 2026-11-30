"""Add highlight annotations with comments to vgc.pdf -> vgc_annotated.pdf, and write notes.json for the annotator page.
Each entry: (kind, page or None, quote, comment). kind: dilek (purple), add (light green), del (light red).
The quote is matched on the page's characters with whitespace and hyphens removed (pdfminer char boxes)."""
import json, re, sys, unicodedata
from pathlib import Path
HERE_PATH = Path("/scratch/sg129/acl_draft")
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar, LTTextContainer, LTTextLine
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject, NumberObject,
                           TextStringObject)

DILEK = "Dilek Hakkani-Tür"
C = [
 ("dilek", 1, "each schema component is hidden, the model regenerates it from the rest of the schema, and a judge scores the reconstruction.",
  "Dilek: This description is very vague. What is the order they are regenerated?\n\nResolution: Rewrote the sentence (struck text replaced by the green text after it). Atoms are not regenerated in sequence: each atom is hidden on its own with every other atom present, so the order does not matter, and the scores are computed once per model (Section 4, Algorithm 1)."),
 ("dilek", 1, "A component is deleted when",
  "Dilek: component of what? description? how do you define a component?\n\nResolution: The abstract now names the unit, an atom: a description sentence, a whole description, a parameter description, an enum or one enum value, a default, or an optional property. Tool names, property keys, types and required flags are never candidates (Appendix B.1)."),
 ("dilek", 1, "its score",
  "Dilek: and what is its score?\n\nResolution: The score is the judge's 0-1 fidelity of the regenerated atom against the original: exact match for enums and defaults, an LLM judge (Qwen3.5-4B) for text. Stated in the abstract; Appendix C."),
 ("dilek", None, "We measure the reconstruction fidelity of each schema component by hiding it",
  "Dilek: Shouldn't the approach be iterative? I mean, maybe u1 and u2 are redundant and the model may not be able to recover either one of them if the other is removed. So, what about removing u2 first as it has the highest score, then re-computing scores for all of u1, u3, u4, (without u2) and removing the next one with the highest score? This is still a greed approach, but it should avoid the elimination of too much info.\n\nResolution: Implemented and run (Exp 33, BFCL, Qwen2.5-7B and Llama-3.1-8B, 753 tools). The iterative rule deletes slightly more than the independent one (Qwen: 24.1% vs 21.5% of tokens at tau 0.8) and is not more accurate: no difference at tau 0.95-0.7 (Holm p >= .44), 5.0-5.8 points worse at 0.5. Reported in the caption, Section 6.8 and Appendix B.2."),
 ("dilek", None, "prediction of safe compressibility unexplored",
  "Dilek: Has anyone worked on optimizing the tool descriptions for performance?\n\nResolution: Yes; the paragraph now cites them (green): EASYTOOL, DRAFT, DocsChisel, Lee et al. (2026), Guo et al. (2026), and the MCP description-quality studies. They rewrite documentation and judge by end-task accuracy; none asks what a given model can already recover. EASYTOOL is also a baseline in our experiments."),
 ("dilek", None, "requiring no extra model calls.",
  "Dilek: There is one assumption: the model can perform similarly if it passes this recovery test. But it is not guaranteed. I think it would help to mention this, and maybe we can also test this assumption.\n\nResolution: Stated as an explicit Assumption paragraph (green, below) and tested: every compressed schema is scored on task accuracy; against random and lowest-score-first deletion at the same saving (Section 6.2, Table 3: VGC beats random by 4.0-8.5 points on 7B/8B BFCL, not on MetaTool or noisy RoTBench); on a held-out catalogue; and end to end on ToolQA."),
 ("dilek", None, "We additionally measure downstream task performance on tool-use benchmarks such as ToolQA",
  "Dilek: Yes pls. I think this will especially be important.\n\nResolution: Done: all 800 ToolQA easy questions, Qwen2.5-7B and Llama-3.1-8B, few-shot ReAct agent, 13- and 25-tool catalogues (Section 6.7, Table 6). Light VGC changes success by -1.8 to +3.0 points (no significant difference); random deletion and last-k at the same saving are equally safe; tau 0.5 and no descriptions cost Qwen 6.5-9.6 points."),
 # qualifying comments on deletions (light red)
 ("del", None, "would be", "Deleted: the method is implemented and evaluated, so the conditional goes."),
 ("del", None, "and GPT-4.1-mini", "Deleted: GPT-4.1-mini was never run. All five target models are open models served locally with Ollama."),
 ("del", None, "We expect accuracy to decrease monotonically as aggression increases.", "Deleted: the results contradict it on RoTBench, where removing optional properties raises accuracy (green text)."),
 ("del", None, "ian t", "Typo, replaced by 'of it'."),
 ("del", None, "paritioning", "Typo, replaced by 'partitioning'."),
 ("del", None, "Peakedness is defined in Dong et al.", "Deleted: we did not compute peakedness. Familiarity was measured directly (description written from the name alone, judged against the real one)."),
 ("del", None, "Experimental Evaluation", "Renamed: the evaluation is now reported in its own Results section; this section is the setup."),
 # qualifying comments on additions (light green)
 ("add", None, "Contributions.", "New: contribution list for the 8-page draft. Every number in this draft comes from the committed analysis files on branch shashwat_runs (runs/analysis/)."),
 ("add", None, "Assumption.", "New, answers Dilek's comment on the recovery-test assumption."),
 ("add", None, "were chosen on the four main datasets", "Caveat to keep: the probe threshold was set after seeing these datasets, then frozen (commit ad73156) for the held-out catalogue."),
 ("add", None, "measured at about 3 hours per model", "Filled 2026-11-30 from the unit logs: held-out scoring (hoscore) took 3.1 h for Llama 8B on one H100 (00:49-03:53, 2026-11-26) for 11,349 atoms; the 16 h figure for all benchmarks is an estimate from that rate."),
 ("add", None, "about 818 GPU-hours", "Filled 2026-11-30 from sacct (GPUs x elapsed, since 2026-10-01): sg129 vgc-pool 41.6 h IllinoisComputes + 755.7 h secondary; ag175 ToolQA full run 20.5 h secondary. cs498 jobs of the same user are a different project and are excluded."),
 ("add", None, "VGC-Adapt is the uncompressed accuracy plus its mean paired change.", "VGC-Adapt row: from runs/analysis/exp36_pareto.csv; its MetaTool row equals kind-aware VGC because MetaTool has no optional properties."),
 ("add", None, "comparable to ReAct with GPT-3.5 in the ToolQA paper", "Checked 2026-11-30 against arXiv 2306.13304v1, Table 3 (easy): ReAct (GPT-3.5) 36.8 average (Flight 48, Coffee 81, Agenda 24, Yelp 64, DBLP 23, SciREX 2, GSM8K 23, Airbnb 29); ReAct (GPT-3) 43.1."),
 ("add", None, "Why the best method changes by", "New section: summarises AnalysisVGC Sections 10.1 and 11 (hypotheses H1-H5 checked by Exp 1-5)."),
 ("add", None, "Atoms are scored one at a time; the jointly", "New Limitations section (required by ACL, not counted in the 8 pages)."),
 ("add", None, "References", "The proposal's reference list appeared twice with different formatting and had six incomplete, uncited entries (MemSkill, ReasoningBank, SkillCraft, SkillNet, SkillOS, Recursive Language Models) and a stray character after the ToolQA entry. It is regenerated from one BibTeX file with only cited works."),
 ("add", None, "The interlingua schema, shown on a sample tool.", "New (Shashwat, 2026-11-30): the interlingua schema is now a figure instead of a table: a sample tool (get_weather) drawn as nested, colour-coded boxes (a tool description holds its sentences, an optional property holds its enum and default, an enum holds its values), with a legend that carries the old table's information (atom kind, deletable or not, atom counts). The per-benchmark statistics are in Appendix D (Table 7)."),
 ("add", None, "The method has four practical properties.", "New (Shashwat, 2026-11-30): the four properties in the contributions. Each is stated as the results support it: training-free; the procedure transfers across model families, but compressed schemas transfer only in part (E20); lossless to 14-22% of BFCL schema tokens and breaking at 21-32%, while RoTBench improves up to about 48% saved (Exp 38); cheap at query time because verification runs once per model and tool and the result is cached (about 3 GPU-hours per model for 11,349 atoms)."),
 ("add", None, "BFCL argument accuracy against schema tokens retained, per model.", "New (Shashwat, 2026-11-30): Pareto plots. This per-model BFCL figure replaces the averaged frontier figure in the main paper; Appendix H has one full-width plot per model and dataset (24, one per row in one-column pages). Redrawn 2026-11-30 (Shashwat: 'nothing is visible'): one plot per cell, 3 x 2 grid with a shared legend in the sixth cell; VGC variants are filled circles, baselines hollow squares, VGC-Adapt (best) an orange diamond with a thick line and a bold legend label; each method keeps one colour (fixed categorical palette) in every plot. Tables 3 and 4 (kinds, familiarity) moved to the appendix to keep 8 pages, generated from the same points as AnalysisVGC Fig 2.1 by paper/pareto_plots.py. Replaces the plot pages appended to the PDF earlier, which were not in the LaTeX source."),
 ("add", None, "Baselines in detail", "New: Appendices F and G merge the 'Baselines in detail' and 'VGC variants in detail' pages that were added to this PDF at 21:12 CST (text kept, one count corrected: plain VGC at tau 0.8 keeps 3 of the 6 atoms, not 4) and add, per Shashwat's comment, a diagram for every baseline and variant: the final interlingua of the running example in the same colours as Figure 2, with deleted atoms dashed and rewritten text marked."),
 ("add", None, "Connectors.", "New: 3-4 line summary of the dataset-to-interlingua connectors; the details per dataset are in Appendix D."),
 ("add", None, "Per model and dataset: accuracy", "Filled 2026-11-30: generated from runs/baselines/summary.csv (8 conditions x 5 models x 4 datasets)."),
]
G = 'Changes if greedy thresholding is replaced by Graph-VGC (graph/ILP): '
C += [("ilp", pg, q, G + c) for pg, q, c in [(1, 'Each atom is hidden on its own, with all others present', 'scoring adds pair re-scorings (hide two atoms together) to get the recoverability edges of the graph; single-atom scores become the node weights only.'), (1, 'every atom scoring at least a threshold τ is deleted; lower τ deletes more.', "deletion is no longer 'every atom with s(u) >= tau'; it is the ILP solution (Eq 2-4): the cheapest-to-keep set that maximises tokens saved subject to each deleted atom being recoverable from what is kept (arborescence edges), for a token budget or loss bound instead of tau."), (None, 'scores are computed once, so every threshold is free', 'still one scoring pass, but it now includes pair scores; each budget is a (cheap, CPU) ILP solve rather than a free re-threshold.'), (None, 'verification runs once per model and tool (about 3 GPU-hours per model', 'cost rises with the pair re-scorings (about 5,000 BFCL pairs per model, Exp 42a, ~10-30 GPU-h for 7B/8B); the per-query cost stays zero because the result is cached.'), (None, 'A component is deleted only if its reconstruction is sufficiently faithful', 'deletion becomes a joint choice over the recoverability graph rather than an independent per-component test.'), (None, 'Atoms are scored independently.', 'Graph-VGC also scores pairs, so interactions between atoms are modelled.'), (None, 'with a fidelity greater than a threshold (called Aggression, τ), determined by the Judge J.', 'the knob becomes a token budget B (or an information-loss bound, Eq 6) for the ILP; tau survives only as the edge threshold that decides whether u is recoverable from v.'), (None, 'which shrinks monotonically as τ decreases.', 'monotonicity in the budget is not guaranteed for ILP solutions (different budgets can choose different sets); the solution path must be computed per budget.'), (None, 'are computed once per atom and performing a sweep on τ afterward is a free re-threshold of a fixed score table requiring no extra model calls.', 'a sweep is a sequence of ILP solves on the fixed node/edge table (no extra model calls, but not a re-threshold).'), (None, 'uses one threshold per kind (tool descriptions at τ = 0.8, parameter descriptions at 0.9).', 'kind-aware VGC becomes kind constraints in the ILP (enums, defaults, optional properties fixed to keep; per-kind edge thresholds).'), (None, 'deletes atoms in score order until a baseline', "budget matching is native to the ILP (solve at the baseline's saving); score-order deletion disappears."), (None, 're-scores the remaining atoms after each deletion', "the iterative greedy variant is superseded by the joint ILP / arborescence (Appendix B.2's joint test)."), (None, 'A passing parent (a whole description) covers its children.', 'coarse-to-fine coverage becomes a constraint (deleting a parent deletes its children) inside the ILP.'), (None, 'The cost is at most two model calls per atom', 'per-atom cost unchanged, plus two calls per scored pair; restate the total.'), (None, 'roughly 3,700 atoms per hour', 'the hour estimates must include the pair scoring.'), (None, 'interpolated along each baseline', 'with the ILP any saving can be hit exactly, so matched-saving pairs no longer need interpolation.'), (None, 'we also ran VGC with deletion in score order up to each baseline', "replaced by ILP solves at each baseline's saving."), (None, 'Deleting the best atom, re-scoring the rest against the reduced schema', 'this greedy ablation becomes the baseline the ILP is compared against.'), (None, 'Verification (about 14 calls per BFCL tool)', 'add the pair calls (about 5,000 pairs over 753 BFCL tools, ~7 per tool, 2 calls each).'), (None, 'Atoms are scored one at a time; the jointly compressed schema is evaluated, but interactions are not modelled', 'Graph-VGC models pairwise interactions; this limitation shrinks to higher-order (3+ atom) interactions.'), (None, 'Judged scoring of a tool', 'Algorithm 1 gains a pair-scoring loop (edges u->v: rebuild u with u and v hidden).'), (None, 'Algorithm 2 Compression at aggression', 'Algorithm 2 is replaced by the ILP / Chu-Liu-Edmonds arborescence solve at budget B.'), (None, 'Atoms are scored one at a time (Algorithm', "interaction effects are captured pairwise by the graph; the 'guaranteed atom-by-atom, not jointly' caveat changes."), (None, 'and an iterative variant that re-scores after each deletion', 'superseded by the joint ILP.'), (None, 'We test coarse-to-fine, as in hierarchical delta debugging', 'coarse-to-fine testing becomes parent/child constraints in the ILP rather than a test order.'), (None, 'For a candidate deletion set', "this joint condition is what the ILP's recoverability constraints approximate (pairwise), instead of the per-atom table."), (None, 'is a greedy approximation of this joint test', 'the graph/ILP is the exact (pairwise) version of this joint test.'), (None, 'they replace Steps 2', 'step numbering of Figure 1 changes (pair scoring and a solve step); the baselines are otherwise unchanged.'), (None, 'These keep Steps 1', "the controls would match the ILP's saving instead of vgc@tau's."), (None, 'All variants share Steps 1', "the variants become constraint sets / budgets of the same ILP, and each diagram's deleted atoms come from the solve, not from s(u) >= tau."), (None, 'Step 4 deletes every atom of any kind with s(u) ≥ τ. At τ = 0.8 it removes the second sentence, the city description and the default', "replaced by the ILP solve; the example's deleted set may differ."), (None, 'Step 4 is restricted to description atoms', 'becomes a constraint (only description nodes may be deleted).'), (None, 'Step 4 never deletes enums, defaults or optional properties and uses one threshold per kind: tool descriptions at τ = 0.8, parameter descriptions at 0.9.', 'becomes keep-constraints on those nodes plus per-kind edge thresholds.'), (None, 'Adds one dataset-level decision before Step 4.', "the probe's decision becomes a constraint (optional properties forced out) before the solve."), (None, 'Step 4 deletes atoms in descending s(u) until a baseline’s token saving is reached, instead of at a fixed τ.', "native in the ILP (budget = the baseline's saving)."), (None, 'Steps 2–4 are repeated: delete the best-scoring atom', 'superseded by the joint solve.'), (None, 'Step 4 adds a second test: an atom passing τ is deleted only if, without it, the model still picks the right tool', 'the contrastive test becomes a protection constraint (Exp 43 vgc_kind_b_protect) or a niceness term (Eq 5) in the objective.')]]
C += [
 ("add", None, "Closest to us, OptiMACS", "Added on request (Shashwat, 2026-11-30): OptiMACS (Findings of ACL 2026) as the closest prior work on compressing what agents send each other; the sentence contrasts learned message representations with VGC's training-free, verified schema compression."),
 ("add", None, "as BOFlow searches the space of agent workflows", "Added on request (Shashwat, 2026-11-30): BOFlow (OpenReview) as related work on searching agent configurations/workflows, the analogue of searching schema configurations jointly (the graph/ILP alternative)."),
 ("add", None, "in the manner of corpus releases such as CISLR", "Added on request (Shashwat, 2026-11-30): CISLR (EMNLP 2022) cited for documenting how a released resource was built, here the held-out catalogue and the connectors."),
 ("add", None, "pays for itself after 76", "Filled 2026-11-30 (was a placeholder, Exp 27): Exp 46 in runs/analysis/exp46_cost.csv, from the stored rebuild and judge usage: kind-aware VGC's one-off verification pays for itself after 76-98 calls of a BFCL tool (113-142 counting the 4B judge). The sentence 'Compression is a per-model property...' was removed here (it repeated point (v)) to keep the main text within 8 pages."),
]
C += [("ilp", pg, q, G + c) for pg, q, c in [(1, 'A component is deleted when its score reaches a threshold we call aggression.', "deletion is decided by the ILP at a token budget B (or loss bound), not by a score threshold; 'aggression' becomes the budget."), (1, 'how accuracy changes with aggression', 'Budget B replaces tau: report accuracy along the ILP solution path over B instead of over tau.'), (1, 'on accuracy against aggression (not monotone)', 'Budget B replaces tau: the finding is restated against B; the RoTBench non-monotonicity must be re-checked on the solution path.'), (None, 'with multiple judges and a tunable threshold to enable verified, per-atom schema compression.', 'the tunable knob becomes the budget B of the ILP; judges still set node weights and edges.'), (None, 'How does accuracy change as compression becomes more aggressive (lower threshold τ)?', 'Budget B replaces tau: RQ2 asks how accuracy changes as B shrinks.'), (None, 'Accuracy falls with τ on BFCL and MetaTool, but not everywhere', 'Budget B replaces tau: the RQ2 answer is re-measured along the budget path.'), (None, 'For a chosen aggression τ ∈ [0, 1], an atom u is deleted if and only if s(u) ≥ τ', "Definition 2's deletion rule is replaced by the ILP (Eq 2-4): delete the set D maximising tokens saved subject to the token budget and every deleted atom being recoverable from kept ones."), (None, 'so one pass serves every τ, every variant and every benchmark that reuses the tool.', 'the cached node/edge table serves every budget B (one ILP solve each), every variant and benchmark.'), (None, 'Sweeping τ we report selection accuracy, argument correctness and token savings', 'Budget B replaces tau: the evaluation sweeps budgets (the solution path), not tau.'), (None, 'significant on 14B only at τ = 0.5', 'Budget B replaces tau: control comparisons are made at matched budgets (exact savings) rather than at tau points.'), (None, 'VGC τ=0.95', 'Table 1 rows by tau become rows by budget (e.g. B = 85/78/68% of tokens retained), from the ILP solution path.'), (None, 'VGC τ=0.8', 'Table 1 row label: a budget B instead of tau = 0.8.'), (None, 'VGC τ=0.5', 'Table 1 row label: a budget B instead of tau = 0.5.'), (None, 'vs. random vs. lowest-first', "Table 2 columns by tau become columns by budget B (the ILP hits the controls' savings exactly)."), (None, 'at every τ (52–58% of deleted tokens on BFCL)', 'Budget B replaces tau: kind shares are reported per budget.'), (None, 'losing 71–95% of their tokens on BFCL at τ 0.8–0.5', 'Budget B replaces tau: reported at the matching budgets.'), (None, 'in 17 of the 20 dataset×τ cells', 'Budget B replaces tau: cells become dataset x budget.'), (None, 'On BFCL and MetaTool accuracy falls as τ decreases (Table 1).', 'Budget B replaces tau: accuracy is read along the budget path.'), (None, 'vgc@0.8 saves 8–10% of tokens at no measurable cost on any model', 'vgc@0.8 becomes the ILP at the same 8-10% budget (or the largest lossless budget).'), (None, 'with tools never used to set any threshold', "nothing is thresholded; the held-out claim becomes 'never used to choose B or any constraint'."), (11, 'VGC τ=0.9', 'Table 3 (ToolQA) rows by tau become rows by budget B.'), (11, 'VGC τ=0.8', 'Table 3 row label: budget instead of tau = 0.8.'), (11, 'VGC τ=0.5', 'Table 3 row label: budget instead of tau = 0.5.'), (None, 'same catalogue as τ=0.8.', "the '=' marker refers to a budget, not a tau."), (None, 'VGC at τ 0.8–0.9 and kind-aware VGC change success by', 'Budget B replaces tau: the ToolQA result is stated at the budgets matching these savings.'), (None, 'of tokens at τ 0.8, 34.9% vs 31.1% at 0.5) and is not more accurate', 'the iterative-greedy comparison is restated against the ILP at equal budget.'), (None, 'use kind-aware VGC at τ', 'the recommendation becomes a budget (about 80-85% of tokens retained) with kind constraints.'), (None, 'tool desc. param desc. opt. prop.', "the kinds table's tau column becomes a budget column."), (None, 'saved at τ=.8', 'familiarity rows at tau = .8 become rows at a fixed budget.'), (None, 'drop at τ=.8', 'familiarity rows at tau = .8 become rows at a fixed budget.'), (None, 'Require: score tables for Tk (Alg. 1), threshold τ', 'Algorithm 2 takes the node/edge tables and a budget B, and solves the ILP / arborescence instead of the per-atom test.'), (None, 'Model- and threshold-specificity.', 'becomes model- and budget-specificity: the solution for B is certified only for M.'), (None, 'are certified only for the M they were computed on', 'any chosen budget B* (not tau*) is certified only for M.'), (None, 'and use τ = 0.8 on the create_event tool of Figure 1', 'the worked trace would solve the ILP at a budget instead of thresholding at 0.8.'), (None, 'which is why every threshold is also evaluated on task accuracy.', 'every budget, not every threshold, is evaluated on task accuracy.'), (None, 'budget-matched VGC; 70B judge', 'the tau sweep and budget-matched VGC merge into one budget sweep of the ILP.'), (None, 'VGC τ=.8 VGC τ=.5', 'Table 7 columns by tau become columns by budget B.'), (None, 'until the token saving matches vgc@τ', "random deletion matches the ILP's saving at budget B instead of vgc@tau's."), (None, '(Qwen3.5-4B judge unless noted), τ', 'the tau grid {0.95..0.5} becomes a budget grid.'), (None, 'Plain VGC (vgc@τ).', 'plain VGC becomes the unconstrained ILP at budget B.'), (None, 'Plain VGC, τ = 0.8: every atom with s ≥ 0.8 goes', "the diagram's deleted set comes from the ILP solve at a budget, not from s >= 0.8."), (None, 'Text-only VGC (vgc_text@τ).', 'text-only VGC becomes the ILP with only description nodes deletable.'), (None, 'Text-only VGC, τ = 0.8: only description atoms may go', 'diagram label: a budget replaces tau = 0.8.'), (None, 'Kind-aware VGC: tool descriptions at τ = 0.8, parameter descriptions at 0.9', 'per-kind thresholds become per-kind edge thresholds / constraints in the ILP.'), (None, 'so it stays at τ = 0.8.', 'with the ILP a changed node score changes the solve, not a threshold test.'), (None, 'Contrastive check: the second sentence passes τ but is kept', 'the contrastive check becomes a keep-constraint on that node.')]]
C += [("legend", 1, "Abstract", "Legend. PINK = content: sentences whose claims or procedure would change under a Graph-VGC/ILP swap. YELLOW = style: numbers and values the new runs will change while the sentence stays. No highlight = nothing will change. Green = added text; red = deleted text; purple = Dilek Hakkani-Tür's comments and our resolutions; margin notes as before. Pink/yellow also cover the judge and the scoring pipeline, which change under a graph-based method.")]

# Graph/ILP notes: pink for content, yellow for values; the sentence and its note text are unchanged otherwise
G_CONTENT = "Content (changes under a Graph-VGC/ILP swap): "
G_STYLE = "Style (the sentence stays; the new runs change this value): "
_out = []
for kind, pg_, q_, c_ in C:
    if kind == "ilp":
        style = bool(re.search(r"\d", q_))
        body = c_[len(G):] if c_.startswith(G) else c_
        _out.append(("style" if style else "content", pg_, q_, (G_STYLE if style else G_CONTENT) + body))
    else:
        _out.append((kind, pg_, q_, c_))
C = _out

# ---- round 8: judge and scoring-pipeline highlights (pink = procedure/claim, yellow = number re-run) ----
PINK = "Content: changes under a graph-based method (judge inputs, calls per atom, pair scoring). "
YEL = "Value: re-run under a graph-based method. "
EXTRA = [
 ("content","For each atom, the target model receives the schema with that atom replaced by a mask marker","the judge's input and the regeneration prompt; a graph method changes which atoms are regenerated and how."),
 ("content","enums and defaults must come back as JSON values, text as free text","the regeneration format used for scoring."),
 ("content","The semantic judge receives the original atom as the reference and the regeneration as the candidate","judge inputs; a graph method scores pairs, so the reference and candidate change."),
 ("content","returns a score in [0, 1] with a short reason; an unparsable reply scores 0, so the atom is kept","judge output and its failure rule."),
 ("content","Scores are cached per (model, tool fingerprint), so one pass serves every","caching per tool: pair scores must be cached too, and the cache is built by the new pass."),
 ("content","The cost is at most two model calls per atom","calls per atom change with pair re-scoring (two calls per scored pair)."),
 ("content","runs once per model and tool","verification unit; pair scoring adds calls per tool."),
 ("content","the compressed schema is cached, so a query costs no extra model calls","the cache is built by the scoring pass, which changes."),
 ("content","judge is Qwen3.5-4B (Llama-3.3-70B as a check)","the judge model and the check are part of the pipeline."),
 ("content","matched-saving comparisons against baselines are interpolated along each","matching procedure; an ILP reaches any saving exactly, so interpolation is replaced."),
 ("content","Decoding is greedy","decoding of the regeneration and judge calls."),
 ("content","Sweeping τ we report selection accuracy","a τ sweep is replaced by budget solves."),
 ("content","The text judge is a 4B model","judge description."),
 ("content","A 70B judge and a three-sample judge move individual scores but not the deletion sets enough to change any accuracy conclusion","judge robustness claim; depends on the scored atoms."),
 ("content","We formally define a judge as a function","judge definition used by the scoring pipeline."),
 ("content","Exact judge. For atoms with a structured representation","how the exact judge is applied."),
 ("content","Semantic judge. For free text, an LLM verifier is given","how the semantic judge is applied."),
 ("content","Because judge scores are model dependent","judge calibration against human pairs."),
 ("content","we calibrate the judge against human-labeled reconstruction pairs","calibration procedure, rerun on new scored atoms."),
 ("content","In our benchmarks no schema has example lists, so only the exact and semantic judges are used","which judges run."),
 ("content","a score of at least 0.8 counts as Faithful","label threshold for the agreement study."),
 ("content","Judged scoring of a tool","Algorithm 1 is the scoring pass a graph method replaces."),
 ("content","closed-book, no tool access","the regeneration step of Algorithm 1."),
 ("content","Only Step 3 changes: every","variant that re-judges atoms."),
 ("content","the same atoms and the same cached scores","variants share the scoring pass."),
 ("content","judge unless noted","judge used for every variant."),
 ("content","τ∈{ 0.95, 0.9, 0.8, 0.7, 0.5}","the threshold grid."),
 ("content","re-scoring the rest against the reduced schema","iterative scoring procedure."),
 ("content","Interpolation can flatter a method","matching procedure."),
 ("content","This gives exact","pairs from budget-matched deletion; the graph method changes the matching."),
 ("content","Savings at matched accuracy are read from","how RQ answers are read off the points."),
 ("content","interpolated where a method has no point at that saving","matching procedure."),
 ("content","A 70B judge, three sampled judgements and a contrastive","RQ5 claim depends on the judge pipeline."),
 ("content","On BFCL and MetaTool accuracy falls as","τ-dependent claim."),
 ("content","Parameter descriptions are the component VGC deletes most","depends on which atoms are scored and deleted."),
 ("content","with tools never used to set any threshold","held-out procedure: τ and scores are reused."),
 ("content","use kind-aware VGC at","recommended τ and procedure."),
 ("content","VGC-Adapt is on the accuracy","frontier claim; depends on the scored pipeline."),
 ("content","Among the baselines we ran, VGC-Adapt","frontier claim; depends on the scored pipeline."),
 ("content","Two annotators labelled 200 atoms","sample of the judge-agreement study."),
 ("value","Two annotators labelled 200 atoms","n of the agreement study (re-run when scored atoms change)."),
 ("value","at κ = .51 (70.5% raw","annotator agreement; re-run only if the human labels change."),
 ("value","and with the judge at κ = .50 and","judge agreement on the scored atoms; re-run."),
 ("value","κ .62–.67 against the judge","judge agreement per kind; re-run."),
 ("value","(.10–.27)","judge agreement, optional properties; re-run."),
 ("value","κ .50–.56, about as well","judge agreement; re-run."),
 ("value","saves 8–10% of tokens","noisy-schema saving; re-run."),
 ("value","VGC saves 15–31% of schema tokens","BFCL saving at τ; re-run."),
 ("value","52–58% of deleted tokens","share of deleted tokens by kind; re-run."),
 ("value","to +3.0 points","ToolQA change; re-run."),
 ("value","16.5% and 11.4% saved","held-out saving; re-run."),
 ("value","24.1% vs 21.5%","iterative re-scoring saving; re-run."),
 ("value","beats random deletion by 4.0–8.5 points","matched-saving difference; re-run."),
 ("value","Qwen loses 2–3 points","transfer difference; re-run."),
 ("value","about 818 GPU-hours","total compute; re-run under the new pipeline."),
 ("value","797 for the main run pool","compute split; re-run."),
 ("value","about 61,000 atoms for Qwen-7B","atom count; pair scoring changes it."),
 ("value","about 3 hours per model","scoring time; re-run."),
 ("value","3 GPU-hours per model for an 11,349-atom catalogue","verification cost; re-run."),
 ("value","flips 1–3.5% of RoTBench verdicts","judge noise; re-run."),
 ("value","expect 15–20% fewer schema tokens","saving at the recommended τ; re-run."),
 ("value","0 of 38 pairs","behaviour-gate count; re-run."),
 ("value","Verification (about 14 calls","calls per BFCL tool; re-run with pair calls."),
 ("value","sit on or next to the frontier at 80–85%","frontier position; re-run."),
 ("value","Label-free probe by dataset","probe Δ and savings are VGC-Adapt numbers; re-run."),
]
for kind, q_, why in EXTRA:
    k_ = "content" if kind == "content" else "style"
    pre = PINK if k_ == "content" else YEL
    C.append((k_, None, q_, pre + why))

EXTRA2 = [
 ("style","(Spearman .46–.53)","familiarity-compressibility correlation: depends on per-tool compressibility from the scores; re-run."),
 ("style","Familiarity (description written from the name,","familiarity table: compressibility from the scores; re-run."),
 ("content","Part of what VGC deletes is rebuilt","depends on the rebuild and its scores."),
 ("content","Llama-3.3-70B loses no more under VGC than Llama-3.1-8B","scale claim depends on the scored pipeline."),
 ("content","Qwen-14B and Qwen-32B lose more under plain VGC","scale claim depends on the scored pipeline."),
 ("style","by 5–8 points at 14–29% saved","budget-matched difference; re-run."),
 ("style","BFCL argument accuracy: VGC minus each","control table: VGC row values; re-run."),
 ("style","Accuracy and schema-token saving, mean over the","main table: VGC rows; re-run."),
 ("style","Share of deleted tokens by kind","kind shares come from the scored atoms; re-run."),
 ("style","ToolQA, 800 easy questions, few-shot ReAct","ToolQA table: VGC rows; re-run."),
 ("style","Per model and dataset: accuracy","per-model table: VGC rows; re-run."),
 ("content","rebuild test measures argument redundancy","claim about what the rebuild measures depends on the judge."),
 ("content","VGC on top adds little","retrieval-plus-VGC claim depends on the pipeline."),
]
for kind, q_, why in EXTRA2:
    k_ = "content" if kind == "content" else "style"
    pre = PINK if k_ == "content" else YEL
    C.append((k_, None, q_, pre + why))

EXTRA3 = [
 ("style","keeps 1.2 points of accuracy for 19.0% saved","protection sweep numbers from the stored summary; re-run."),
 ("style","the saving is 1.4–4.4 times the saving at 0.8","τ sweep ratio from the stored summary; re-run."),
 ("content","the threshold sets the operating point, not the rule","claim about τ depends on the scoring pipeline."),
 ("style","MetaTool variants and their status","MetaTool variant numbers from the stored summary; re-run."),
 ("style","VGC variants and checks: what each changes","ablation numbers; re-run."),
 ("style","Agreement of the judges","agreement numbers on the scored atoms; re-run."),
 ("content","Recommendation for multi-turn history","procedure: compress history with the same rule as the current turn."),
 ("style","+3.5 points, Holm p = .018","history difference; re-run."),
]
for kind, q_, why in EXTRA3:
    k_ = "content" if kind == "content" else "style"
    pre = PINK if k_ == "content" else YEL
    C.append((k_, None, q_, pre + why))
for cap in re.findall(r"\\caption\{(.*?)\}\\label", open(HERE_PATH / "plots/appendix_pareto.tex").read()):
    head = cap[: cap.index(" (")] if " (" in cap else cap[:120]
    C.append(("style", None, head, YEL + "Pareto point values (points move when the pipeline changes); the figure is re-drawn."))
COL = {"dilek": (0.80, 0.70, 1.0), "add": (0.70, 0.93, 0.74), "del": (1.0, 0.72, 0.72), "ilp": (1.0, 0.96, 0.45),
       "style": (1.0, 0.96, 0.45), "content": (1.0, 0.72, 0.84), "legend": (0.86, 0.86, 0.86)}
AUTH = {"dilek": DILEK, "add": "Revision note", "del": "Revision note", "ilp": "Graph/ILP swap",
        "style": "Style: new runs", "content": "Content: Graph/ILP swap", "legend": "Legend"}

def norm(t):
    return unicodedata.normalize("NFKC", t)

def chars(path):
    pages = []
    for layout in extract_pages(path):
        cs = []
        def walk(o):
            if isinstance(o, LTChar):
                for ch in norm(o.get_text()):
                    if not re.match(r"[\s­-]", ch):
                        cs.append((ch, o.x0, o.y0, o.x1, o.y1))
            elif hasattr(o, "__iter__"):
                for x in o:
                    walk(x)
        walk(layout)
        pages.append(cs)
    return pages

def find(pages, page, quote):
    q = re.sub(r"[\s­-]", "", norm(quote).replace("'", "’"))
    q2 = re.sub(r"[\s­-]", "", norm(quote))
    hits = []
    for pi, cs in enumerate(pages):
        if page is not None and pi != page - 1:
            continue
        s = "".join(c[0] for c in cs)
        for qq in {q, q2}:
            i = s.find(qq)
            while i >= 0:
                hits.append((pi, i, len(qq)))
                i = s.find(qq, i + 1)
    return hits

def quads(cs):
    lines = []
    for c in cs:
        for L in lines:
            if abs(L["y0"] - c[2]) < 2.5 and c[1] >= L["x0"] - 60 and c[1] <= L["x1"] + 60:
                L["x0"] = min(L["x0"], c[1]); L["x1"] = max(L["x1"], c[3]); L["y0"] = min(L["y0"], c[2]); L["y1"] = max(L["y1"], c[4]); break
        else:
            lines.append({"x0": c[1], "x1": c[3], "y0": c[2], "y1": c[4]})
    return lines

def main():
    src, out = "vgc.pdf", "vgc_annotated.pdf"
    pages = chars(src)
    r = PdfReader(src); w = PdfWriter(); w.append(r)
    notes, missing = [], []
    for k, (kind, page, quote, comment) in enumerate(C):
        hits = find(pages, page, quote)
        if not hits:
            missing.append(quote); continue
        pi, i, n = hits[0]
        lines = quads(pages[pi][i:i + n])
        pg = w.pages[pi]; H = float(pg.mediabox.height); W = float(pg.mediabox.width)
        qp, xs, ys = [], [], []
        for L in lines:
            x0, x1, y0, y1 = L["x0"] - 0.5, L["x1"] + 0.5, L["y0"] - 1.0, L["y1"] + 0.8
            qp += [x0, y1, x1, y1, x0, y0, x1, y0]; xs += [x0, x1]; ys += [y0, y1]
        rect = [min(xs), min(ys), max(xs), max(ys)]
        col = COL[kind]
        ops = "/GS0 gs %.3f %.3f %.3f rg " % col + " ".join(
            "%.2f %.2f %.2f %.2f re f" % (L["x0"] - 0.5 - rect[0], L["y0"] - 1.0 - rect[1], L["x1"] - L["x0"] + 1, L["y1"] - L["y0"] + 1.8) for L in lines)
        ap = DecodedStreamObject(); ap.set_data(ops.encode())
        ap.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
                   NameObject("/BBox"): ArrayObject([FloatObject(0), FloatObject(0), FloatObject(rect[2] - rect[0]), FloatObject(rect[3] - rect[1])]),
                   NameObject("/Resources"): DictionaryObject({NameObject("/ExtGState"): DictionaryObject({NameObject("/GS0"): DictionaryObject({
                       NameObject("/BM"): NameObject("/Multiply"), NameObject("/ca"): FloatObject(0.55)})})})})
        apref = w._add_object(ap)
        annot = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Highlight"),
            NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
            NameObject("/QuadPoints"): ArrayObject([FloatObject(v) for v in qp]),
            NameObject("/C"): ArrayObject([FloatObject(v) for v in col]), NameObject("/CA"): FloatObject(0.55),
            NameObject("/T"): TextStringObject(AUTH[kind]), NameObject("/Contents"): TextStringObject(comment),
            NameObject("/F"): NumberObject(4), NameObject("/AP"): DictionaryObject({NameObject("/N"): apref})})
        ref = w._add_object(annot)
        if "/Annots" not in pg: pg[NameObject("/Annots")] = ArrayObject()
        pg["/Annots"].append(ref)
        frac = [[(L["x0"] - 0.5) / W, 1 - (L["y1"] + 0.8) / H, (L["x1"] - L["x0"] + 1) / W, (L["y1"] - L["y0"] + 1.8) / H] for L in lines]
        notes.append({"k": k, "kind": kind, "page": pi + 1, "quote": quote, "comment": comment, "rects": [[round(v, 5) for v in f] for f in frac]})
    w.write(out)
    json.dump(notes, open("notes.json", "w"), ensure_ascii=False, indent=1)
    print(len(notes), "annotations;", "missing:", missing)

main()
