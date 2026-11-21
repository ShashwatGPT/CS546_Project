# E15: annotator and judge agreement on 200 atoms

Atoms with both labels: 200 (left out with a label missing: 0). Label counts (2 Faithful, 1 Partial, 0 Unfaithful): annotator 1 2: 114, 1: 48, 0: 38; annotator 2 2: 106, 1: 48, 0: 46.

`a1_vs_a2` on 0/1/2: Cohen's κ, linearly weighted κ, Spearman ρ; on `faithful_vs_not`: κ for label 2 against 0 or 1. `a<k>_vs_judge`: κ for label 2 against judge score ≥ 0.8; `weighted_kappa` with the judge binned ≥ 0.8 → 2, ≥ 0.5 → 1, else 0; ρ between the judge's score and the label. 95% percentile bootstrap intervals over atoms (2000 resamples, seed 0) for κ; the weighted κ intervals and the per-kind rows are in e15_agreement.csv. Text atoms are scored by the LLM judge, value atoms (enum, enum_value, default, optional_property) by the rule judges.

| group | comparison | scale | n | agreement | kappa | kappa_lo | kappa_hi | weighted_kappa | spearman |
|---|---|---|---|---|---|---|---|---|---|
| all | a1_vs_a2 | 0/1/2 | 200 | 0.705 | 0.506 | 0.405 | 0.601 | 0.602 | 0.685 |
| all | a1_vs_a2 | faithful_vs_not | 200 | 0.810 | 0.617 | 0.509 | 0.719 |  |  |
| all | a1_vs_judge | label2_vs_score>=0.8 | 200 | 0.750 | 0.503 | 0.387 | 0.613 | 0.495 | 0.592 |
| all | a2_vs_judge | label2_vs_score>=0.8 | 200 | 0.780 | 0.561 | 0.450 | 0.680 | 0.546 | 0.648 |
| text (LLM judge) | a1_vs_a2 | 0/1/2 | 128 | 0.609 | 0.345 | 0.212 | 0.475 | 0.435 | 0.528 |
| text (LLM judge) | a1_vs_a2 | faithful_vs_not | 128 | 0.734 | 0.467 | 0.311 | 0.607 |  |  |
| text (LLM judge) | a1_vs_judge | label2_vs_score>=0.8 | 128 | 0.719 | 0.438 | 0.277 | 0.582 | 0.416 | 0.513 |
| text (LLM judge) | a2_vs_judge | label2_vs_score>=0.8 | 128 | 0.750 | 0.500 | 0.344 | 0.651 | 0.456 | 0.566 |
| value (rule judges) | a1_vs_a2 | 0/1/2 | 72 | 0.875 | 0.781 | 0.647 | 0.901 | 0.846 | 0.902 |
| value (rule judges) | a1_vs_a2 | faithful_vs_not | 72 | 0.944 | 0.887 | 0.769 | 0.972 |  |  |
| value (rule judges) | a1_vs_judge | label2_vs_score>=0.8 | 72 | 0.806 | 0.618 | 0.435 | 0.779 | 0.592 | 0.690 |
| value (rule judges) | a2_vs_judge | label2_vs_score>=0.8 | 72 | 0.833 | 0.671 | 0.498 | 0.832 | 0.675 | 0.771 |
