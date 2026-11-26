# ToolQA pilot: end-to-end agent with compressed tool catalogues

Gate (`none` success >= 20% on both catalogues, each model): llama3.1_8b-instruct-q8_0 fails; qwen2.5_7b-instruct-q8_0 fails.

| model | cat | condition | n | success | Δ vs none | +/− | Holm p | finished | step cap | bad-arg steps | schema saving | episode prompt saving |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1 | A | none | 80 | 0.087 | +0.000 | 0/0 |  | 0.60 | 30 | 0.000 | 0.0% | 0.0% |
| llama3.1 | A | vgc_kind_b | 80 | 0.100 | +0.013 | 3/2 | 1.0 | 0.60 | 32 | 0.002 | 1.2% | 0.9% |
| llama3.1 | A | vgc_text@0.8 | 80 | 0.075 | -0.013 | 2/3 | 1.0 | 0.55 | 35 | 0.002 | 1.2% | -1.5% |
| llama3.1 | A | random@s | 80 | 0.125 | +0.037 | 4/1 | 1.0 | 0.61 | 31 | 0.000 | 3.5% | 1.1% |
| llama3.1 | A | vgc@0.8 | 80 | 0.075 | -0.013 | 2/3 | 1.0 | 0.55 | 36 | 0.002 | 4.2% | 0.3% |
| llama3.1 | A | last@s | 80 | 0.075 | -0.013 | 3/4 | 1.0 | 0.51 | 37 | 0.000 | 4.3% | -12.2% |
| llama3.1 | A | vgc@0.5 | 80 | 0.050 | -0.037 | 2/5 | 1.0 | 0.44 | 45 | 0.000 | 26.5% | 8.8% |
| llama3.1 | A | no_desc | 80 | 0.013 | -0.075 | 1/7 | 0.4922 | 0.39 | 45 | 0.003 | 57.1% | 13.6% |
| llama3.1 | B | none | 80 | 0.100 | +0.000 | 0/0 |  | 0.45 | 41 | 0.000 | 0.0% | 0.0% |
| llama3.1 | B | vgc_kind_b | 80 | 0.087 | -0.013 | 2/3 | 1.0 | 0.44 | 41 | 0.000 | 8.5% | 4.7% |
| llama3.1 | B | vgc_text@0.8 | 80 | 0.138 | +0.037 | 5/2 | 1.0 | 0.47 | 39 | 0.000 | 9.6% | 8.2% |
| llama3.1 | B | random@s | 80 | 0.075 | -0.025 | 1/3 | 1.0 | 0.40 | 46 | 0.001 | 11.5% | 1.8% |
| llama3.1 | B | vgc@0.8 | 80 | 0.138 | +0.037 | 4/1 | 1.0 | 0.51 | 36 | 0.000 | 11.5% | 11.7% |
| llama3.1 | B | last@s | 80 | 0.050 | -0.050 | 1/5 | 1.0 | 0.38 | 45 | 0.001 | 11.7% | 1.9% |
| llama3.1 | B | vgc@0.5 | 80 | 0.050 | -0.050 | 2/6 | 1.0 | 0.36 | 51 | 0.000 | 30.2% | 14.1% |
| llama3.1 | B | no_desc | 80 | 0.000 | -0.100 | 0/8 | 0.0547 | 0.16 | 65 | 0.000 | 47.9% | 26.5% |
| qwen2.5 | A | none | 80 | 0.163 | +0.000 | 0/0 |  | 0.62 | 29 | 0.000 | 0.0% | 0.0% |
| qwen2.5 | A | vgc_kind_b | 80 | 0.163 | +0.000 | 1/1 | 1.0 | 0.66 | 26 | 0.000 | 0.9% | -0.3% |
| qwen2.5 | A | vgc_text@0.8 | 80 | 0.138 | -0.025 | 1/3 | 1.0 | 0.72 | 22 | 0.000 | 3.9% | 13.5% |
| qwen2.5 | A | vgc@0.8 | 80 | 0.138 | -0.025 | 3/5 | 1.0 | 0.62 | 29 | 0.000 | 7.9% | 4.6% |
| qwen2.5 | A | random@s | 80 | 0.200 | +0.037 | 7/4 | 1.0 | 0.66 | 26 | 0.000 | 8.0% | 10.0% |
| qwen2.5 | A | last@s | 80 | 0.163 | +0.000 | 5/5 | 1.0 | 0.65 | 28 | 0.000 | 8.3% | 7.0% |
| qwen2.5 | A | vgc@0.5 | 80 | 0.050 | -0.113 | 1/10 | 0.0703 | 0.60 | 32 | 0.000 | 35.1% | 14.9% |
| qwen2.5 | A | no_desc | 80 | 0.013 | -0.150 | 0/12 | 0.0034 | 0.61 | 31 | 0.000 | 57.5% | 40.1% |
| qwen2.5 | B | none | 80 | 0.200 | +0.000 | 0/0 |  | 0.69 | 24 | 0.000 | 0.0% | 0.0% |
| qwen2.5 | B | vgc_kind_b | 80 | 0.188 | -0.013 | 4/5 | 1.0 | 0.71 | 23 | 0.000 | 11.2% | 10.6% |
| qwen2.5 | B | vgc_text@0.8 | 80 | 0.225 | +0.025 | 4/2 | 1.0 | 0.72 | 20 | 0.000 | 14.3% | 19.3% |
| qwen2.5 | B | last@s | 80 | 0.163 | -0.037 | 2/5 | 1.0 | 0.61 | 29 | 0.000 | 17.2% | 3.2% |
| qwen2.5 | B | random@s | 80 | 0.050 | -0.150 | 1/13 | 0.0092 | 0.62 | 29 | 0.000 | 17.2% | 9.4% |
| qwen2.5 | B | vgc@0.8 | 80 | 0.200 | +0.000 | 4/4 | 1.0 | 0.65 | 27 | 0.000 | 17.3% | 11.8% |
| qwen2.5 | B | vgc@0.5 | 80 | 0.037 | -0.163 | 1/14 | 0.0059 | 0.51 | 37 | 0.000 | 35.1% | 15.0% |
| qwen2.5 | B | no_desc | 80 | 0.013 | -0.188 | 0/15 | 0.0004 | 0.54 | 37 | 0.000 | 48.2% | 29.9% |

Exp 36 probe input:
- llama3.1_8b-instruct-q8_0 catalogue A: 0 optional-argument fills in the `none` episodes; fewer than MIN_FILLS=5.
- llama3.1_8b-instruct-q8_0 catalogue B: 7 optional-argument fills in the `none` episodes; at least MIN_FILLS=5.
- qwen2.5_7b-instruct-q8_0 catalogue A: 0 optional-argument fills in the `none` episodes; fewer than MIN_FILLS=5.
- qwen2.5_7b-instruct-q8_0 catalogue B: 30 optional-argument fills in the `none` episodes; at least MIN_FILLS=5.
