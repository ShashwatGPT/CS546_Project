# VGC results

Downstream accuracy for `vgc@τ` is in `runs/baselines/summary.md`, beside the baselines.

## Scoring cost and failures

| model | tools | atoms | regeneration_requests | judge_requests | regeneration_failure_rate | judge_failure_rate | prompt_tokens | completion_tokens | tool_seconds_regenerate | tool_seconds_judge |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | 5223 | 58164 | 58164 | 29523 | 0.008 | 0.000 | 37132795 | 3464820 | 64618.600 | 62758.670 |
| qwen2.5_7b-instruct-q8_0 | 5517 | 58164 | 58164 | 32027 | 0.008 | 0.000 | 37952703 | 3786650 | 53993.860 | 67421.970 |

## RQ1: redundancy by component (per-atom fidelity scores)

`pass@τ` is the share of atoms of that kind whose reconstruction scored at least τ.

| model | dataset | kind | n | mean | median | min | max | pass@0.95 | pass@0.9 | pass@0.8 | pass@0.5 | mean_chars |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | metatool | description | 199 | 0.358 | 0.300 | 0.000 | 1.000 | 0.035 | 0.035 | 0.080 | 0.442 | 110.221 |
| llama3.1_8b-instruct-q8_0 | metatool | description_sentence | 92 | 0.356 | 0.340 | 0.000 | 1.000 | 0.033 | 0.033 | 0.098 | 0.489 | 55.413 |
| llama3.1_8b-instruct-q8_0 | bfcl | default | 107 | 0.458 | 0.000 | 0.000 | 1.000 | 0.458 | 0.458 | 0.458 | 0.458 | 18.206 |
| llama3.1_8b-instruct-q8_0 | bfcl | description | 753 | 0.725 | 0.800 | 0.000 | 1.000 | 0.336 | 0.337 | 0.567 | 0.907 | 94.761 |
| llama3.1_8b-instruct-q8_0 | bfcl | description_sentence | 27 | 0.500 | 0.500 | 0.000 | 1.000 | 0.111 | 0.111 | 0.222 | 0.704 | 71.259 |
| llama3.1_8b-instruct-q8_0 | bfcl | enum | 124 | 0.137 | 0.000 | 0.000 | 1.000 | 0.137 | 0.137 | 0.137 | 0.137 | 55.452 |
| llama3.1_8b-instruct-q8_0 | bfcl | enum_value | 469 | 0.456 | 0.000 | 0.000 | 1.000 | 0.456 | 0.456 | 0.456 | 0.456 | 12.017 |
| llama3.1_8b-instruct-q8_0 | bfcl | optional_property | 547 | 0.062 | 0.000 | 0.000 | 1.000 | 0.016 | 0.016 | 0.016 | 0.084 | 104.463 |
| llama3.1_8b-instruct-q8_0 | bfcl | param_description | 2146 | 0.676 | 0.500 | 0.000 | 1.000 | 0.401 | 0.403 | 0.483 | 0.869 | 67.355 |
| llama3.1_8b-instruct-q8_0 | bfcl | param_description_sentence | 1065 | 0.600 | 0.500 | 0.000 | 1.000 | 0.315 | 0.317 | 0.407 | 0.819 | 35.173 |
| llama3.1_8b-instruct-q8_0 | rotbench | description | 305 | 0.579 | 0.500 | 0.000 | 1.000 | 0.207 | 0.207 | 0.334 | 0.793 | 93.249 |
| llama3.1_8b-instruct-q8_0 | rotbench | description_sentence | 132 | 0.409 | 0.500 | 0.000 | 1.000 | 0.098 | 0.098 | 0.121 | 0.636 | 64.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | optional_property | 868 | 0.041 | 0.000 | 0.000 | 1.000 | 0.024 | 0.024 | 0.024 | 0.026 | 87.583 |
| llama3.1_8b-instruct-q8_0 | rotbench | param_description | 1187 | 0.542 | 0.500 | 0.000 | 1.000 | 0.265 | 0.265 | 0.297 | 0.759 | 86.966 |
| llama3.1_8b-instruct-q8_0 | rotbench | param_description_sentence | 576 | 0.420 | 0.500 | 0.000 | 1.000 | 0.115 | 0.116 | 0.156 | 0.658 | 63.778 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | description | 3944 | 0.467 | 0.500 | 0.000 | 1.000 | 0.118 | 0.122 | 0.215 | 0.694 | 90.952 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | description_sentence | 1490 | 0.344 | 0.500 | 0.000 | 1.000 | 0.051 | 0.051 | 0.074 | 0.565 | 57.917 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | optional_property | 9998 | 0.038 | 0.000 | 0.000 | 1.000 | 0.023 | 0.023 | 0.023 | 0.025 | 85.603 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | param_description | 14516 | 0.468 | 0.500 | 0.000 | 1.000 | 0.207 | 0.207 | 0.233 | 0.680 | 84.955 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 6692 | 0.429 | 0.500 | 0.000 | 1.000 | 0.110 | 0.111 | 0.164 | 0.673 | 61.960 |
| qwen2.5_7b-instruct-q8_0 | metatool | description | 199 | 0.428 | 0.500 | 0.000 | 1.000 | 0.025 | 0.025 | 0.126 | 0.573 | 110.221 |
| qwen2.5_7b-instruct-q8_0 | metatool | description_sentence | 92 | 0.420 | 0.500 | 0.000 | 1.000 | 0.011 | 0.011 | 0.109 | 0.630 | 55.413 |
| qwen2.5_7b-instruct-q8_0 | bfcl | default | 107 | 0.505 | 1.000 | 0.000 | 1.000 | 0.505 | 0.505 | 0.505 | 0.505 | 18.206 |
| qwen2.5_7b-instruct-q8_0 | bfcl | description | 753 | 0.821 | 0.850 | 0.000 | 1.000 | 0.410 | 0.424 | 0.776 | 0.979 | 94.761 |
| qwen2.5_7b-instruct-q8_0 | bfcl | description_sentence | 27 | 0.627 | 0.667 | 0.000 | 1.000 | 0.148 | 0.148 | 0.481 | 0.815 | 71.259 |
| qwen2.5_7b-instruct-q8_0 | bfcl | enum | 124 | 0.210 | 0.000 | 0.000 | 1.000 | 0.210 | 0.210 | 0.210 | 0.210 | 55.452 |
| qwen2.5_7b-instruct-q8_0 | bfcl | enum_value | 469 | 0.124 | 0.000 | 0.000 | 1.000 | 0.124 | 0.124 | 0.124 | 0.124 | 12.017 |
| qwen2.5_7b-instruct-q8_0 | bfcl | optional_property | 547 | 0.064 | 0.000 | 0.000 | 1.000 | 0.026 | 0.026 | 0.026 | 0.080 | 104.463 |
| qwen2.5_7b-instruct-q8_0 | bfcl | param_description | 2146 | 0.698 | 0.800 | 0.000 | 1.000 | 0.400 | 0.402 | 0.503 | 0.910 | 67.355 |
| qwen2.5_7b-instruct-q8_0 | bfcl | param_description_sentence | 1065 | 0.605 | 0.500 | 0.000 | 1.000 | 0.225 | 0.225 | 0.346 | 0.889 | 35.173 |
| qwen2.5_7b-instruct-q8_0 | rotbench | description | 305 | 0.595 | 0.500 | 0.000 | 1.000 | 0.180 | 0.180 | 0.315 | 0.833 | 93.249 |
| qwen2.5_7b-instruct-q8_0 | rotbench | description_sentence | 132 | 0.489 | 0.500 | 0.000 | 1.000 | 0.053 | 0.053 | 0.129 | 0.795 | 64.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | optional_property | 868 | 0.072 | 0.000 | 0.000 | 1.000 | 0.068 | 0.068 | 0.068 | 0.074 | 87.583 |
| qwen2.5_7b-instruct-q8_0 | rotbench | param_description | 1187 | 0.563 | 0.500 | 0.000 | 1.000 | 0.250 | 0.250 | 0.310 | 0.794 | 86.966 |
| qwen2.5_7b-instruct-q8_0 | rotbench | param_description_sentence | 576 | 0.466 | 0.500 | 0.000 | 1.000 | 0.094 | 0.094 | 0.179 | 0.729 | 63.778 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | description | 4223 | 0.509 | 0.500 | 0.000 | 1.000 | 0.117 | 0.117 | 0.217 | 0.766 | 90.878 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | description_sentence | 1606 | 0.440 | 0.500 | 0.000 | 1.000 | 0.027 | 0.027 | 0.088 | 0.743 | 57.850 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | optional_property | 10671 | 0.063 | 0.000 | 0.000 | 1.000 | 0.061 | 0.061 | 0.061 | 0.063 | 85.689 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | param_description | 15591 | 0.491 | 0.500 | 0.000 | 1.000 | 0.206 | 0.206 | 0.260 | 0.705 | 84.991 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 7113 | 0.488 | 0.500 | 0.000 | 1.000 | 0.092 | 0.092 | 0.193 | 0.767 | 62.287 |

## RQ3: name peakedness against savings at a fixed accuracy

savings@A: per tool, the largest share of its schema characters deleted by any `vgc@τ` or `vgc_text@τ` while the accuracy of the tasks whose gold call uses it stays at least A × its accuracy under no compression (0 when no condition qualifies). Tools whose tasks all fail under no compression are left out and counted. ρ is Spearman's, with a 95% bootstrap interval over tools. Per-tool rows: `runs/vgc/rq3_savings_at_accuracy.csv`.

| model | dataset | A | tools | tools_failing_under_none | tasks | mean_savings | rho_peakedness | rho_peakedness_ci | rho_name_agreement | rho_name_agreement_ci |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | 1.000 | 476 | 57 | 541 | 0.417 | 0.000 | [-0.09, +0.09] | -0.037 | [-0.13, +0.05] |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.900 | 476 | 57 | 541 | 0.417 | 0.000 | [-0.09, +0.09] | -0.037 | [-0.13, +0.05] |
| llama3.1_8b-instruct-q8_0 | metatool | 1.000 | 149 | 44 | 859 | 0.185 | 0.181 | [+0.04, +0.33] | 0.182 | [+0.01, +0.36] |
| llama3.1_8b-instruct-q8_0 | metatool | 0.900 | 149 | 44 | 859 | 0.196 | 0.175 | [+0.04, +0.32] | 0.165 | [-0.01, +0.34] |
| llama3.1_8b-instruct-q8_0 | rotbench | 1.000 | 22 | 70 | 85 | 0.186 | 0.300 | [-0.17, +0.67] | 0.277 | [-0.16, +0.65] |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.900 | 22 | 70 | 85 | 0.186 | 0.300 | [-0.17, +0.67] | 0.277 | [-0.16, +0.65] |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 1.000 | 128 | 1047 | 316 | 0.000 | 0.000 | [+0.00, +0.00] | 0.000 | [+0.00, +0.00] |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.900 | 128 | 1047 | 316 | 0.000 | 0.000 | [+0.00, +0.00] | 0.000 | [+0.00, +0.00] |
| qwen2.5_7b-instruct-q8_0 | bfcl | 1.000 | 512 | 21 | 577 | 0.434 | 0.077 | [-0.01, +0.17] | 0.005 | [-0.08, +0.09] |
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.900 | 512 | 21 | 577 | 0.434 | 0.077 | [-0.01, +0.17] | 0.005 | [-0.08, +0.09] |
| qwen2.5_7b-instruct-q8_0 | metatool | 1.000 | 164 | 29 | 903 | 0.204 | 0.151 | [+0.01, +0.30] | 0.033 | [-0.09, +0.17] |
| qwen2.5_7b-instruct-q8_0 | metatool | 0.900 | 164 | 29 | 903 | 0.209 | 0.165 | [+0.02, +0.31] | 0.030 | [-0.09, +0.17] |
| qwen2.5_7b-instruct-q8_0 | rotbench | 1.000 | 28 | 64 | 109 | 0.206 | 0.016 | [-0.37, +0.42] | 0.263 | [-0.23, +0.61] |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.900 | 28 | 64 | 109 | 0.215 | 0.071 | [-0.32, +0.48] | 0.255 | [-0.24, +0.61] |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 1.000 | 223 | 952 | 447 | 0.000 | 0.000 | [+0.00, +0.00] | 0.000 | [+0.00, +0.00] |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.900 | 223 | 952 | 447 | 0.000 | 0.000 | [+0.00, +0.00] | 0.000 | [+0.00, +0.00] |

## RQ3 (secondary): name peakedness against grid compressibility

Peakedness (N=32, t=0.4, α=0.2): share of sampled names within normalized edit distance α of the greedy name. Name agreement: share within α of the actual name. Compressibility: mean share of the schema deleted over the τ grid. Spearman ρ per dataset.

| model | dataset | tools | mean_peakedness | mean_name_agreement | mean_exact_name | spearman_peakedness_vs_compressibility | spearman_peakedness_vs_mean_score | spearman_name_agreement_vs_compressibility | spearman_name_agreement_vs_mean_score |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | all | 5223 | 0.790 | 0.099 | 0.071 | -0.070 | -0.003 | 0.137 | 0.135 |
| llama3.1_8b-instruct-q8_0 | metatool | 199 | 0.695 | 0.068 | 0.051 | 0.154 | 0.169 | 0.081 | 0.089 |
| llama3.1_8b-instruct-q8_0 | bfcl | 753 | 0.784 | 0.166 | 0.126 | 0.023 | 0.021 | -0.015 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench | 318 | 0.801 | 0.172 | 0.142 | 0.026 | 0.082 | 0.095 | 0.183 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 4251 | 0.795 | 0.088 | 0.062 | -0.072 | -0.000 | 0.131 | 0.117 |
| qwen2.5_7b-instruct-q8_0 | all | 5517 | 0.892 | 0.102 | 0.080 | 0.055 | 0.079 | 0.101 | 0.079 |
| qwen2.5_7b-instruct-q8_0 | metatool | 199 | 0.876 | 0.022 | 0.017 | -0.016 | -0.019 | 0.136 | 0.101 |
| qwen2.5_7b-instruct-q8_0 | bfcl | 753 | 0.924 | 0.210 | 0.176 | 0.097 | 0.072 | 0.041 | 0.080 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 318 | 0.905 | 0.188 | 0.159 | 0.093 | 0.155 | 0.038 | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 4545 | 0.888 | 0.088 | 0.067 | 0.022 | 0.054 | 0.069 | 0.031 |

### By peakedness tercile

| model | tercile | tools | peakedness_range | mean_score | compressibility | saved@0.95 | saved@0.9 | saved@0.8 | saved@0.7 | saved@0.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | low | 1741 | 0.06–0.72 | 0.413 | 0.232 | 0.078 | 0.079 | 0.111 | 0.111 | 0.299 |
| llama3.1_8b-instruct-q8_0 | middle | 1741 | 0.72–0.97 | 0.394 | 0.217 | 0.077 | 0.078 | 0.108 | 0.108 | 0.277 |
| llama3.1_8b-instruct-q8_0 | high | 1741 | 0.97–1.00 | 0.399 | 0.203 | 0.085 | 0.086 | 0.110 | 0.110 | 0.249 |
| qwen2.5_7b-instruct-q8_0 | low | 1839 | 0.12–0.91 | 0.410 | 0.228 | 0.063 | 0.063 | 0.095 | 0.096 | 0.306 |
| qwen2.5_7b-instruct-q8_0 | middle | 1839 | 0.91–1.00 | 0.475 | 0.267 | 0.106 | 0.107 | 0.162 | 0.162 | 0.337 |
| qwen2.5_7b-instruct-q8_0 | high | 1839 | 1.00–1.00 | 0.395 | 0.200 | 0.065 | 0.066 | 0.093 | 0.093 | 0.265 |
