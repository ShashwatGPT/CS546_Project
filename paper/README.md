# ACL draft (tracked against the proposal)

`vgc.tex` is the CS546 proposal grown into an 8-page ACL draft. Black: proposal text kept. Dark green (`\add`): added.
Red strikethrough (`\del`): deleted. `<placeholder: ...>` marks numbers not yet measured. Every number comes from
`runs/analysis/` and `runs/baselines/` on this branch.

Build: `pdflatex vgc && bibtex vgc && pdflatex vgc && pdflatex vgc`, then `python annotate.py` (needs pdfminer.six and
pypdf) to add the comment highlights: Dilek Hakkani-Tür's comments in purple ("Dilek: ..." and "Resolution: ..."),
notes on additions in light green, notes on deletions in light red. Output: `vgc_annotated.pdf` (committed as
`vgc_draft_tracked.pdf`). `fig_frontier.tex` is generated from `runs/analysis/exp36_pareto.csv`.
