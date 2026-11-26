# Exp 26: held-out catalogue (BFCL v3 live_simple + live_multiple), argument accuracy

| model | condition | accuracy | Δ vs none | schema saving | +/− | Holm p |
|---|---|---|---|---|---|---|
| qwen2.5 | none | 0.758 | +0.000 | 0.0% | 0/0 |  |
| qwen2.5 | vgc_kind_b_fmt | 0.762 | +0.003 | 9.1% | 14/12 | 1.0 |
| qwen2.5 | vgc_kind_b_short | 0.762 | +0.003 | 9.3% | 16/14 | 1.0 |
| qwen2.5 | vgc@0.95 | 0.720 | -0.038 | 16.1% | 13/36 | 0.0112 |
| qwen2.5 | first@0.5 | 0.672 | -0.087 | 16.2% | 17/69 | 0.0 |
| qwen2.5 | vgc_kind_b | 0.762 | +0.003 | 16.5% | 19/17 | 1.0 |
| qwen2.5 | llmlingua2@0.5 | 0.735 | -0.023 | 17.4% | 25/39 | 0.5171 |
| qwen2.5 | last@0.5 | 0.740 | -0.018 | 17.5% | 25/36 | 0.8001 |
| qwen2.5 | vgc_text@0.8 | 0.733 | -0.025 | 23.7% | 17/32 | 0.2663 |
| qwen2.5 | vgc@0.8 | 0.693 | -0.065 | 25.6% | 14/53 | 0.0 |
| qwen2.5 | vgc_kind_b_slimopt | 0.727 | -0.032 | 27.2% | 19/38 | 0.1144 |
| qwen2.5 | drop_optional_property | 0.645 | -0.113 | 29.8% | 12/80 | 0.0 |
| qwen2.5 | vgc@0.5 | 0.617 | -0.142 | 42.8% | 28/113 | 0.0 |
| qwen2.5 | no_desc | 0.582 | -0.177 | 43.8% | 29/135 | 0.0 |
| qwen2.5 | vgc_kind_b_rmopt | 0.413 | -0.345 | 50.8% | 17/224 | 0.0 |
| llama3.1 | none | 0.693 | +0.000 | 0.0% | 0/0 |  |
| llama3.1 | vgc_kind_b_fmt | 0.687 | -0.007 | 6.5% | 14/18 | 0.5966 |
| llama3.1 | vgc_kind_b_short | 0.675 | -0.018 | 6.7% | 15/26 | 0.4691 |
| llama3.1 | vgc_kind_b | 0.677 | -0.017 | 11.4% | 19/29 | 0.5802 |
| llama3.1 | vgc@0.95 | 0.645 | -0.048 | 14.0% | 23/52 | 0.0086 |
| llama3.1 | first@0.5 | 0.573 | -0.120 | 15.9% | 14/86 | 0.0 |
| llama3.1 | vgc_text@0.8 | 0.658 | -0.035 | 16.5% | 17/38 | 0.0323 |
| llama3.1 | llmlingua2@0.5 | 0.647 | -0.047 | 17.5% | 24/52 | 0.0106 |
| llama3.1 | last@0.5 | 0.643 | -0.050 | 17.6% | 26/56 | 0.0086 |
| llama3.1 | vgc@0.8 | 0.618 | -0.075 | 20.8% | 23/68 | 0.0 |
| llama3.1 | vgc_kind_b_slimopt | 0.675 | -0.018 | 22.9% | 33/44 | 0.5802 |
| llama3.1 | drop_optional_property | 0.538 | -0.155 | 29.6% | 12/105 | 0.0 |
| llama3.1 | vgc@0.5 | 0.520 | -0.173 | 42.6% | 22/126 | 0.0 |
| llama3.1 | no_desc | 0.503 | -0.190 | 43.7% | 24/138 | 0.0 |
| llama3.1 | vgc_kind_b_rmopt | 0.433 | -0.260 | 46.4% | 30/186 | 0.0 |

## VGC-Adapt, frozen rules (mean over 500 splits; accuracy change vs none and saving on the tasks outside the 50)

| model | optional fills | u | chosen on all tasks | remove chosen | probe | labelled rule | fixed vgc_kind_b | baselines tuned on 50 labels |
|---|---|---|---|---|---|---|---|---|
| qwen2.5 | 637 | 0.181 | vgc_kind_b_fmt | 0% | +0.003 / 9.1% | -0.000 / 10.7% | +0.004 / 16.5% | -0.017 / 10.7% |
| llama3.1 | 761 | 0.159 | vgc_kind_b_fmt | 0% | -0.007 / 6.5% | -0.012 / 11.4% | -0.017 / 11.4% | -0.019 / 6.1% |

- qwen2.5: vanilla reply held an ungrounded optional value on 88 tasks; removing optional properties there: 4 gained, 45 lost (-0.466 per task).
- qwen2.5: vanilla reply did not hold an ungrounded optional value on 512 tasks; removing optional properties there: 9 gained, 177 lost (-0.328 per task).
- llama3.1: vanilla reply held an ungrounded optional value on 100 tasks; removing optional properties there: 7 gained, 34 lost (-0.270 per task).
- llama3.1: vanilla reply did not hold an ungrounded optional value on 500 tasks; removing optional properties there: 21 gained, 146 lost (-0.250 per task).
