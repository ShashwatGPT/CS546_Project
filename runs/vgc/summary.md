# VGC results

Downstream accuracy for `vgc@τ` is in `runs/baselines/summary.md`, beside the baselines.

## Scoring cost and failures

| model | tools | atoms | regeneration_requests | judge_requests | regeneration_failure_rate | judge_failure_rate | prompt_tokens | completion_tokens | tool_seconds_regenerate | tool_seconds_judge |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | 6988 | 58164 | 58164 | 40587 | 0.008 | 0.000 | 39396603 | 4226870 | 64618.600 | 78425.440 |
| llama3.3_70b-instruct-q4_K_M | 6988 | 58164 | 58164 | 40468 | 0.000 | 0.000 | 39386121 | 3865067 | 144897.260 | 63681.150 |
| qwen2.5_14b-instruct-q8_0 | 6988 | 58164 | 58164 | 41003 | 0.003 | 0.000 | 39767849 | 4232711 | 68189.660 | 61911.110 |
| qwen2.5_32b-instruct-q8_0 | 6988 | 58164 | 58164 | 40444 | 0.001 | 0.000 | 39596152 | 4122475 | 97954.990 | 59459.040 |
| qwen2.5_7b-instruct-q8_0 | 6988 | 58164 | 58164 | 41416 | 0.008 | 0.000 | 39931695 | 4462810 | 53993.860 | 81458.790 |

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
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.453 | 0.500 | 0.000 | 1.000 | 0.114 | 0.117 | 0.207 | 0.673 | 90.650 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | description_sentence | 2174 | 0.334 | 0.500 | 0.000 | 1.000 | 0.048 | 0.048 | 0.069 | 0.552 | 56.972 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.037 | 0.000 | 0.000 | 1.000 | 0.022 | 0.022 | 0.022 | 0.025 | 85.092 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.447 | 0.500 | 0.000 | 1.000 | 0.197 | 0.197 | 0.221 | 0.650 | 84.309 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 9439 | 0.424 | 0.500 | 0.000 | 1.000 | 0.110 | 0.111 | 0.163 | 0.665 | 61.686 |
| llama3.3_70b-instruct-q4_K_M | metatool | description | 199 | 0.431 | 0.500 | 0.000 | 1.000 | 0.060 | 0.060 | 0.121 | 0.533 | 110.221 |
| llama3.3_70b-instruct-q4_K_M | metatool | description_sentence | 92 | 0.439 | 0.500 | 0.000 | 1.000 | 0.011 | 0.011 | 0.130 | 0.663 | 55.413 |
| llama3.3_70b-instruct-q4_K_M | bfcl | default | 107 | 0.589 | 1.000 | 0.000 | 1.000 | 0.589 | 0.589 | 0.589 | 0.589 | 18.206 |
| llama3.3_70b-instruct-q4_K_M | bfcl | description | 753 | 0.779 | 0.850 | 0.000 | 1.000 | 0.416 | 0.422 | 0.668 | 0.942 | 94.761 |
| llama3.3_70b-instruct-q4_K_M | bfcl | description_sentence | 27 | 0.629 | 0.600 | 0.000 | 1.000 | 0.111 | 0.111 | 0.296 | 0.963 | 71.259 |
| llama3.3_70b-instruct-q4_K_M | bfcl | enum | 124 | 0.177 | 0.000 | 0.000 | 1.000 | 0.177 | 0.177 | 0.177 | 0.177 | 55.452 |
| llama3.3_70b-instruct-q4_K_M | bfcl | enum_value | 469 | 0.580 | 1.000 | 0.000 | 1.000 | 0.580 | 0.580 | 0.580 | 0.580 | 12.017 |
| llama3.3_70b-instruct-q4_K_M | bfcl | optional_property | 547 | 0.080 | 0.000 | 0.000 | 1.000 | 0.038 | 0.038 | 0.038 | 0.104 | 104.463 |
| llama3.3_70b-instruct-q4_K_M | bfcl | param_description | 2146 | 0.732 | 0.800 | 0.000 | 1.000 | 0.438 | 0.442 | 0.555 | 0.932 | 67.355 |
| llama3.3_70b-instruct-q4_K_M | bfcl | param_description_sentence | 1065 | 0.647 | 0.600 | 0.000 | 1.000 | 0.324 | 0.326 | 0.452 | 0.875 | 35.173 |
| llama3.3_70b-instruct-q4_K_M | rotbench | description | 305 | 0.628 | 0.500 | 0.000 | 1.000 | 0.230 | 0.230 | 0.367 | 0.856 | 93.249 |
| llama3.3_70b-instruct-q4_K_M | rotbench | description_sentence | 132 | 0.382 | 0.500 | 0.000 | 1.000 | 0.068 | 0.068 | 0.129 | 0.598 | 64.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | optional_property | 868 | 0.076 | 0.000 | 0.000 | 1.000 | 0.076 | 0.076 | 0.076 | 0.076 | 87.583 |
| llama3.3_70b-instruct-q4_K_M | rotbench | param_description | 1187 | 0.599 | 0.500 | 0.000 | 1.000 | 0.273 | 0.276 | 0.340 | 0.842 | 86.966 |
| llama3.3_70b-instruct-q4_K_M | rotbench | param_description_sentence | 576 | 0.517 | 0.500 | 0.000 | 1.000 | 0.148 | 0.151 | 0.238 | 0.769 | 63.778 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | description | 5601 | 0.510 | 0.500 | 0.000 | 1.000 | 0.142 | 0.142 | 0.245 | 0.757 | 90.650 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | description_sentence | 2174 | 0.322 | 0.500 | 0.000 | 1.000 | 0.049 | 0.049 | 0.092 | 0.506 | 56.972 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | optional_property | 14229 | 0.070 | 0.000 | 0.000 | 1.000 | 0.069 | 0.069 | 0.069 | 0.070 | 85.092 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | param_description | 20919 | 0.504 | 0.500 | 0.000 | 1.000 | 0.213 | 0.216 | 0.265 | 0.729 | 84.309 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | param_description_sentence | 9439 | 0.525 | 0.500 | 0.000 | 1.000 | 0.172 | 0.173 | 0.259 | 0.769 | 61.686 |
| qwen2.5_14b-instruct-q8_0 | metatool | description | 199 | 0.465 | 0.500 | 0.000 | 1.000 | 0.045 | 0.045 | 0.166 | 0.613 | 110.221 |
| qwen2.5_14b-instruct-q8_0 | metatool | description_sentence | 92 | 0.421 | 0.500 | 0.000 | 1.000 | 0.011 | 0.011 | 0.109 | 0.674 | 55.413 |
| qwen2.5_14b-instruct-q8_0 | bfcl | default | 107 | 0.570 | 1.000 | 0.000 | 1.000 | 0.570 | 0.570 | 0.570 | 0.570 | 18.206 |
| qwen2.5_14b-instruct-q8_0 | bfcl | description | 753 | 0.844 | 0.850 | 0.000 | 1.000 | 0.450 | 0.462 | 0.825 | 0.989 | 94.761 |
| qwen2.5_14b-instruct-q8_0 | bfcl | description_sentence | 27 | 0.719 | 0.850 | 0.000 | 1.000 | 0.296 | 0.296 | 0.630 | 0.889 | 71.259 |
| qwen2.5_14b-instruct-q8_0 | bfcl | enum | 124 | 0.210 | 0.000 | 0.000 | 1.000 | 0.210 | 0.210 | 0.210 | 0.210 | 55.452 |
| qwen2.5_14b-instruct-q8_0 | bfcl | enum_value | 469 | 0.510 | 1.000 | 0.000 | 1.000 | 0.510 | 0.510 | 0.510 | 0.510 | 12.017 |
| qwen2.5_14b-instruct-q8_0 | bfcl | optional_property | 547 | 0.060 | 0.000 | 0.000 | 1.000 | 0.020 | 0.020 | 0.020 | 0.088 | 104.463 |
| qwen2.5_14b-instruct-q8_0 | bfcl | param_description | 2146 | 0.739 | 0.800 | 0.000 | 1.000 | 0.447 | 0.450 | 0.580 | 0.929 | 67.355 |
| qwen2.5_14b-instruct-q8_0 | bfcl | param_description_sentence | 1065 | 0.691 | 0.600 | 0.000 | 1.000 | 0.353 | 0.353 | 0.479 | 0.939 | 35.173 |
| qwen2.5_14b-instruct-q8_0 | rotbench | description | 305 | 0.598 | 0.500 | 0.000 | 1.000 | 0.138 | 0.138 | 0.325 | 0.846 | 93.249 |
| qwen2.5_14b-instruct-q8_0 | rotbench | description_sentence | 132 | 0.472 | 0.500 | 0.000 | 1.000 | 0.091 | 0.091 | 0.174 | 0.735 | 64.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench | optional_property | 868 | 0.096 | 0.000 | 0.000 | 1.000 | 0.093 | 0.093 | 0.093 | 0.098 | 87.583 |
| qwen2.5_14b-instruct-q8_0 | rotbench | param_description | 1187 | 0.603 | 0.500 | 0.000 | 1.000 | 0.271 | 0.277 | 0.379 | 0.831 | 86.966 |
| qwen2.5_14b-instruct-q8_0 | rotbench | param_description_sentence | 576 | 0.512 | 0.500 | 0.000 | 1.000 | 0.137 | 0.137 | 0.233 | 0.781 | 63.778 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.508 | 0.500 | 0.000 | 1.000 | 0.076 | 0.076 | 0.222 | 0.762 | 90.650 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | description_sentence | 2174 | 0.411 | 0.500 | 0.000 | 1.000 | 0.057 | 0.057 | 0.105 | 0.684 | 56.972 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.085 | 0.000 | 0.000 | 1.000 | 0.084 | 0.084 | 0.084 | 0.086 | 85.092 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.508 | 0.500 | 0.000 | 1.000 | 0.214 | 0.217 | 0.300 | 0.717 | 84.309 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 9439 | 0.530 | 0.500 | 0.000 | 1.000 | 0.159 | 0.159 | 0.267 | 0.787 | 61.686 |
| qwen2.5_32b-instruct-q8_0 | metatool | description | 199 | 0.480 | 0.500 | 0.000 | 1.000 | 0.040 | 0.040 | 0.206 | 0.628 | 110.221 |
| qwen2.5_32b-instruct-q8_0 | metatool | description_sentence | 92 | 0.326 | 0.300 | 0.000 | 1.000 | 0.022 | 0.022 | 0.109 | 0.435 | 55.413 |
| qwen2.5_32b-instruct-q8_0 | bfcl | default | 107 | 0.551 | 1.000 | 0.000 | 1.000 | 0.551 | 0.551 | 0.551 | 0.551 | 18.206 |
| qwen2.5_32b-instruct-q8_0 | bfcl | description | 753 | 0.853 | 0.850 | 0.000 | 1.000 | 0.458 | 0.477 | 0.846 | 0.996 | 94.761 |
| qwen2.5_32b-instruct-q8_0 | bfcl | description_sentence | 27 | 0.535 | 0.500 | 0.000 | 1.000 | 0.111 | 0.111 | 0.370 | 0.778 | 71.259 |
| qwen2.5_32b-instruct-q8_0 | bfcl | enum | 124 | 0.161 | 0.000 | 0.000 | 1.000 | 0.161 | 0.161 | 0.161 | 0.161 | 55.452 |
| qwen2.5_32b-instruct-q8_0 | bfcl | enum_value | 469 | 0.616 | 1.000 | 0.000 | 1.000 | 0.616 | 0.616 | 0.616 | 0.616 | 12.017 |
| qwen2.5_32b-instruct-q8_0 | bfcl | optional_property | 547 | 0.076 | 0.000 | 0.000 | 1.000 | 0.026 | 0.026 | 0.026 | 0.097 | 104.463 |
| qwen2.5_32b-instruct-q8_0 | bfcl | param_description | 2146 | 0.748 | 0.800 | 0.000 | 1.000 | 0.452 | 0.458 | 0.595 | 0.935 | 67.355 |
| qwen2.5_32b-instruct-q8_0 | bfcl | param_description_sentence | 1065 | 0.612 | 0.500 | 0.000 | 1.000 | 0.295 | 0.295 | 0.400 | 0.850 | 35.173 |
| qwen2.5_32b-instruct-q8_0 | rotbench | description | 305 | 0.627 | 0.600 | 0.000 | 1.000 | 0.148 | 0.148 | 0.370 | 0.882 | 93.249 |
| qwen2.5_32b-instruct-q8_0 | rotbench | description_sentence | 132 | 0.358 | 0.500 | 0.000 | 1.000 | 0.045 | 0.045 | 0.098 | 0.576 | 64.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench | optional_property | 868 | 0.061 | 0.000 | 0.000 | 1.000 | 0.047 | 0.047 | 0.047 | 0.073 | 87.583 |
| qwen2.5_32b-instruct-q8_0 | rotbench | param_description | 1187 | 0.622 | 0.500 | 0.000 | 1.000 | 0.273 | 0.275 | 0.383 | 0.860 | 86.966 |
| qwen2.5_32b-instruct-q8_0 | rotbench | param_description_sentence | 576 | 0.473 | 0.500 | 0.000 | 1.000 | 0.135 | 0.137 | 0.194 | 0.726 | 63.778 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.527 | 0.500 | 0.000 | 1.000 | 0.091 | 0.091 | 0.251 | 0.774 | 90.650 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | description_sentence | 2174 | 0.308 | 0.315 | 0.000 | 1.000 | 0.035 | 0.035 | 0.072 | 0.497 | 56.972 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.049 | 0.000 | 0.000 | 1.000 | 0.036 | 0.036 | 0.036 | 0.061 | 85.092 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.531 | 0.500 | 0.000 | 1.000 | 0.224 | 0.225 | 0.316 | 0.746 | 84.309 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 9439 | 0.470 | 0.500 | 0.000 | 1.000 | 0.145 | 0.146 | 0.208 | 0.713 | 61.686 |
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
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.496 | 0.500 | 0.000 | 1.000 | 0.110 | 0.111 | 0.205 | 0.750 | 90.650 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | description_sentence | 2174 | 0.428 | 0.500 | 0.000 | 1.000 | 0.025 | 0.025 | 0.080 | 0.724 | 56.972 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.065 | 0.000 | 0.000 | 1.000 | 0.062 | 0.062 | 0.062 | 0.064 | 85.092 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.479 | 0.500 | 0.000 | 1.000 | 0.200 | 0.200 | 0.252 | 0.689 | 84.309 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | param_description_sentence | 9439 | 0.486 | 0.500 | 0.000 | 1.000 | 0.092 | 0.092 | 0.193 | 0.764 | 61.686 |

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
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 1.000 | 128 | 1047 | 316 | 0.225 | 0.067 | [-0.11, +0.24] | 0.087 | [-0.08, +0.25] |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.900 | 128 | 1047 | 316 | 0.225 | 0.067 | [-0.11, +0.24] | 0.087 | [-0.08, +0.25] |
| llama3.3_70b-instruct-q4_K_M | bfcl | 1.000 | 512 | 21 | 577 | 0.436 | -0.019 | [-0.10, +0.07] | -0.003 | [-0.09, +0.08] |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.900 | 512 | 21 | 577 | 0.436 | -0.019 | [-0.10, +0.07] | -0.003 | [-0.09, +0.08] |
| llama3.3_70b-instruct-q4_K_M | metatool | 1.000 | 167 | 26 | 929 | 0.228 | 0.177 | [+0.02, +0.32] | 0.088 | [-0.08, +0.22] |
| llama3.3_70b-instruct-q4_K_M | metatool | 0.900 | 167 | 26 | 929 | 0.230 | 0.173 | [+0.01, +0.32] | 0.087 | [-0.08, +0.22] |
| llama3.3_70b-instruct-q4_K_M | rotbench | 1.000 | 16 | 76 | 78 | 0.204 | -0.528 | [-0.84, +0.00] | 0.091 | [-0.24, +0.43] |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.900 | 16 | 76 | 78 | 0.204 | -0.528 | [-0.84, +0.00] | 0.091 | [-0.24, +0.43] |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 1.000 | 8 | 33 | 172 | 0.251 | 0.083 | [-0.47, +0.54] | 0.000 | [+0.00, +0.00] |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.900 | 8 | 33 | 172 | 0.251 | 0.083 | [-0.47, +0.54] | 0.000 | [+0.00, +0.00] |
| qwen2.5_14b-instruct-q8_0 | bfcl | 1.000 | 516 | 17 | 582 | 0.443 | -0.081 | [-0.17, +0.01] | -0.001 | [-0.09, +0.08] |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.900 | 516 | 17 | 582 | 0.443 | -0.081 | [-0.17, +0.01] | -0.001 | [-0.09, +0.08] |
| qwen2.5_14b-instruct-q8_0 | metatool | 1.000 | 166 | 27 | 926 | 0.306 | 0.109 | [-0.05, +0.26] | 0.065 | [-0.09, +0.22] |
| qwen2.5_14b-instruct-q8_0 | metatool | 0.900 | 166 | 27 | 926 | 0.306 | 0.109 | [-0.05, +0.26] | 0.065 | [-0.09, +0.22] |
| qwen2.5_14b-instruct-q8_0 | rotbench | 1.000 | 40 | 52 | 136 | 0.249 | 0.269 | [-0.00, +0.52] | 0.040 | [-0.27, +0.30] |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.900 | 40 | 52 | 136 | 0.249 | 0.269 | [-0.00, +0.52] | 0.040 | [-0.27, +0.30] |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 1.000 | 21 | 20 | 231 | 0.268 | -0.049 | [-0.50, +0.39] | 0.125 | [-0.26, +0.48] |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.900 | 21 | 20 | 231 | 0.268 | -0.049 | [-0.50, +0.39] | 0.125 | [-0.26, +0.48] |
| qwen2.5_32b-instruct-q8_0 | bfcl | 1.000 | 520 | 13 | 585 | 0.448 | 0.092 | [+0.00, +0.18] | 0.025 | [-0.06, +0.11] |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.900 | 520 | 13 | 585 | 0.448 | 0.092 | [+0.00, +0.18] | 0.025 | [-0.06, +0.11] |
| qwen2.5_32b-instruct-q8_0 | metatool | 1.000 | 165 | 28 | 912 | 0.280 | 0.068 | [-0.08, +0.21] | -0.042 | [-0.14, +0.11] |
| qwen2.5_32b-instruct-q8_0 | metatool | 0.900 | 165 | 28 | 912 | 0.294 | 0.102 | [-0.04, +0.25] | -0.047 | [-0.15, +0.10] |
| qwen2.5_32b-instruct-q8_0 | rotbench | 1.000 | 30 | 62 | 96 | 0.238 | 0.126 | [-0.29, +0.51] | 0.193 | [-0.12, +0.48] |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.900 | 30 | 62 | 96 | 0.238 | 0.126 | [-0.29, +0.51] | 0.193 | [-0.12, +0.48] |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 1.000 | 21 | 20 | 241 | 0.192 | 0.209 | [-0.33, +0.64] | -0.226 | [-0.52, +0.11] |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.900 | 21 | 20 | 241 | 0.192 | 0.209 | [-0.33, +0.64] | -0.226 | [-0.52, +0.11] |
| qwen2.5_7b-instruct-q8_0 | bfcl | 1.000 | 512 | 21 | 577 | 0.434 | 0.077 | [-0.01, +0.17] | 0.005 | [-0.08, +0.09] |
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.900 | 512 | 21 | 577 | 0.434 | 0.077 | [-0.01, +0.17] | 0.005 | [-0.08, +0.09] |
| qwen2.5_7b-instruct-q8_0 | metatool | 1.000 | 164 | 29 | 903 | 0.204 | 0.151 | [+0.01, +0.30] | 0.033 | [-0.09, +0.17] |
| qwen2.5_7b-instruct-q8_0 | metatool | 0.900 | 164 | 29 | 903 | 0.209 | 0.165 | [+0.02, +0.31] | 0.030 | [-0.09, +0.17] |
| qwen2.5_7b-instruct-q8_0 | rotbench | 1.000 | 28 | 64 | 109 | 0.206 | 0.016 | [-0.37, +0.42] | 0.263 | [-0.23, +0.61] |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.900 | 28 | 64 | 109 | 0.215 | 0.071 | [-0.32, +0.48] | 0.255 | [-0.24, +0.61] |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 1.000 | 223 | 952 | 447 | 0.189 | 0.110 | [-0.02, +0.23] | 0.131 | [+0.01, +0.26] |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.900 | 223 | 952 | 447 | 0.190 | 0.120 | [-0.01, +0.24] | 0.128 | [+0.00, +0.26] |

## RQ3 (secondary): name peakedness against grid compressibility

Peakedness (N=32, t=0.4, α=0.2): share of sampled names within normalized edit distance α of the greedy name. Name agreement: share within α of the actual name. Compressibility: mean share of the schema deleted over the τ grid. Spearman ρ per dataset. `all` pools the clean datasets only; rotbench_noisy, whose tool names are perturbed by design, is reported on its own row and never pooled.

| model | dataset | tools | mean_peakedness | mean_name_agreement | mean_exact_name | spearman_peakedness_vs_compressibility | spearman_peakedness_vs_mean_score | spearman_name_agreement_vs_compressibility | spearman_name_agreement_vs_mean_score |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | all | 1270 | 0.775 | 0.152 | 0.118 | 0.012 | 0.076 | -0.005 | 0.083 |
| llama3.1_8b-instruct-q8_0 | metatool | 199 | 0.695 | 0.068 | 0.051 | 0.154 | 0.169 | 0.081 | 0.089 |
| llama3.1_8b-instruct-q8_0 | bfcl | 753 | 0.784 | 0.166 | 0.126 | 0.023 | 0.021 | -0.015 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench | 318 | 0.801 | 0.172 | 0.142 | 0.026 | 0.082 | 0.095 | 0.183 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 6016 | 0.796 | 0.082 | 0.057 | -0.077 | 0.001 | 0.139 | 0.128 |
| llama3.3_70b-instruct-q4_K_M | all | 1270 | 0.919 | 0.185 | 0.144 | 0.058 | 0.131 | 0.004 | 0.117 |
| llama3.3_70b-instruct-q4_K_M | metatool | 199 | 0.874 | 0.011 | 0.006 | 0.042 | 0.005 | -0.036 | -0.044 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 753 | 0.933 | 0.221 | 0.171 | 0.095 | 0.121 | 0.042 | 0.069 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 318 | 0.913 | 0.207 | 0.166 | -0.026 | 0.026 | 0.138 | 0.171 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 298 | 0.913 | 0.214 | 0.174 | -0.047 | 0.010 | 0.141 | 0.193 |
| qwen2.5_14b-instruct-q8_0 | all | 1270 | 0.901 | 0.188 | 0.146 | 0.039 | 0.068 | 0.011 | 0.122 |
| qwen2.5_14b-instruct-q8_0 | metatool | 199 | 0.863 | 0.036 | 0.024 | -0.004 | -0.004 | 0.128 | 0.075 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 753 | 0.917 | 0.218 | 0.169 | 0.023 | 0.010 | 0.053 | 0.085 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 318 | 0.886 | 0.211 | 0.170 | 0.030 | 0.094 | -0.028 | 0.135 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 298 | 0.882 | 0.218 | 0.178 | 0.034 | 0.109 | -0.029 | 0.137 |
| qwen2.5_32b-instruct-q8_0 | all | 1270 | 0.905 | 0.161 | 0.120 | 0.084 | 0.155 | 0.042 | 0.153 |
| qwen2.5_32b-instruct-q8_0 | metatool | 199 | 0.865 | 0.008 | 0.002 | 0.032 | 0.053 | 0.010 | 0.005 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 753 | 0.920 | 0.208 | 0.155 | 0.101 | 0.097 | 0.061 | 0.108 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 318 | 0.894 | 0.146 | 0.112 | 0.062 | 0.179 | 0.134 | 0.174 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 298 | 0.891 | 0.153 | 0.116 | 0.049 | 0.177 | 0.142 | 0.177 |
| qwen2.5_7b-instruct-q8_0 | all | 1270 | 0.912 | 0.175 | 0.147 | 0.068 | 0.109 | 0.005 | 0.102 |
| qwen2.5_7b-instruct-q8_0 | metatool | 199 | 0.876 | 0.022 | 0.017 | -0.016 | -0.019 | 0.136 | 0.101 |
| qwen2.5_7b-instruct-q8_0 | bfcl | 753 | 0.924 | 0.210 | 0.176 | 0.097 | 0.072 | 0.041 | 0.080 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 318 | 0.905 | 0.188 | 0.159 | 0.093 | 0.155 | 0.038 | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 6016 | 0.887 | 0.082 | 0.061 | 0.015 | 0.054 | 0.084 | 0.050 |

### By peakedness tercile

Clean tools and rotbench_noisy tools (`tool_set`) are split separately.

| model | tool_set | tercile | tools | peakedness_range | mean_score | compressibility | saved@0.95 | saved@0.9 | saved@0.8 | saved@0.7 | saved@0.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | clean | low | 423 | 0.06–0.69 | 0.504 | 0.315 | 0.134 | 0.135 | 0.188 | 0.187 | 0.374 |
| llama3.1_8b-instruct-q8_0 | clean | middle | 423 | 0.69–0.94 | 0.519 | 0.319 | 0.146 | 0.146 | 0.198 | 0.198 | 0.390 |
| llama3.1_8b-instruct-q8_0 | clean | high | 424 | 0.94–1.00 | 0.546 | 0.313 | 0.162 | 0.162 | 0.219 | 0.219 | 0.374 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | low | 2005 | 0.06–0.72 | 0.364 | 0.192 | 0.052 | 0.052 | 0.075 | 0.075 | 0.257 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | middle | 2005 | 0.72–0.97 | 0.339 | 0.175 | 0.049 | 0.049 | 0.069 | 0.069 | 0.227 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | high | 2006 | 0.97–1.00 | 0.358 | 0.176 | 0.069 | 0.070 | 0.086 | 0.086 | 0.214 |
| llama3.3_70b-instruct-q4_K_M | clean | low | 423 | 0.28–0.97 | 0.541 | 0.340 | 0.137 | 0.138 | 0.207 | 0.208 | 0.412 |
| llama3.3_70b-instruct-q4_K_M | clean | middle | 423 | 0.97–1.00 | 0.607 | 0.378 | 0.192 | 0.194 | 0.265 | 0.265 | 0.444 |
| llama3.3_70b-instruct-q4_K_M | clean | high | 424 | 1.00–1.00 | 0.581 | 0.314 | 0.173 | 0.175 | 0.230 | 0.231 | 0.376 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | low | 99 | 0.41–0.97 | 0.461 | 0.233 | 0.089 | 0.089 | 0.129 | 0.128 | 0.289 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | middle | 99 | 0.97–1.00 | 0.462 | 0.229 | 0.082 | 0.083 | 0.126 | 0.126 | 0.282 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | high | 100 | 1.00–1.00 | 0.471 | 0.217 | 0.090 | 0.090 | 0.117 | 0.117 | 0.274 |
| qwen2.5_14b-instruct-q8_0 | clean | low | 423 | 0.19–0.94 | 0.567 | 0.349 | 0.144 | 0.147 | 0.237 | 0.237 | 0.421 |
| qwen2.5_14b-instruct-q8_0 | clean | middle | 423 | 0.94–1.00 | 0.597 | 0.379 | 0.181 | 0.183 | 0.276 | 0.277 | 0.451 |
| qwen2.5_14b-instruct-q8_0 | clean | high | 424 | 1.00–1.00 | 0.604 | 0.330 | 0.189 | 0.190 | 0.263 | 0.264 | 0.391 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | low | 99 | 0.19–0.88 | 0.448 | 0.222 | 0.066 | 0.067 | 0.102 | 0.102 | 0.287 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | middle | 99 | 0.91–1.00 | 0.490 | 0.230 | 0.080 | 0.080 | 0.124 | 0.124 | 0.299 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | high | 100 | 1.00–1.00 | 0.472 | 0.217 | 0.083 | 0.083 | 0.122 | 0.122 | 0.277 |
| qwen2.5_32b-instruct-q8_0 | clean | low | 423 | 0.19–0.97 | 0.547 | 0.351 | 0.133 | 0.135 | 0.232 | 0.232 | 0.430 |
| qwen2.5_32b-instruct-q8_0 | clean | middle | 423 | 0.97–1.00 | 0.594 | 0.379 | 0.184 | 0.187 | 0.287 | 0.287 | 0.445 |
| qwen2.5_32b-instruct-q8_0 | clean | high | 424 | 1.00–1.00 | 0.613 | 0.341 | 0.191 | 0.193 | 0.278 | 0.280 | 0.401 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | low | 99 | 0.22–0.97 | 0.429 | 0.218 | 0.043 | 0.043 | 0.102 | 0.103 | 0.292 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | middle | 99 | 0.97–1.00 | 0.469 | 0.225 | 0.077 | 0.077 | 0.123 | 0.123 | 0.279 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | high | 100 | 1.00–1.00 | 0.470 | 0.220 | 0.067 | 0.067 | 0.109 | 0.109 | 0.294 |
| qwen2.5_7b-instruct-q8_0 | clean | low | 423 | 0.28–0.97 | 0.506 | 0.330 | 0.119 | 0.120 | 0.190 | 0.191 | 0.403 |
| qwen2.5_7b-instruct-q8_0 | clean | middle | 423 | 0.97–1.00 | 0.587 | 0.371 | 0.179 | 0.180 | 0.265 | 0.266 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | clean | high | 424 | 1.00–1.00 | 0.534 | 0.307 | 0.144 | 0.147 | 0.224 | 0.224 | 0.380 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | low | 2005 | 0.12–0.91 | 0.375 | 0.199 | 0.045 | 0.045 | 0.067 | 0.068 | 0.275 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | middle | 2005 | 0.91–1.00 | 0.407 | 0.202 | 0.064 | 0.064 | 0.094 | 0.094 | 0.266 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | high | 2006 | 1.00–1.00 | 0.374 | 0.191 | 0.060 | 0.061 | 0.085 | 0.085 | 0.253 |
