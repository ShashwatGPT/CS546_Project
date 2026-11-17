# Exp 13: vgc_kind_b + drop every optional property on RoTBench (direct pairs)

Rows: 40; Holm over the 20 combination-vs-part rows. In interaction rows `arm` and `base` are changes from `none` (the combination's, and the parts' summed).

Missing: none.

| model | dataset | comparison | baseline | save arm | save base | arm | base | diff [95% CI] | p | Holm |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b | rotbench | vs_none | none | 0.366 | 0.000 | 0.200 | 0.223 | -0.023 [-0.069, +0.023] | 0.454 | — |
| llama3.1_8b | rotbench | vs_part | vgc_kind_b | 0.366 | 0.089 | 0.200 | 0.223 | -0.023 [-0.057, +0.011] | 0.344 | 1 |
| llama3.1_8b | rotbench | vs_part | drop_optional_property | 0.366 | 0.281 | 0.200 | 0.206 | -0.006 [-0.034, +0.023] | 1 | 1 |
| llama3.1_8b | rotbench | interaction | sum of the parts' changes | 0.366 | — | -0.023 | -0.017 | -0.006 [-0.051, +0.040] | 1 | — |
| llama3.1_8b | rotbench_noisy | vs_none | none | 0.341 | 0.000 | 0.144 | 0.140 | +0.003 [-0.011, +0.018] | 0.741 | — |
| llama3.1_8b | rotbench_noisy | vs_part | vgc_kind_b | 0.341 | 0.072 | 0.144 | 0.144 | -0.001 [-0.011, +0.010] | 1 | 1 |
| llama3.1_8b | rotbench_noisy | vs_part | drop_optional_property | 0.341 | 0.274 | 0.144 | 0.135 | +0.009 [-0.004, +0.022] | 0.215 | 1 |
| llama3.1_8b | rotbench_noisy | interaction | sum of the parts' changes | 0.341 | — | +0.003 | -0.002 | +0.005 [-0.007, +0.017] | 0.524 | — |
| llama3.3_70b | rotbench | vs_none | none | 0.346 | 0.000 | 0.269 | 0.269 | +0.000 [-0.051, +0.051] | 1 | — |
| llama3.3_70b | rotbench | vs_part | vgc_kind_b | 0.346 | 0.072 | 0.269 | 0.229 | +0.040 [+0.006, +0.080] | 0.0654 | 1 |
| llama3.3_70b | rotbench | vs_part | drop_optional_property | 0.346 | 0.281 | 0.269 | 0.263 | +0.006 [-0.029, +0.040] | 1 | 1 |
| llama3.3_70b | rotbench | interaction | sum of the parts' changes | 0.346 | — | +0.000 | -0.046 | +0.046 [+0.000, +0.097] | 0.0973 | — |
| llama3.3_70b | rotbench_noisy | vs_none | none | 0.331 | 0.000 | 0.167 | 0.162 | +0.006 [-0.008, +0.020] | 0.505 | — |
| llama3.3_70b | rotbench_noisy | vs_part | vgc_kind_b | 0.331 | 0.063 | 0.167 | 0.165 | +0.002 [-0.010, +0.015] | 0.791 | 1 |
| llama3.3_70b | rotbench_noisy | vs_part | drop_optional_property | 0.331 | 0.274 | 0.167 | 0.161 | +0.007 [-0.005, +0.018] | 0.332 | 1 |
| llama3.3_70b | rotbench_noisy | interaction | sum of the parts' changes | 0.331 | — | +0.006 | +0.002 | +0.003 [-0.011, +0.017] | 0.719 | — |
| qwen2.5_14b | rotbench | vs_none | none | 0.338 | 0.000 | 0.343 | 0.360 | -0.017 [-0.080, +0.046] | 0.72 | — |
| qwen2.5_14b | rotbench | vs_part | vgc_kind_b | 0.338 | 0.061 | 0.343 | 0.320 | +0.023 [-0.023, +0.074] | 0.503 | 1 |
| qwen2.5_14b | rotbench | vs_part | drop_optional_property | 0.338 | 0.283 | 0.343 | 0.354 | -0.011 [-0.063, +0.040] | 0.824 | 1 |
| qwen2.5_14b | rotbench | interaction | sum of the parts' changes | 0.338 | — | -0.017 | -0.046 | +0.029 [-0.040, +0.091] | 0.491 | — |
| qwen2.5_14b | rotbench_noisy | vs_none | none | 0.323 | 0.000 | 0.265 | 0.242 | +0.024 [+0.004, +0.043] | 0.0233 | — |
| qwen2.5_14b | rotbench_noisy | vs_part | vgc_kind_b | 0.323 | 0.052 | 0.265 | 0.237 | +0.029 [+0.011, +0.047] | 0.00223 | 0.042 |
| qwen2.5_14b | rotbench_noisy | vs_part | drop_optional_property | 0.323 | 0.276 | 0.265 | 0.264 | +0.002 [-0.013, +0.017] | 0.916 | 1 |
| qwen2.5_14b | rotbench_noisy | interaction | sum of the parts' changes | 0.323 | — | +0.024 | +0.017 | +0.007 [-0.011, +0.024] | 0.526 | — |
| qwen2.5_32b | rotbench | vs_none | none | 0.349 | 0.000 | 0.440 | 0.337 | +0.103 [+0.046, +0.166] | 0.00143 | — |
| qwen2.5_32b | rotbench | vs_part | vgc_kind_b | 0.349 | 0.071 | 0.440 | 0.337 | +0.103 [+0.046, +0.160] | 0.000912 | 0.0182 |
| qwen2.5_32b | rotbench | vs_part | drop_optional_property | 0.349 | 0.283 | 0.440 | 0.446 | -0.006 [-0.051, +0.040] | 1 | 1 |
| qwen2.5_32b | rotbench | interaction | sum of the parts' changes | 0.349 | — | +0.103 | +0.109 | -0.006 [-0.063, +0.051] | 1 | — |
| qwen2.5_32b | rotbench_noisy | vs_none | none | 0.333 | 0.000 | 0.279 | 0.258 | +0.021 [+0.000, +0.042] | 0.0563 | — |
| qwen2.5_32b | rotbench_noisy | vs_part | vgc_kind_b | 0.333 | 0.061 | 0.279 | 0.263 | +0.016 [-0.001, +0.034] | 0.0824 | 1 |
| qwen2.5_32b | rotbench_noisy | vs_part | drop_optional_property | 0.333 | 0.276 | 0.279 | 0.305 | -0.026 [-0.042, -0.010] | 0.00221 | 0.042 |
| qwen2.5_32b | rotbench_noisy | interaction | sum of the parts' changes | 0.333 | — | +0.021 | +0.052 | -0.031 [-0.051, -0.012] | 0.0016 | — |
| qwen2.5_7b | rotbench | vs_none | none | 0.351 | 0.000 | 0.263 | 0.297 | -0.034 [-0.080, +0.011] | 0.21 | — |
| qwen2.5_7b | rotbench | vs_part | vgc_kind_b | 0.351 | 0.072 | 0.263 | 0.286 | -0.023 [-0.057, +0.011] | 0.344 | 1 |
| qwen2.5_7b | rotbench | vs_part | drop_optional_property | 0.351 | 0.283 | 0.263 | 0.269 | -0.006 [-0.034, +0.023] | 1 | 1 |
| qwen2.5_7b | rotbench | interaction | sum of the parts' changes | 0.351 | — | -0.034 | -0.040 | +0.006 [-0.029, +0.046] | 1 | — |
| qwen2.5_7b | rotbench_noisy | vs_none | none | 0.333 | 0.000 | 0.210 | 0.213 | -0.003 [-0.020, +0.013] | 0.769 | — |
| qwen2.5_7b | rotbench_noisy | vs_part | vgc_kind_b | 0.333 | 0.060 | 0.210 | 0.207 | +0.002 [-0.013, +0.017] | 0.834 | 1 |
| qwen2.5_7b | rotbench_noisy | vs_part | drop_optional_property | 0.333 | 0.276 | 0.210 | 0.220 | -0.011 [-0.024, +0.002] | 0.148 | 1 |
| qwen2.5_7b | rotbench_noisy | interaction | sum of the parts' changes | 0.333 | — | -0.003 | +0.002 | -0.005 [-0.021, +0.011] | 0.624 | — |
