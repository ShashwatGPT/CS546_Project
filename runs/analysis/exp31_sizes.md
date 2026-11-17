# Exp 31 (RQ2): absolute schema size per condition

Per model (its tokenizer), dataset and condition: tokens per prompt, tokens per tool (unique tools, each rendered as its dataset's prompt renders it) and how many tools have a LARGER schema than vanilla. All rows: exp31_sizes.csv. No model calls.

## EASYTOOL and EASYTOOL + last-k, every model and dataset

| model | dataset | condition | saved | schema_tokens_per_prompt | tool_tokens_mean | none_tokens_mean | tool_tokens_median | none_tokens_median | tools | larger_n | larger_share | larger_mean_added | larger_max_added |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | metatool | easytool | 0.180 | 5037.000 | 25.312 | 30.869 | 24.000 | 30.000 | 199 | 4 | 0.020 | 1.000 | 1 |
| qwen2.5_7b-instruct-q8_0 | metatool | easytool_last@0.75 | 0.278 | 4435.000 | 22.286 | 30.869 | 22.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_7b-instruct-q8_0 | metatool | easytool_last@0.5 | 0.379 | 3817.000 | 19.181 | 30.869 | 19.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_7b-instruct-q8_0 | bfcl | easytool | 0.080 | 245.577 | 155.371 | 168.838 | 152.000 | 167.000 | 753 | 55 | 0.073 | 5.327 | 17 |
| qwen2.5_7b-instruct-q8_0 | bfcl | easytool_last@0.75 | 0.128 | 232.648 | 147.145 | 168.838 | 144.000 | 167.000 | 753 | 8 | 0.011 | 4.000 | 6 |
| qwen2.5_7b-instruct-q8_0 | bfcl | easytool_last@0.5 | 0.172 | 220.962 | 139.709 | 168.838 | 137.000 | 167.000 | 753 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_7b-instruct-q8_0 | rotbench | easytool | 0.178 | 918.543 | 134.513 | 168.016 | 108.000 | 122.000 | 318 | 17 | 0.053 | 7.588 | 25 |
| qwen2.5_7b-instruct-q8_0 | rotbench | easytool_last@0.75 | 0.250 | 837.777 | 122.252 | 168.016 | 99.500 | 122.000 | 318 | 4 | 0.013 | 4.750 | 11 |
| qwen2.5_7b-instruct-q8_0 | rotbench | easytool_last@0.5 | 0.314 | 766.526 | 111.126 | 168.016 | 92.000 | 122.000 | 318 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | easytool | 0.177 | 941.056 | 129.601 | 158.862 | 105.000 | 120.000 | 6016 | 234 | 0.039 | 8.034 | 45 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | easytool_last@0.75 | 0.248 | 859.655 | 118.276 | 158.862 | 97.000 | 120.000 | 6016 | 80 | 0.013 | 4.500 | 30 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | easytool_last@0.5 | 0.311 | 787.820 | 108.098 | 158.862 | 91.000 | 120.000 | 6016 | 3 | 0.000 | 8.000 | 16 |
| qwen2.5_14b-instruct-q8_0 | metatool | easytool | 0.182 | 5026.000 | 25.256 | 30.869 | 24.000 | 30.000 | 199 | 9 | 0.045 | 1.889 | 4 |
| qwen2.5_14b-instruct-q8_0 | metatool | easytool_last@0.75 | 0.277 | 4440.000 | 22.312 | 30.869 | 21.000 | 30.000 | 199 | 1 | 0.005 | 1.000 | 1 |
| qwen2.5_14b-instruct-q8_0 | metatool | easytool_last@0.5 | 0.379 | 3813.000 | 19.161 | 30.869 | 18.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_14b-instruct-q8_0 | bfcl | easytool | 0.083 | 244.655 | 154.854 | 168.838 | 152.000 | 167.000 | 753 | 18 | 0.024 | 5.333 | 21 |
| qwen2.5_14b-instruct-q8_0 | bfcl | easytool_last@0.75 | 0.129 | 232.305 | 146.985 | 168.838 | 144.000 | 167.000 | 753 | 4 | 0.005 | 4.000 | 6 |
| qwen2.5_14b-instruct-q8_0 | bfcl | easytool_last@0.5 | 0.174 | 220.495 | 139.473 | 168.838 | 136.000 | 167.000 | 753 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_14b-instruct-q8_0 | rotbench | easytool | 0.178 | 918.320 | 134.157 | 168.016 | 105.000 | 122.000 | 318 | 18 | 0.057 | 3.278 | 8 |
| qwen2.5_14b-instruct-q8_0 | rotbench | easytool_last@0.75 | 0.250 | 838.331 | 122.079 | 168.016 | 97.500 | 122.000 | 318 | 3 | 0.009 | 1.667 | 2 |
| qwen2.5_14b-instruct-q8_0 | rotbench | easytool_last@0.5 | 0.313 | 767.686 | 111.154 | 168.016 | 90.000 | 122.000 | 318 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | easytool | 0.171 | 947.602 | 130.364 | 158.862 | 105.000 | 120.000 | 6016 | 384 | 0.064 | 3.260 | 33 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | easytool_last@0.75 | 0.243 | 865.325 | 118.961 | 158.862 | 97.000 | 120.000 | 6016 | 69 | 0.011 | 1.884 | 8 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | easytool_last@0.5 | 0.307 | 792.227 | 108.627 | 158.862 | 91.000 | 120.000 | 6016 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_32b-instruct-q8_0 | metatool | easytool | 0.157 | 5177.000 | 26.015 | 30.869 | 25.000 | 30.000 | 199 | 16 | 0.080 | 1.438 | 3 |
| qwen2.5_32b-instruct-q8_0 | metatool | easytool_last@0.75 | 0.258 | 4557.000 | 22.899 | 30.869 | 22.000 | 30.000 | 199 | 1 | 0.005 | 1.000 | 1 |
| qwen2.5_32b-instruct-q8_0 | metatool | easytool_last@0.5 | 0.365 | 3899.000 | 19.593 | 30.869 | 19.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_32b-instruct-q8_0 | bfcl | easytool | 0.051 | 253.148 | 160.077 | 168.838 | 157.000 | 167.000 | 753 | 142 | 0.189 | 6.796 | 43 |
| qwen2.5_32b-instruct-q8_0 | bfcl | easytool_last@0.75 | 0.106 | 238.435 | 150.726 | 168.838 | 148.000 | 167.000 | 753 | 27 | 0.036 | 5.185 | 18 |
| qwen2.5_32b-instruct-q8_0 | bfcl | easytool_last@0.5 | 0.160 | 224.175 | 141.701 | 168.838 | 138.000 | 167.000 | 753 | 0 | 0.000 | 0.000 | 0 |
| qwen2.5_32b-instruct-q8_0 | rotbench | easytool | 0.130 | 971.891 | 142.170 | 168.016 | 113.000 | 122.000 | 318 | 87 | 0.274 | 6.138 | 54 |
| qwen2.5_32b-instruct-q8_0 | rotbench | easytool_last@0.75 | 0.213 | 879.731 | 128.072 | 168.016 | 103.000 | 122.000 | 318 | 18 | 0.057 | 5.611 | 28 |
| qwen2.5_32b-instruct-q8_0 | rotbench | easytool_last@0.5 | 0.290 | 793.589 | 115.104 | 168.016 | 94.000 | 122.000 | 318 | 3 | 0.009 | 6.000 | 10 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | easytool | 0.130 | 995.105 | 136.595 | 158.862 | 112.000 | 120.000 | 6016 | 1263 | 0.210 | 6.292 | 54 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | easytool_last@0.75 | 0.211 | 902.648 | 123.767 | 158.862 | 103.000 | 120.000 | 6016 | 334 | 0.056 | 6.063 | 30 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | easytool_last@0.5 | 0.287 | 815.100 | 111.728 | 158.862 | 94.000 | 120.000 | 6016 | 60 | 0.010 | 4.083 | 11 |
| llama3.1_8b-instruct-q8_0 | metatool | easytool | 0.122 | 5386.000 | 27.060 | 30.809 | 26.000 | 30.000 | 199 | 32 | 0.161 | 2.344 | 6 |
| llama3.1_8b-instruct-q8_0 | metatool | easytool_last@0.75 | 0.231 | 4713.000 | 23.678 | 30.809 | 23.000 | 30.000 | 199 | 8 | 0.040 | 1.125 | 2 |
| llama3.1_8b-instruct-q8_0 | metatool | easytool_last@0.5 | 0.347 | 4007.000 | 20.131 | 30.809 | 20.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| llama3.1_8b-instruct-q8_0 | bfcl | easytool | 0.015 | 262.497 | 165.843 | 168.572 | 163.000 | 166.000 | 753 | 265 | 0.352 | 9.306 | 42 |
| llama3.1_8b-instruct-q8_0 | bfcl | easytool_last@0.75 | 0.077 | 245.817 | 155.301 | 168.572 | 152.000 | 166.000 | 753 | 67 | 0.089 | 7.806 | 23 |
| llama3.1_8b-instruct-q8_0 | bfcl | easytool_last@0.5 | 0.141 | 228.848 | 144.582 | 168.572 | 141.000 | 166.000 | 753 | 7 | 0.009 | 3.571 | 8 |
| llama3.1_8b-instruct-q8_0 | rotbench | easytool | 0.117 | 979.354 | 144.009 | 166.390 | 112.500 | 122.000 | 318 | 86 | 0.270 | 6.500 | 51 |
| llama3.1_8b-instruct-q8_0 | rotbench | easytool_last@0.75 | 0.200 | 886.531 | 129.569 | 166.390 | 103.000 | 122.000 | 318 | 16 | 0.050 | 5.875 | 21 |
| llama3.1_8b-instruct-q8_0 | rotbench | easytool_last@0.5 | 0.281 | 797.040 | 115.733 | 166.390 | 95.000 | 122.000 | 318 | 2 | 0.006 | 1.000 | 1 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | easytool | 0.114 | 1005.135 | 138.698 | 157.555 | 113.000 | 120.000 | 6016 | 1422 | 0.236 | 5.757 | 53 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | easytool_last@0.75 | 0.198 | 910.310 | 125.285 | 157.555 | 104.000 | 120.000 | 6016 | 241 | 0.040 | 4.635 | 32 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | easytool_last@0.5 | 0.278 | 820.064 | 112.617 | 157.555 | 95.000 | 120.000 | 6016 | 34 | 0.006 | 2.324 | 18 |
| llama3.3_70b-instruct-q4_K_M | metatool | easytool | 0.212 | 4832.000 | 24.281 | 30.809 | 24.000 | 30.000 | 199 | 15 | 0.075 | 1.800 | 3 |
| llama3.3_70b-instruct-q4_K_M | metatool | easytool_last@0.75 | 0.299 | 4300.000 | 21.608 | 30.809 | 21.000 | 30.000 | 199 | 2 | 0.010 | 1.000 | 1 |
| llama3.3_70b-instruct-q4_K_M | metatool | easytool_last@0.5 | 0.390 | 3742.000 | 18.804 | 30.809 | 18.000 | 30.000 | 199 | 0 | 0.000 | 0.000 | 0 |
| llama3.3_70b-instruct-q4_K_M | bfcl | easytool | 0.065 | 249.150 | 157.159 | 168.572 | 154.000 | 166.000 | 753 | 97 | 0.129 | 6.608 | 30 |
| llama3.3_70b-instruct-q4_K_M | bfcl | easytool_last@0.75 | 0.116 | 235.425 | 148.534 | 168.572 | 145.000 | 166.000 | 753 | 15 | 0.020 | 4.867 | 13 |
| llama3.3_70b-instruct-q4_K_M | bfcl | easytool_last@0.5 | 0.165 | 222.372 | 140.381 | 168.572 | 137.000 | 166.000 | 753 | 0 | 0.000 | 0.000 | 0 |
| llama3.3_70b-instruct-q4_K_M | rotbench | easytool | 0.145 | 947.611 | 139.393 | 166.390 | 109.500 | 122.000 | 318 | 62 | 0.195 | 5.968 | 16 |
| llama3.3_70b-instruct-q4_K_M | rotbench | easytool_last@0.75 | 0.224 | 860.674 | 125.987 | 166.390 | 101.000 | 122.000 | 318 | 17 | 0.053 | 3.353 | 7 |
| llama3.3_70b-instruct-q4_K_M | rotbench | easytool_last@0.5 | 0.296 | 780.274 | 113.358 | 166.390 | 93.500 | 122.000 | 318 | 2 | 0.006 | 1.000 | 1 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | easytool | 0.147 | 967.931 | 133.300 | 157.555 | 108.000 | 120.000 | 6016 | 972 | 0.162 | 4.704 | 20 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | easytool_last@0.75 | 0.224 | 880.867 | 121.126 | 157.555 | 100.000 | 120.000 | 6016 | 201 | 0.033 | 3.025 | 10 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | easytool_last@0.5 | 0.295 | 799.936 | 109.696 | 157.555 | 92.000 | 120.000 | 6016 | 11 | 0.002 | 1.091 | 2 |

## Conditions under which some tool grows (summed over models and datasets; a cell is one model x dataset)

| condition | cells | cells_with_growth | tools_larger | tools | larger_share | max_cell_share | max_added_tokens | mean_saved |
|---|---|---|---|---|---|---|---|---|
| easytool | 20 | 20 | 5198 | 36430 | 0.143 | 0.352 | 54 | 0.132 |
| easytool_last@0.75 | 20 | 19 | 1116 | 36430 | 0.031 | 0.089 | 32 | 0.208 |
| easytool_last@0.5 | 20 | 8 | 122 | 36430 | 0.003 | 0.010 | 18 | 0.282 |

## Conditions under which no tool grows

drop_default, drop_description, drop_enum, drop_optional_property, drop_param_description, first@0.25, first@0.5, first@0.75, inverse@0.5, inverse@0.8, inverse@0.95, last@0.25, last@0.5, last@0.75, last@0.9, llmlingua2@0.25, llmlingua2@0.5, llmlingua2@0.75, llmlingua2@0.9, no_desc, none, random@0.5_s0, random@0.5_s1, random@0.5_s2, random@0.8_s0, random@0.8_s1, random@0.8_s2, random@0.95_s0, random@0.95_s1, random@0.95_s2, random_ns@0.5_s0, random_ns@0.5_s1, random_ns@0.5_s2, random_ns@0.8_s0, random_ns@0.8_s1, random_ns@0.8_s2, selective_context@0.25, selective_context@0.5, selective_context@0.75, selective_context@0.9, vgc@0.5, vgc@0.7, vgc@0.8, vgc@0.9, vgc@0.95, vgc_cn@0.5, vgc_cn@0.8, vgc_contrast@0.5, vgc_contrast@0.8, vgc_contrast@0.95, vgc_j70b@0.5, vgc_j70b@0.8, vgc_j70b@0.95, vgc_k3@0.5, vgc_k3@0.7, vgc_k3@0.8, vgc_k3@0.9, vgc_k3@0.95, vgc_keepstruct@0.5, vgc_keepstruct@0.8, vgc_kind_a, vgc_kind_b, vgc_kind_b_dropopt, vgc_kind_d03, vgc_kind_d06, vgc_kind_d07, vgc_text@0.5, vgc_text@0.7, vgc_text@0.8, vgc_text@0.9, vgc_text@0.95, vgc_text_j70b@0.5, vgc_text_j70b@0.8, vgc_text_j70b@0.95, vgcs_kind_b@0.07, vgcs_kind_b@0.11, vgcs_kind_b@0.13, vgcs_kind_b@0.14, vgcs_kind_b@0.22, vgcs_kind_b@0.29, vgcs_kind_b@0.33, vgcs_text@0.07, vgcs_text@0.11, vgcs_text@0.13, vgcs_text@0.14, vgcs_text@0.22, vgcs_text@0.29, vgcs_text@0.33, xfer_vgc@0.5, xfer_vgc@0.8, xfer_vgc@0.95, xfer_vgc_text@0.5, xfer_vgc_text@0.8, xfer_vgc_text@0.95
