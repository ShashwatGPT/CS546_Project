# Exp 18-19: VGC-CEE (rule-only) against kind-aware VGC

Direct pairs at each arm's own saving (not matched, nothing interpolated). Holm over all pairs against vgc_kind_b, and separately over all pairs against none. All rows: exp18_19_rule_only.csv.

## vgc_kind_b_slimopt

vgc_kind_b_slimopt vs vgc_kind_b: 5 cells, 5 significantly worse, 0 significantly better; diff -0.113 to -0.042, mean -0.0680; saving 26.3% vs 19.0%.

### against vgc_kind_b

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.875 | 0.945 | -0.070 | -0.095 | -0.045 | 0.000 | 0.000 | 0.261 | 0.185 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.770 | 0.883 | -0.113 | -0.142 | -0.085 | 0.000 | 0.000 | 0.235 | 0.164 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.877 | 0.945 | -0.068 | -0.090 | -0.047 | 0.000 | 0.000 | 0.280 | 0.208 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.922 | 0.963 | -0.042 | -0.058 | -0.027 | 0.000 | 0.000 | 0.283 | 0.209 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.898 | 0.945 | -0.047 | -0.067 | -0.027 | 0.000 | 0.000 | 0.256 | 0.184 |

### against none

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.875 | 0.957 | -0.082 | -0.107 | -0.057 | 0.000 | 0.000 | 0.261 | 0.000 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.770 | 0.895 | -0.125 | -0.157 | -0.095 | 0.000 | 0.000 | 0.235 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.877 | 0.963 | -0.087 | -0.112 | -0.062 | 0.000 | 0.000 | 0.280 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.922 | 0.973 | -0.052 | -0.072 | -0.033 | 0.000 | 0.000 | 0.283 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.898 | 0.952 | -0.053 | -0.077 | -0.030 | 0.000 | 0.001 | 0.256 | 0.000 |

## vgc_kind_b_rmopt

vgc_kind_b_rmopt vs vgc_kind_b: 15 cells, 5 significantly worse, 5 significantly better; diff -0.240 to +0.126, mean -0.0194; saving 43.4% vs 10.8%.

### against vgc_kind_b

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.718 | 0.945 | -0.227 | -0.262 | -0.192 | 0.000 | 0.000 | 0.351 | 0.185 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.411 | 0.286 | 0.126 | 0.051 | 0.206 | 0.003 | 0.111 | 0.483 | 0.072 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.287 | 0.207 | 0.080 | 0.056 | 0.104 | 0.000 | 0.000 | 0.466 | 0.060 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.713 | 0.883 | -0.170 | -0.208 | -0.133 | 0.000 | 0.000 | 0.324 | 0.164 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.280 | 0.223 | 0.057 | -0.006 | 0.120 | 0.110 | 1.000 | 0.499 | 0.089 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.202 | 0.144 | 0.057 | 0.038 | 0.077 | 0.000 | 0.000 | 0.474 | 0.072 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.730 | 0.945 | -0.215 | -0.252 | -0.178 | 0.000 | 0.000 | 0.370 | 0.208 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.429 | 0.320 | 0.109 | 0.034 | 0.183 | 0.008 | 0.258 | 0.471 | 0.061 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.318 | 0.237 | 0.082 | 0.056 | 0.108 | 0.000 | 0.000 | 0.456 | 0.052 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.723 | 0.963 | -0.240 | -0.275 | -0.207 | 0.000 | 0.000 | 0.373 | 0.209 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.423 | 0.337 | 0.086 | 0.023 | 0.149 | 0.014 | 0.419 | 0.482 | 0.071 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.334 | 0.263 | 0.071 | 0.047 | 0.096 | 0.000 | 0.000 | 0.466 | 0.061 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.715 | 0.945 | -0.230 | -0.267 | -0.193 | 0.000 | 0.000 | 0.345 | 0.184 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.297 | 0.229 | 0.069 | 0.006 | 0.131 | 0.058 | 1.000 | 0.480 | 0.072 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.220 | 0.165 | 0.055 | 0.033 | 0.077 | 0.000 | 0.000 | 0.465 | 0.063 |

### against vgc_kind_b_dropopt

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.411 | 0.263 | 0.149 | 0.074 | 0.223 | 0.000 |  | 0.483 | 0.351 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.287 | 0.210 | 0.078 | 0.055 | 0.100 | 0.000 |  | 0.466 | 0.333 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.280 | 0.200 | 0.080 | 0.023 | 0.137 | 0.013 |  | 0.499 | 0.366 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.202 | 0.144 | 0.058 | 0.038 | 0.078 | 0.000 |  | 0.474 | 0.341 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.429 | 0.343 | 0.086 | 0.011 | 0.160 | 0.032 |  | 0.471 | 0.338 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.318 | 0.265 | 0.053 | 0.030 | 0.076 | 0.000 |  | 0.456 | 0.323 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.423 | 0.440 | -0.017 | -0.086 | 0.051 | 0.736 |  | 0.482 | 0.349 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.334 | 0.279 | 0.055 | 0.032 | 0.078 | 0.000 |  | 0.466 | 0.333 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.297 | 0.269 | 0.029 | -0.040 | 0.097 | 0.500 |  | 0.480 | 0.346 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.220 | 0.167 | 0.052 | 0.031 | 0.074 | 0.000 |  | 0.465 | 0.331 |

### against none

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.718 | 0.957 | -0.238 | -0.273 | -0.203 | 0.000 | 0.000 | 0.351 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.411 | 0.297 | 0.114 | 0.034 | 0.194 | 0.008 | 0.273 | 0.483 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.287 | 0.213 | 0.074 | 0.050 | 0.099 | 0.000 | 0.000 | 0.466 | 0.000 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.713 | 0.895 | -0.182 | -0.220 | -0.143 | 0.000 | 0.000 | 0.324 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.280 | 0.223 | 0.057 | -0.011 | 0.126 | 0.132 | 1.000 | 0.499 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.202 | 0.140 | 0.061 | 0.040 | 0.082 | 0.000 | 0.000 | 0.474 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.730 | 0.963 | -0.233 | -0.268 | -0.197 | 0.000 | 0.000 | 0.370 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.429 | 0.360 | 0.069 | -0.011 | 0.149 | 0.134 | 1.000 | 0.471 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.318 | 0.242 | 0.077 | 0.051 | 0.103 | 0.000 | 0.000 | 0.456 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.723 | 0.973 | -0.250 | -0.285 | -0.215 | 0.000 | 0.000 | 0.373 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.423 | 0.337 | 0.086 | 0.017 | 0.154 | 0.028 | 0.936 | 0.482 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.334 | 0.258 | 0.076 | 0.051 | 0.100 | 0.000 | 0.000 | 0.466 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.715 | 0.952 | -0.237 | -0.273 | -0.202 | 0.000 | 0.000 | 0.345 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.297 | 0.269 | 0.029 | -0.040 | 0.097 | 0.533 | 1.000 | 0.480 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.220 | 0.162 | 0.058 | 0.035 | 0.082 | 0.000 | 0.000 | 0.465 | 0.000 |

## vgc_kind_b_fmt

vgc_kind_b_fmt vs vgc_kind_b: 15 cells, 0 significantly worse, 0 significantly better; diff -0.023 to +0.034, mean +0.0067; saving 8.3% vs 10.8%.

### against vgc_kind_b

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.958 | 0.945 | 0.013 | 0.005 | 0.023 | 0.008 | 0.258 | 0.154 | 0.185 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.297 | 0.286 | 0.011 | -0.029 | 0.051 | 0.774 | 1.000 | 0.051 | 0.072 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.215 | 0.207 | 0.007 | -0.002 | 0.017 | 0.188 | 1.000 | 0.041 | 0.060 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.893 | 0.883 | 0.010 | -0.005 | 0.025 | 0.263 | 1.000 | 0.140 | 0.164 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.200 | 0.223 | -0.023 | -0.057 | 0.006 | 0.289 | 1.000 | 0.071 | 0.089 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.146 | 0.144 | 0.002 | -0.007 | 0.010 | 0.845 | 1.000 | 0.056 | 0.072 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.965 | 0.945 | 0.020 | 0.007 | 0.033 | 0.008 | 0.256 | 0.171 | 0.208 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.354 | 0.320 | 0.034 | -0.006 | 0.074 | 0.180 | 1.000 | 0.037 | 0.061 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.236 | 0.237 | -0.001 | -0.013 | 0.011 | 1.000 | 1.000 | 0.032 | 0.052 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.970 | 0.963 | 0.007 | 0.000 | 0.015 | 0.219 | 1.000 | 0.170 | 0.209 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.337 | 0.006 | -0.017 | 0.034 | 1.000 | 1.000 | 0.047 | 0.071 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.256 | 0.263 | -0.007 | -0.016 | 0.003 | 0.243 | 1.000 | 0.039 | 0.061 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.952 | 0.945 | 0.007 | -0.003 | 0.017 | 0.344 | 1.000 | 0.151 | 0.184 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.240 | 0.229 | 0.011 | -0.023 | 0.046 | 0.754 | 1.000 | 0.048 | 0.072 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.167 | 0.165 | 0.002 | -0.008 | 0.012 | 0.878 | 1.000 | 0.042 | 0.063 |

### against vgc_kind_b_dropopt

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.297 | 0.263 | 0.034 | -0.006 | 0.080 | 0.180 |  | 0.051 | 0.351 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.215 | 0.210 | 0.005 | -0.011 | 0.021 | 0.624 |  | 0.041 | 0.333 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.200 | 0.200 | 0.000 | -0.040 | 0.040 | 1.000 |  | 0.071 | 0.366 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.146 | 0.144 | 0.002 | -0.009 | 0.014 | 0.775 |  | 0.056 | 0.341 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.354 | 0.343 | 0.011 | -0.046 | 0.069 | 0.839 |  | 0.037 | 0.338 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.236 | 0.265 | -0.029 | -0.049 | -0.010 | 0.004 |  | 0.032 | 0.323 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.440 | -0.097 | -0.154 | -0.046 | 0.001 |  | 0.047 | 0.349 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.256 | 0.279 | -0.023 | -0.042 | -0.004 | 0.024 |  | 0.039 | 0.333 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.240 | 0.269 | -0.029 | -0.074 | 0.017 | 0.332 |  | 0.048 | 0.346 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.167 | 0.167 | -0.001 | -0.014 | 0.012 | 1.000 |  | 0.042 | 0.331 |

### against none

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.958 | 0.957 | 0.002 | -0.008 | 0.012 | 1.000 | 1.000 | 0.154 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.297 | 0.297 | 0.000 | -0.034 | 0.034 | 1.000 | 1.000 | 0.051 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.215 | 0.213 | 0.002 | -0.011 | 0.015 | 0.902 | 1.000 | 0.041 | 0.000 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.893 | 0.895 | -0.002 | -0.017 | 0.013 | 1.000 | 1.000 | 0.140 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.200 | 0.223 | -0.023 | -0.057 | 0.011 | 0.344 | 1.000 | 0.071 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.146 | 0.140 | 0.006 | -0.007 | 0.018 | 0.435 | 1.000 | 0.056 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.965 | 0.963 | 0.002 | -0.008 | 0.013 | 1.000 | 1.000 | 0.171 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.354 | 0.360 | -0.006 | -0.046 | 0.034 | 1.000 | 1.000 | 0.037 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.236 | 0.242 | -0.006 | -0.020 | 0.007 | 0.483 | 1.000 | 0.032 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.970 | 0.973 | -0.003 | -0.013 | 0.007 | 0.754 | 1.000 | 0.170 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.337 | 0.006 | -0.040 | 0.051 | 1.000 | 1.000 | 0.047 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.256 | 0.258 | -0.002 | -0.017 | 0.014 | 0.915 | 1.000 | 0.039 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.952 | 0.952 | 0.000 | -0.015 | 0.015 | 1.000 | 1.000 | 0.151 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.240 | 0.269 | -0.029 | -0.069 | 0.011 | 0.267 | 1.000 | 0.048 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.167 | 0.162 | 0.005 | -0.007 | 0.016 | 0.480 | 1.000 | 0.042 | 0.000 |

## vgc_kind_b_short

vgc_kind_b_short vs vgc_kind_b: 15 cells, 0 significantly worse, 0 significantly better; diff -0.017 to +0.040, mean +0.0045; saving 9.0% vs 10.8%.

### against vgc_kind_b

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.958 | 0.945 | 0.013 | 0.003 | 0.023 | 0.021 | 0.623 | 0.157 | 0.185 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.291 | 0.286 | 0.006 | -0.023 | 0.034 | 1.000 | 1.000 | 0.061 | 0.072 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.211 | 0.207 | 0.004 | -0.006 | 0.014 | 0.511 | 1.000 | 0.051 | 0.060 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.890 | 0.883 | 0.007 | -0.007 | 0.020 | 0.481 | 1.000 | 0.142 | 0.164 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.206 | 0.223 | -0.017 | -0.051 | 0.017 | 0.508 | 1.000 | 0.082 | 0.089 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.144 | 0.144 | -0.001 | -0.009 | 0.007 | 1.000 | 1.000 | 0.067 | 0.072 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.963 | 0.945 | 0.018 | 0.005 | 0.033 | 0.019 | 0.576 | 0.174 | 0.208 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.360 | 0.320 | 0.040 | 0.000 | 0.086 | 0.118 | 1.000 | 0.046 | 0.061 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.238 | 0.237 | 0.001 | -0.012 | 0.015 | 1.000 | 1.000 | 0.040 | 0.052 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.970 | 0.963 | 0.007 | 0.000 | 0.015 | 0.219 | 1.000 | 0.173 | 0.209 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.337 | 0.006 | -0.023 | 0.034 | 1.000 | 1.000 | 0.053 | 0.071 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.252 | 0.263 | -0.011 | -0.022 | 0.000 | 0.079 | 1.000 | 0.047 | 0.061 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.952 | 0.945 | 0.007 | -0.005 | 0.018 | 0.388 | 1.000 | 0.153 | 0.184 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.217 | 0.229 | -0.011 | -0.057 | 0.029 | 0.791 | 1.000 | 0.057 | 0.072 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.165 | 0.165 | 0.000 | -0.011 | 0.011 | 1.000 | 1.000 | 0.051 | 0.063 |

### against vgc_kind_b_dropopt

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.291 | 0.263 | 0.029 | -0.011 | 0.069 | 0.267 |  | 0.061 | 0.351 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.211 | 0.210 | 0.002 | -0.014 | 0.017 | 0.919 |  | 0.051 | 0.333 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.206 | 0.200 | 0.006 | -0.029 | 0.040 | 1.000 |  | 0.082 | 0.366 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.144 | 0.144 | 0.000 | -0.011 | 0.011 | 1.000 |  | 0.067 | 0.341 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.360 | 0.343 | 0.017 | -0.040 | 0.074 | 0.701 |  | 0.046 | 0.338 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.238 | 0.265 | -0.028 | -0.047 | -0.009 | 0.005 |  | 0.040 | 0.323 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.440 | -0.097 | -0.149 | -0.046 | 0.000 |  | 0.053 | 0.349 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.252 | 0.279 | -0.027 | -0.046 | -0.008 | 0.007 |  | 0.047 | 0.333 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.217 | 0.269 | -0.051 | -0.103 | -0.006 | 0.064 |  | 0.057 | 0.346 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.165 | 0.167 | -0.002 | -0.016 | 0.011 | 0.810 |  | 0.051 | 0.331 |

### against none

| model | dataset | acc | acc_ref | diff | ci_lo | ci_hi | p | p_holm | saving | saving_ref |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | bfcl | 0.958 | 0.957 | 0.002 | -0.008 | 0.012 | 1.000 | 1.000 | 0.157 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 0.291 | 0.297 | -0.006 | -0.034 | 0.023 | 1.000 | 1.000 | 0.061 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 0.211 | 0.213 | -0.002 | -0.014 | 0.011 | 0.897 | 1.000 | 0.051 | 0.000 |
| llama3.1_8b-instruct-q8_0 | bfcl | 0.890 | 0.895 | -0.005 | -0.022 | 0.010 | 0.678 | 1.000 | 0.142 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | 0.206 | 0.223 | -0.017 | -0.057 | 0.017 | 0.549 | 1.000 | 0.082 | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 0.144 | 0.140 | 0.003 | -0.009 | 0.016 | 0.699 | 1.000 | 0.067 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 0.963 | 0.963 | 0.000 | -0.010 | 0.010 | 1.000 | 1.000 | 0.174 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench | 0.360 | 0.360 | 0.000 | -0.046 | 0.046 | 1.000 | 1.000 | 0.046 | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | 0.238 | 0.242 | -0.004 | -0.019 | 0.011 | 0.653 | 1.000 | 0.040 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 0.970 | 0.973 | -0.003 | -0.013 | 0.007 | 0.754 | 1.000 | 0.173 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench | 0.343 | 0.337 | 0.006 | -0.034 | 0.051 | 1.000 | 1.000 | 0.053 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench_noisy | 0.252 | 0.258 | -0.006 | -0.021 | 0.010 | 0.530 | 1.000 | 0.047 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | bfcl | 0.952 | 0.952 | 0.000 | -0.015 | 0.015 | 1.000 | 1.000 | 0.153 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | 0.217 | 0.269 | -0.051 | -0.097 | -0.011 | 0.035 | 1.000 | 0.057 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench_noisy | 0.165 | 0.162 | 0.003 | -0.008 | 0.015 | 0.683 | 1.000 | 0.051 | 0.000 |

## Missing

- qwen2.5_7b-instruct-q8_0 bfcl vgc_kind_b_slimopt: no vgc_kind_b_dropopt rows
- qwen2.5_7b-instruct-q8_0 bfcl vgc_kind_b_rmopt: no vgc_kind_b_dropopt rows
- qwen2.5_7b-instruct-q8_0 bfcl vgc_kind_b_fmt: no vgc_kind_b_dropopt rows
- qwen2.5_7b-instruct-q8_0 bfcl vgc_kind_b_short: no vgc_kind_b_dropopt rows
- llama3.1_8b-instruct-q8_0 bfcl vgc_kind_b_slimopt: no vgc_kind_b_dropopt rows
- llama3.1_8b-instruct-q8_0 bfcl vgc_kind_b_rmopt: no vgc_kind_b_dropopt rows
- llama3.1_8b-instruct-q8_0 bfcl vgc_kind_b_fmt: no vgc_kind_b_dropopt rows
- llama3.1_8b-instruct-q8_0 bfcl vgc_kind_b_short: no vgc_kind_b_dropopt rows
- qwen2.5_14b-instruct-q8_0 bfcl vgc_kind_b_slimopt: no vgc_kind_b_dropopt rows
- qwen2.5_14b-instruct-q8_0 bfcl vgc_kind_b_rmopt: no vgc_kind_b_dropopt rows
- qwen2.5_14b-instruct-q8_0 bfcl vgc_kind_b_fmt: no vgc_kind_b_dropopt rows
- qwen2.5_14b-instruct-q8_0 bfcl vgc_kind_b_short: no vgc_kind_b_dropopt rows
- qwen2.5_32b-instruct-q8_0 bfcl vgc_kind_b_slimopt: no vgc_kind_b_dropopt rows
- qwen2.5_32b-instruct-q8_0 bfcl vgc_kind_b_rmopt: no vgc_kind_b_dropopt rows
- qwen2.5_32b-instruct-q8_0 bfcl vgc_kind_b_fmt: no vgc_kind_b_dropopt rows
- qwen2.5_32b-instruct-q8_0 bfcl vgc_kind_b_short: no vgc_kind_b_dropopt rows
- llama3.3_70b-instruct-q4_K_M bfcl vgc_kind_b_slimopt: no vgc_kind_b_dropopt rows
- llama3.3_70b-instruct-q4_K_M bfcl vgc_kind_b_rmopt: no vgc_kind_b_dropopt rows
- llama3.3_70b-instruct-q4_K_M bfcl vgc_kind_b_fmt: no vgc_kind_b_dropopt rows
- llama3.3_70b-instruct-q4_K_M bfcl vgc_kind_b_short: no vgc_kind_b_dropopt rows
