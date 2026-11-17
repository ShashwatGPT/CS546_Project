# Exp 32 (RQ3): tool compressibility against pre-training familiarity

Familiarity: the target model writes a tool's description from its name alone; the Qwen3.5-4B judge scores it against the real description (0 to 1). `value` is Spearman's ρ in the first two tables, with a 95% bootstrap interval; intervals are per row, not corrected for the number of rows. Per-tool rows: exp32_familiarity_tools.csv.

## Familiarity against compressibility (68 of 75 intervals exclude 0)

| model | dataset | measure | n | familiarity_mean | value | ci_lo | ci_hi |
|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | metatool | compressibility | 199 | 0.426 | 0.460 | 0.332 | 0.576 |
| qwen2.5_7b-instruct-q8_0 | metatool | saved@0.95 | 199 | 0.426 | 0.213 | 0.087 | 0.324 |
| qwen2.5_7b-instruct-q8_0 | metatool | saved@0.8 | 199 | 0.426 | 0.355 | 0.229 | 0.464 |
| qwen2.5_7b-instruct-q8_0 | metatool | saved@0.5 | 199 | 0.426 | 0.263 | 0.132 | 0.389 |
| qwen2.5_7b-instruct-q8_0 | metatool | mean_score | 199 | 0.426 | 0.535 | 0.415 | 0.642 |
| qwen2.5_7b-instruct-q8_0 | bfcl | compressibility | 753 | 0.713 | 0.097 | 0.022 | 0.169 |
| qwen2.5_7b-instruct-q8_0 | bfcl | saved@0.95 | 753 | 0.713 | 0.214 | 0.147 | 0.286 |
| qwen2.5_7b-instruct-q8_0 | bfcl | saved@0.8 | 753 | 0.713 | 0.149 | 0.077 | 0.220 |
| qwen2.5_7b-instruct-q8_0 | bfcl | saved@0.5 | 753 | 0.713 | -0.045 | -0.121 | 0.025 |
| qwen2.5_7b-instruct-q8_0 | bfcl | mean_score | 753 | 0.713 | 0.212 | 0.139 | 0.283 |
| qwen2.5_7b-instruct-q8_0 | rotbench | compressibility | 304 | 0.571 | 0.178 | 0.067 | 0.290 |
| qwen2.5_7b-instruct-q8_0 | rotbench | saved@0.95 | 304 | 0.571 | 0.219 | 0.107 | 0.327 |
| qwen2.5_7b-instruct-q8_0 | rotbench | saved@0.8 | 304 | 0.571 | 0.262 | 0.158 | 0.366 |
| qwen2.5_7b-instruct-q8_0 | rotbench | saved@0.5 | 304 | 0.571 | 0.189 | 0.082 | 0.292 |
| qwen2.5_7b-instruct-q8_0 | rotbench | mean_score | 304 | 0.571 | 0.308 | 0.200 | 0.418 |
| qwen2.5_14b-instruct-q8_0 | metatool | compressibility | 199 | 0.450 | 0.477 | 0.356 | 0.585 |
| qwen2.5_14b-instruct-q8_0 | metatool | saved@0.95 | 199 | 0.450 | 0.269 | 0.154 | 0.365 |
| qwen2.5_14b-instruct-q8_0 | metatool | saved@0.8 | 199 | 0.450 | 0.384 | 0.258 | 0.505 |
| qwen2.5_14b-instruct-q8_0 | metatool | saved@0.5 | 199 | 0.450 | 0.287 | 0.147 | 0.418 |
| qwen2.5_14b-instruct-q8_0 | metatool | mean_score | 199 | 0.450 | 0.554 | 0.442 | 0.652 |
| qwen2.5_14b-instruct-q8_0 | bfcl | compressibility | 753 | 0.735 | 0.097 | 0.024 | 0.168 |
| qwen2.5_14b-instruct-q8_0 | bfcl | saved@0.95 | 753 | 0.735 | 0.186 | 0.114 | 0.255 |
| qwen2.5_14b-instruct-q8_0 | bfcl | saved@0.8 | 753 | 0.735 | 0.113 | 0.040 | 0.185 |
| qwen2.5_14b-instruct-q8_0 | bfcl | saved@0.5 | 753 | 0.735 | -0.018 | -0.090 | 0.058 |
| qwen2.5_14b-instruct-q8_0 | bfcl | mean_score | 753 | 0.735 | 0.168 | 0.097 | 0.235 |
| qwen2.5_14b-instruct-q8_0 | rotbench | compressibility | 305 | 0.605 | 0.088 | -0.024 | 0.204 |
| qwen2.5_14b-instruct-q8_0 | rotbench | saved@0.95 | 305 | 0.605 | 0.148 | 0.034 | 0.253 |
| qwen2.5_14b-instruct-q8_0 | rotbench | saved@0.8 | 305 | 0.605 | 0.234 | 0.128 | 0.334 |
| qwen2.5_14b-instruct-q8_0 | rotbench | saved@0.5 | 305 | 0.605 | 0.115 | 0.002 | 0.231 |
| qwen2.5_14b-instruct-q8_0 | rotbench | mean_score | 305 | 0.605 | 0.215 | 0.100 | 0.320 |
| qwen2.5_32b-instruct-q8_0 | metatool | compressibility | 199 | 0.472 | 0.530 | 0.419 | 0.631 |
| qwen2.5_32b-instruct-q8_0 | metatool | saved@0.95 | 199 | 0.472 | 0.220 | 0.074 | 0.337 |
| qwen2.5_32b-instruct-q8_0 | metatool | saved@0.8 | 199 | 0.472 | 0.368 | 0.238 | 0.491 |
| qwen2.5_32b-instruct-q8_0 | metatool | saved@0.5 | 199 | 0.472 | 0.316 | 0.183 | 0.447 |
| qwen2.5_32b-instruct-q8_0 | metatool | mean_score | 199 | 0.472 | 0.603 | 0.500 | 0.692 |
| qwen2.5_32b-instruct-q8_0 | bfcl | compressibility | 753 | 0.770 | -0.015 | -0.087 | 0.059 |
| qwen2.5_32b-instruct-q8_0 | bfcl | saved@0.95 | 753 | 0.770 | 0.088 | 0.017 | 0.162 |
| qwen2.5_32b-instruct-q8_0 | bfcl | saved@0.8 | 753 | 0.770 | 0.035 | -0.037 | 0.112 |
| qwen2.5_32b-instruct-q8_0 | bfcl | saved@0.5 | 753 | 0.770 | -0.083 | -0.158 | -0.008 |
| qwen2.5_32b-instruct-q8_0 | bfcl | mean_score | 753 | 0.770 | 0.098 | 0.023 | 0.171 |
| qwen2.5_32b-instruct-q8_0 | rotbench | compressibility | 305 | 0.617 | 0.165 | 0.046 | 0.281 |
| qwen2.5_32b-instruct-q8_0 | rotbench | saved@0.95 | 305 | 0.617 | 0.185 | 0.066 | 0.290 |
| qwen2.5_32b-instruct-q8_0 | rotbench | saved@0.8 | 305 | 0.617 | 0.242 | 0.127 | 0.342 |
| qwen2.5_32b-instruct-q8_0 | rotbench | saved@0.5 | 305 | 0.617 | 0.170 | 0.055 | 0.281 |
| qwen2.5_32b-instruct-q8_0 | rotbench | mean_score | 305 | 0.617 | 0.258 | 0.138 | 0.366 |
| llama3.1_8b-instruct-q8_0 | metatool | compressibility | 199 | 0.478 | 0.476 | 0.361 | 0.581 |
| llama3.1_8b-instruct-q8_0 | metatool | saved@0.95 | 199 | 0.478 | 0.254 | 0.122 | 0.364 |
| llama3.1_8b-instruct-q8_0 | metatool | saved@0.8 | 199 | 0.478 | 0.301 | 0.170 | 0.426 |
| llama3.1_8b-instruct-q8_0 | metatool | saved@0.5 | 199 | 0.478 | 0.336 | 0.220 | 0.449 |
| llama3.1_8b-instruct-q8_0 | metatool | mean_score | 199 | 0.478 | 0.524 | 0.410 | 0.625 |
| llama3.1_8b-instruct-q8_0 | bfcl | compressibility | 753 | 0.793 | 0.105 | 0.030 | 0.178 |
| llama3.1_8b-instruct-q8_0 | bfcl | saved@0.95 | 753 | 0.793 | 0.158 | 0.081 | 0.233 |
| llama3.1_8b-instruct-q8_0 | bfcl | saved@0.8 | 753 | 0.793 | 0.131 | 0.060 | 0.207 |
| llama3.1_8b-instruct-q8_0 | bfcl | saved@0.5 | 753 | 0.793 | 0.039 | -0.030 | 0.111 |
| llama3.1_8b-instruct-q8_0 | bfcl | mean_score | 753 | 0.793 | 0.215 | 0.144 | 0.285 |
| llama3.1_8b-instruct-q8_0 | rotbench | compressibility | 305 | 0.624 | 0.243 | 0.132 | 0.351 |
| llama3.1_8b-instruct-q8_0 | rotbench | saved@0.95 | 305 | 0.624 | 0.282 | 0.173 | 0.388 |
| llama3.1_8b-instruct-q8_0 | rotbench | saved@0.8 | 305 | 0.624 | 0.285 | 0.177 | 0.390 |
| llama3.1_8b-instruct-q8_0 | rotbench | saved@0.5 | 305 | 0.624 | 0.248 | 0.134 | 0.353 |
| llama3.1_8b-instruct-q8_0 | rotbench | mean_score | 305 | 0.624 | 0.316 | 0.205 | 0.417 |
| llama3.3_70b-instruct-q4_K_M | metatool | compressibility | 199 | 0.492 | 0.507 | 0.390 | 0.611 |
| llama3.3_70b-instruct-q4_K_M | metatool | saved@0.95 | 199 | 0.492 | 0.225 | 0.084 | 0.341 |
| llama3.3_70b-instruct-q4_K_M | metatool | saved@0.8 | 199 | 0.492 | 0.355 | 0.225 | 0.467 |
| llama3.3_70b-instruct-q4_K_M | metatool | saved@0.5 | 199 | 0.492 | 0.364 | 0.246 | 0.476 |
| llama3.3_70b-instruct-q4_K_M | metatool | mean_score | 199 | 0.492 | 0.525 | 0.413 | 0.626 |
| llama3.3_70b-instruct-q4_K_M | bfcl | compressibility | 753 | 0.821 | 0.158 | 0.089 | 0.228 |
| llama3.3_70b-instruct-q4_K_M | bfcl | saved@0.95 | 753 | 0.821 | 0.265 | 0.196 | 0.336 |
| llama3.3_70b-instruct-q4_K_M | bfcl | saved@0.8 | 753 | 0.821 | 0.179 | 0.109 | 0.251 |
| llama3.3_70b-instruct-q4_K_M | bfcl | saved@0.5 | 753 | 0.821 | 0.016 | -0.055 | 0.089 |
| llama3.3_70b-instruct-q4_K_M | bfcl | mean_score | 753 | 0.821 | 0.240 | 0.169 | 0.307 |
| llama3.3_70b-instruct-q4_K_M | rotbench | compressibility | 305 | 0.680 | 0.253 | 0.144 | 0.361 |
| llama3.3_70b-instruct-q4_K_M | rotbench | saved@0.95 | 305 | 0.680 | 0.349 | 0.245 | 0.445 |
| llama3.3_70b-instruct-q4_K_M | rotbench | saved@0.8 | 305 | 0.680 | 0.364 | 0.260 | 0.456 |
| llama3.3_70b-instruct-q4_K_M | rotbench | saved@0.5 | 305 | 0.680 | 0.225 | 0.111 | 0.336 |
| llama3.3_70b-instruct-q4_K_M | rotbench | mean_score | 305 | 0.680 | 0.369 | 0.263 | 0.459 |

## Familiarity against the per-tool accuracy drop under vgc@0.8 (5 of 15 intervals exclude 0)

`acc_named` is the accuracy without compression and `acc_other` with vgc@0.8, averaged over tools. A positive ρ means familiar tools lose more.

| model | dataset | measure | n | familiarity_mean | acc_named | acc_other | value | ci_lo | ci_hi |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | metatool | drop_vgc@0.8 | 193 | 0.423 | 0.644 | 0.619 | 0.160 | 0.009 | 0.312 |
| qwen2.5_7b-instruct-q8_0 | bfcl | drop_vgc@0.8 | 533 | 0.707 | 0.958 | 0.926 | -0.016 | -0.093 | 0.061 |
| qwen2.5_7b-instruct-q8_0 | rotbench | drop_vgc@0.8 | 74 | 0.553 | 0.246 | 0.222 | 0.013 | -0.214 | 0.241 |
| qwen2.5_14b-instruct-q8_0 | metatool | drop_vgc@0.8 | 193 | 0.450 | 0.704 | 0.678 | 0.144 | 0.007 | 0.276 |
| qwen2.5_14b-instruct-q8_0 | bfcl | drop_vgc@0.8 | 533 | 0.732 | 0.964 | 0.878 | -0.054 | -0.142 | 0.037 |
| qwen2.5_14b-instruct-q8_0 | rotbench | drop_vgc@0.8 | 75 | 0.608 | 0.334 | 0.283 | 0.133 | -0.086 | 0.325 |
| qwen2.5_32b-instruct-q8_0 | metatool | drop_vgc@0.8 | 193 | 0.476 | 0.704 | 0.687 | 0.049 | -0.088 | 0.186 |
| qwen2.5_32b-instruct-q8_0 | bfcl | drop_vgc@0.8 | 533 | 0.765 | 0.975 | 0.883 | -0.074 | -0.152 | 0.003 |
| qwen2.5_32b-instruct-q8_0 | rotbench | drop_vgc@0.8 | 75 | 0.615 | 0.289 | 0.290 | 0.228 | 0.020 | 0.394 |
| llama3.1_8b-instruct-q8_0 | metatool | drop_vgc@0.8 | 193 | 0.483 | 0.558 | 0.560 | 0.067 | -0.072 | 0.210 |
| llama3.1_8b-instruct-q8_0 | bfcl | drop_vgc@0.8 | 533 | 0.788 | 0.890 | 0.846 | -0.116 | -0.198 | -0.034 |
| llama3.1_8b-instruct-q8_0 | rotbench | drop_vgc@0.8 | 75 | 0.630 | 0.172 | 0.143 | -0.083 | -0.223 | 0.081 |
| llama3.3_70b-instruct-q4_K_M | metatool | drop_vgc@0.8 | 193 | 0.491 | 0.698 | 0.664 | 0.154 | 0.019 | 0.279 |
| llama3.3_70b-instruct-q4_K_M | bfcl | drop_vgc@0.8 | 533 | 0.816 | 0.955 | 0.896 | -0.076 | -0.161 | 0.012 |
| llama3.3_70b-instruct-q4_K_M | rotbench | drop_vgc@0.8 | 75 | 0.699 | 0.151 | 0.097 | -0.134 | -0.328 | 0.062 |

## E16's opaque-name contrasts by familiarity tercile of the gold tool

`names`: accuracy with opaque names (`acc_other`) minus with real names (`acc_named`). `drop@0.8`: VGC's accuracy change with opaque names minus its change with real names (`acc_named` is then the accuracy with real names and no compression, `acc_other` with opaque names under VGC).

| model | dataset | variant | measure | group | n | familiarity_mean | acc_named | acc_other | value | ci_lo | ci_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | names | low | 268 | 0.053 | 0.627 | 0.343 | -0.284 | -0.340 | -0.224 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | names | mid | 195 | 0.351 | 0.600 | 0.390 | -0.210 | -0.277 | -0.149 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | names | high | 537 | 0.703 | 0.562 | 0.369 | -0.194 | -0.233 | -0.153 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | names | high_minus_low | 805 |  |  |  | 0.090 | 0.023 | 0.161 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | drop@0.8 | low | 268 | 0.053 | 0.627 | 0.440 | 0.078 | 0.030 | 0.131 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | drop@0.8 | mid | 195 | 0.351 | 0.600 | 0.323 | -0.021 | -0.087 | 0.046 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | drop@0.8 | high | 537 | 0.703 | 0.562 | 0.291 | -0.024 | -0.067 | 0.017 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque | drop@0.8 | high_minus_low | 805 |  |  |  | -0.103 | -0.168 | -0.039 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | names | low | 268 | 0.053 | 0.627 | 0.310 | -0.317 | -0.381 | -0.254 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | names | mid | 195 | 0.351 | 0.600 | 0.277 | -0.323 | -0.395 | -0.251 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | names | high | 537 | 0.703 | 0.562 | 0.343 | -0.220 | -0.259 | -0.181 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | names | high_minus_low | 805 |  |  |  | 0.097 | 0.019 | 0.172 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | low | 268 | 0.053 | 0.627 | 0.381 | 0.052 | 0.000 | 0.104 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | mid | 195 | 0.351 | 0.600 | 0.267 | 0.036 | -0.026 | 0.092 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high | 537 | 0.703 | 0.562 | 0.251 | -0.037 | -0.078 | 0.002 |
| qwen2.5_7b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high_minus_low | 805 |  |  |  | -0.089 | -0.155 | -0.022 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | names | low | 175 | 0.420 | 0.971 | 0.977 | 0.006 | -0.011 | 0.029 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | names | mid | 202 | 0.720 | 0.955 | 0.936 | -0.020 | -0.045 | 0.005 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | names | high | 222 | 0.929 | 0.950 | 0.946 | -0.005 | -0.023 | 0.009 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | names | high_minus_low | 397 |  |  |  | -0.010 | -0.035 | 0.015 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | drop@0.8 | low | 175 | 0.420 | 0.971 | 0.937 | -0.011 | -0.040 | 0.017 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | drop@0.8 | mid | 202 | 0.720 | 0.955 | 0.847 | -0.040 | -0.079 | -0.005 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high | 222 | 0.929 | 0.950 | 0.883 | -0.045 | -0.081 | -0.014 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high_minus_low | 397 |  |  |  | -0.034 | -0.079 | 0.011 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | names | low | 175 | 0.420 | 0.971 | 0.977 | 0.006 | -0.011 | 0.029 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | names | mid | 202 | 0.720 | 0.955 | 0.936 | -0.020 | -0.045 | 0.005 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | names | high | 222 | 0.929 | 0.950 | 0.941 | -0.009 | -0.027 | 0.009 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | names | high_minus_low | 397 |  |  |  | -0.015 | -0.043 | 0.010 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | low | 175 | 0.420 | 0.971 | 0.937 | -0.011 | -0.040 | 0.017 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | mid | 202 | 0.720 | 0.955 | 0.851 | -0.035 | -0.069 | 0.000 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high | 222 | 0.929 | 0.950 | 0.887 | -0.036 | -0.068 | -0.005 |
| qwen2.5_7b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high_minus_low | 397 |  |  |  | -0.025 | -0.066 | 0.017 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | names | low | 213 | 0.000 | 0.695 | 0.531 | -0.164 | -0.230 | -0.099 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | names | mid | 392 | 0.406 | 0.709 | 0.485 | -0.224 | -0.270 | -0.176 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | names | high | 395 | 0.798 | 0.689 | 0.567 | -0.122 | -0.167 | -0.081 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | names | high_minus_low | 608 |  |  |  | 0.043 | -0.037 | 0.123 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | drop@0.8 | low | 213 | 0.000 | 0.695 | 0.577 | 0.033 | -0.033 | 0.099 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | drop@0.8 | mid | 392 | 0.406 | 0.709 | 0.495 | 0.033 | -0.010 | 0.077 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | drop@0.8 | high | 395 | 0.798 | 0.689 | 0.324 | -0.200 | -0.258 | -0.139 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque | drop@0.8 | high_minus_low | 608 |  |  |  | -0.233 | -0.319 | -0.145 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | names | low | 213 | 0.000 | 0.695 | 0.549 | -0.146 | -0.211 | -0.080 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | names | mid | 392 | 0.406 | 0.709 | 0.510 | -0.199 | -0.245 | -0.153 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | names | high | 395 | 0.798 | 0.689 | 0.565 | -0.124 | -0.170 | -0.078 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | names | high_minus_low | 608 |  |  |  | 0.021 | -0.059 | 0.102 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | low | 213 | 0.000 | 0.695 | 0.563 | 0.000 | -0.061 | 0.061 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | mid | 392 | 0.406 | 0.709 | 0.505 | 0.018 | -0.031 | 0.061 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high | 395 | 0.798 | 0.689 | 0.304 | -0.218 | -0.276 | -0.159 |
| qwen2.5_14b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high_minus_low | 608 |  |  |  | -0.218 | -0.300 | -0.131 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | names | low | 115 | 0.391 | 0.939 | 0.948 | 0.009 | 0.000 | 0.026 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | names | mid | 217 | 0.698 | 0.977 | 0.982 | 0.005 | -0.009 | 0.023 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | names | high | 267 | 0.911 | 0.966 | 0.966 | 0.000 | -0.011 | 0.011 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | names | high_minus_low | 382 |  |  |  | -0.009 | -0.031 | 0.007 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | drop@0.8 | low | 115 | 0.391 | 0.939 | 0.835 | -0.026 | -0.070 | 0.009 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | drop@0.8 | mid | 217 | 0.698 | 0.977 | 0.820 | -0.051 | -0.092 | -0.005 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high | 267 | 0.911 | 0.966 | 0.854 | -0.045 | -0.075 | -0.019 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high_minus_low | 382 |  |  |  | -0.019 | -0.065 | 0.028 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | names | low | 115 | 0.391 | 0.939 | 0.939 | 0.000 | -0.026 | 0.026 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | names | mid | 217 | 0.698 | 0.977 | 0.982 | 0.005 | -0.009 | 0.023 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | names | high | 267 | 0.911 | 0.966 | 0.966 | 0.000 | -0.011 | 0.011 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | names | high_minus_low | 382 |  |  |  | 0.000 | -0.026 | 0.026 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | low | 115 | 0.391 | 0.939 | 0.817 | -0.035 | -0.087 | 0.009 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | mid | 217 | 0.698 | 0.977 | 0.820 | -0.051 | -0.092 | -0.005 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high | 267 | 0.911 | 0.966 | 0.854 | -0.045 | -0.075 | -0.019 |
| qwen2.5_14b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high_minus_low | 382 |  |  |  | -0.010 | -0.064 | 0.045 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | names | low | 233 | 0.053 | 0.678 | 0.592 | -0.086 | -0.137 | -0.034 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | names | mid | 279 | 0.490 | 0.670 | 0.634 | -0.036 | -0.075 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | names | high | 488 | 0.757 | 0.684 | 0.473 | -0.211 | -0.256 | -0.168 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | names | high_minus_low | 721 |  |  |  | -0.125 | -0.196 | -0.058 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | drop@0.8 | low | 233 | 0.053 | 0.678 | 0.524 | -0.069 | -0.120 | -0.017 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | drop@0.8 | mid | 279 | 0.490 | 0.670 | 0.591 | -0.018 | -0.068 | 0.029 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | drop@0.8 | high | 488 | 0.757 | 0.684 | 0.287 | -0.166 | -0.217 | -0.115 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque | drop@0.8 | high_minus_low | 721 |  |  |  | -0.097 | -0.170 | -0.024 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | names | low | 233 | 0.053 | 0.678 | 0.592 | -0.086 | -0.142 | -0.030 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | names | mid | 279 | 0.490 | 0.670 | 0.599 | -0.072 | -0.118 | -0.025 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | names | high | 488 | 0.757 | 0.684 | 0.518 | -0.166 | -0.207 | -0.125 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | names | high_minus_low | 721 |  |  |  | -0.080 | -0.149 | -0.008 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | low | 233 | 0.053 | 0.678 | 0.511 | -0.082 | -0.137 | -0.026 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | mid | 279 | 0.490 | 0.670 | 0.573 | 0.000 | -0.050 | 0.050 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high | 488 | 0.757 | 0.684 | 0.299 | -0.199 | -0.250 | -0.148 |
| qwen2.5_32b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high_minus_low | 721 |  |  |  | -0.117 | -0.194 | -0.041 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | names | low | 190 | 0.514 | 0.979 | 0.979 | 0.000 | -0.016 | 0.016 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | names | mid | 78 | 0.800 | 0.974 | 0.987 | 0.013 | 0.000 | 0.038 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | names | high | 331 | 0.902 | 0.973 | 0.976 | 0.003 | -0.009 | 0.018 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | names | high_minus_low | 521 |  |  |  | 0.003 | -0.017 | 0.023 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | drop@0.8 | low | 190 | 0.514 | 0.979 | 0.821 | -0.047 | -0.084 | -0.016 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | drop@0.8 | mid | 78 | 0.800 | 0.974 | 0.821 | -0.077 | -0.154 | -0.013 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high | 331 | 0.902 | 0.973 | 0.858 | -0.048 | -0.079 | -0.021 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high_minus_low | 521 |  |  |  | -0.001 | -0.044 | 0.045 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | names | low | 190 | 0.514 | 0.979 | 0.979 | 0.000 | -0.016 | 0.016 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | names | mid | 78 | 0.800 | 0.974 | 0.974 | 0.000 | 0.000 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | names | high | 331 | 0.902 | 0.973 | 0.973 | 0.000 | -0.012 | 0.012 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | names | high_minus_low | 521 |  |  |  | 0.000 | -0.019 | 0.020 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | low | 190 | 0.514 | 0.979 | 0.821 | -0.047 | -0.084 | -0.016 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | mid | 78 | 0.800 | 0.974 | 0.821 | -0.064 | -0.141 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high | 331 | 0.902 | 0.973 | 0.861 | -0.042 | -0.073 | -0.015 |
| qwen2.5_32b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high_minus_low | 521 |  |  |  | 0.005 | -0.038 | 0.052 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | names | low | 208 | 0.000 | 0.534 | 0.519 | -0.014 | -0.067 | 0.038 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | names | mid | 277 | 0.371 | 0.534 | 0.448 | -0.087 | -0.130 | -0.043 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | names | high | 515 | 0.799 | 0.592 | 0.526 | -0.066 | -0.103 | -0.025 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | names | high_minus_low | 723 |  |  |  | -0.052 | -0.115 | 0.014 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | drop@0.8 | low | 208 | 0.000 | 0.534 | 0.514 | -0.010 | -0.058 | 0.034 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | drop@0.8 | mid | 277 | 0.371 | 0.534 | 0.473 | 0.011 | -0.032 | 0.054 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | drop@0.8 | high | 515 | 0.799 | 0.592 | 0.408 | -0.107 | -0.146 | -0.068 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque | drop@0.8 | high_minus_low | 723 |  |  |  | -0.097 | -0.157 | -0.038 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | names | low | 208 | 0.000 | 0.534 | 0.481 | -0.053 | -0.111 | 0.000 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | names | mid | 277 | 0.371 | 0.534 | 0.440 | -0.094 | -0.141 | -0.051 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | names | high | 515 | 0.799 | 0.592 | 0.491 | -0.101 | -0.140 | -0.060 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | names | high_minus_low | 723 |  |  |  | -0.048 | -0.118 | 0.023 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | low | 208 | 0.000 | 0.534 | 0.510 | 0.024 | -0.024 | 0.072 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | mid | 277 | 0.371 | 0.534 | 0.487 | 0.032 | -0.014 | 0.076 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high | 515 | 0.799 | 0.592 | 0.386 | -0.093 | -0.136 | -0.050 |
| llama3.1_8b-instruct-q8_0 | metatool | opaque_scrub | drop@0.8 | high_minus_low | 723 |  |  |  | -0.117 | -0.183 | -0.055 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | names | low | 194 | 0.538 | 0.907 | 0.881 | -0.026 | -0.046 | -0.005 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | names | high | 405 | 0.908 | 0.891 | 0.901 | 0.010 | -0.007 | 0.027 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | names | high_minus_low | 599 |  |  |  | 0.036 | 0.008 | 0.063 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | drop@0.8 | low | 194 | 0.538 | 0.907 | 0.768 | -0.010 | -0.057 | 0.036 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high | 405 | 0.908 | 0.891 | 0.844 | -0.042 | -0.072 | -0.010 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque | drop@0.8 | high_minus_low | 599 |  |  |  | -0.032 | -0.086 | 0.024 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | names | low | 194 | 0.538 | 0.907 | 0.881 | -0.026 | -0.046 | -0.005 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | names | high | 405 | 0.908 | 0.891 | 0.899 | 0.007 | -0.012 | 0.025 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | names | high_minus_low | 599 |  |  |  | 0.033 | 0.006 | 0.061 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | low | 194 | 0.538 | 0.907 | 0.773 | -0.005 | -0.052 | 0.036 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high | 405 | 0.908 | 0.891 | 0.840 | -0.044 | -0.074 | -0.015 |
| llama3.1_8b-instruct-q8_0 | bfcl | opaque_scrub | drop@0.8 | high_minus_low | 599 |  |  |  | -0.039 | -0.094 | 0.012 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | names | low | 290 | 0.058 | 0.700 | 0.676 | -0.024 | -0.062 | 0.014 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | names | mid | 378 | 0.521 | 0.667 | 0.553 | -0.114 | -0.159 | -0.071 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | names | high | 332 | 0.875 | 0.663 | 0.672 | 0.009 | -0.039 | 0.060 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | names | high_minus_low | 622 |  |  |  | 0.033 | -0.029 | 0.095 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | drop@0.8 | low | 290 | 0.058 | 0.700 | 0.693 | 0.028 | -0.007 | 0.062 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | drop@0.8 | mid | 378 | 0.521 | 0.667 | 0.563 | -0.019 | -0.058 | 0.019 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | drop@0.8 | high | 332 | 0.875 | 0.663 | 0.443 | -0.157 | -0.217 | -0.099 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque | drop@0.8 | high_minus_low | 622 |  |  |  | -0.184 | -0.253 | -0.119 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | names | low | 290 | 0.058 | 0.700 | 0.645 | -0.055 | -0.097 | -0.017 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | names | mid | 378 | 0.521 | 0.667 | 0.542 | -0.124 | -0.169 | -0.079 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | names | high | 332 | 0.875 | 0.663 | 0.651 | -0.012 | -0.063 | 0.039 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | names | high_minus_low | 622 |  |  |  | 0.043 | -0.023 | 0.109 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | drop@0.8 | low | 290 | 0.058 | 0.700 | 0.662 | 0.028 | -0.003 | 0.062 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | drop@0.8 | mid | 378 | 0.521 | 0.667 | 0.537 | -0.034 | -0.074 | 0.005 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | drop@0.8 | high | 332 | 0.875 | 0.663 | 0.398 | -0.181 | -0.238 | -0.123 |
| llama3.3_70b-instruct-q4_K_M | metatool | opaque_scrub | drop@0.8 | high_minus_low | 622 |  |  |  | -0.208 | -0.278 | -0.145 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | names | low | 140 | 0.541 | 0.943 | 0.914 | -0.029 | -0.057 | -0.007 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | names | high | 459 | 0.904 | 0.956 | 0.954 | -0.002 | -0.013 | 0.009 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | names | high_minus_low | 599 |  |  |  | 0.026 | 0.001 | 0.061 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | drop@0.8 | low | 140 | 0.541 | 0.943 | 0.821 | -0.007 | -0.050 | 0.036 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | drop@0.8 | high | 459 | 0.904 | 0.956 | 0.858 | -0.048 | -0.076 | -0.022 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque | drop@0.8 | high_minus_low | 599 |  |  |  | -0.041 | -0.091 | 0.009 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | names | low | 140 | 0.541 | 0.943 | 0.921 | -0.021 | -0.050 | 0.000 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | names | high | 459 | 0.904 | 0.956 | 0.946 | -0.011 | -0.026 | 0.002 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | names | high_minus_low | 599 |  |  |  | 0.011 | -0.015 | 0.041 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | drop@0.8 | low | 140 | 0.541 | 0.943 | 0.829 | -0.007 | -0.057 | 0.043 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | drop@0.8 | high | 459 | 0.904 | 0.956 | 0.847 | -0.050 | -0.078 | -0.024 |
| llama3.3_70b-instruct-q4_K_M | bfcl | opaque_scrub | drop@0.8 | high_minus_low | 599 |  |  |  | -0.043 | -0.101 | 0.011 |

## Missing

- qwen2.5_7b-instruct-q8_0 rotbench: 304 of 305 tools have a familiarity score and atom scores
