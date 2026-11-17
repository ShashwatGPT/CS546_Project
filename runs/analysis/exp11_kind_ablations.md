# Exp 11: kind ablations on the large models (direct pairs with `none`, not interpolated)

Rows: 23; Holm over the 23 new condition-vs-none rows. Rows marked * are from an earlier experiment (curve only, no Holm).

Missing: none.

| model | dataset | condition | saving | acc | none | diff [95% CI] | p | Holm |
|---|---|---|---|---|---|---|---|---|
| qwen2.5_14b | rotbench | drop_description | 0.139 | 0.320 | 0.360 | -0.040 [-0.097, +0.017] | 0.248 | 1 |
| qwen2.5_14b | rotbench | drop_param_description | 0.436 | 0.343 | 0.360 | -0.017 [-0.080, +0.046] | 0.72 | 1 |
| qwen2.5_14b | rotbench | drop_optional_property | 0.283 | 0.354 | 0.360 | -0.006 [-0.057, +0.046] | 1 | 1 |
| qwen2.5_14b | rotbench_noisy | drop_description | 0.136 | 0.216 | 0.242 | -0.026 [-0.046, -0.007] | 0.0101 | 0.151 |
| qwen2.5_14b | rotbench_noisy | drop_param_description | 0.434 | 0.233 | 0.242 | -0.008 [-0.030, +0.014] | 0.507 | 1 |
| qwen2.5_14b | rotbench_noisy | drop_optional_property | 0.276 | 0.264 | 0.242 | +0.022 [+0.005, +0.039] | 0.0168 | 0.218 |
| qwen2.5_32b | rotbench | drop_description | 0.139 | 0.349 | 0.337 | +0.011 [-0.046, +0.069] | 0.845 | 1 |
| qwen2.5_32b | rotbench | drop_param_description | 0.436 | 0.417 | 0.337 | +0.080 [+0.023, +0.137] | 0.0125 | 0.176 |
| qwen2.5_32b | rotbench | drop_optional_property | 0.283 | 0.446 | 0.337 | +0.109 [+0.057, +0.166] | 0.000157 | 0.00282 |
| qwen2.5_32b | rotbench_noisy | drop_description | 0.136 | 0.248 | 0.258 | -0.010 [-0.029, +0.009] | 0.346 | 1 |
| qwen2.5_32b | rotbench_noisy | drop_param_description | 0.434 | 0.230 | 0.258 | -0.028 [-0.047, -0.008] | 0.00845 | 0.135 |
| qwen2.5_32b | rotbench_noisy | drop_optional_property | 0.276 | 0.305 | 0.258 | +0.047 [+0.027, +0.067] | 5.27e-06 | 0.000111 |
| llama3.3_70b | rotbench | drop_description | 0.139 | 0.211 | 0.269 | -0.057 [-0.109, -0.011] | 0.0414 | 0.497 |
| llama3.3_70b | rotbench | drop_param_description | 0.433 | 0.234 | 0.269 | -0.034 [-0.080, +0.011] | 0.238 | 1 |
| llama3.3_70b | rotbench | drop_optional_property | 0.281 | 0.263 | 0.269 | -0.006 [-0.051, +0.034] | 1 | 1 |
| llama3.3_70b | rotbench_noisy | drop_description | 0.136 | 0.136 | 0.162 | -0.025 [-0.042, -0.008] | 0.00493 | 0.0838 |
| llama3.3_70b | rotbench_noisy | drop_param_description | 0.430 | 0.130 | 0.162 | -0.032 [-0.047, -0.017] | 5.31e-05 | 0.00101 |
| llama3.3_70b | rotbench_noisy | drop_optional_property | 0.274 | 0.161 | 0.162 | -0.001 [-0.013, +0.011] | 1 | 1 |
| llama3.3_70b | bfcl | drop_description | 0.114 | 0.953 | 0.952 | +0.002 [-0.010, +0.013] | 1 | 1 |
| llama3.3_70b | bfcl | drop_param_description | 0.270 | 0.850 | 0.952 | -0.102 [-0.130, -0.073] | 1.8e-12 | 3.96e-11 |
| llama3.3_70b | bfcl | drop_optional_property | 0.117 | 0.873 | 0.952 | -0.078 [-0.102, -0.057] | 1.78e-13 | 4.09e-12 |
| llama3.3_70b | bfcl | drop_enum | 0.024 | 0.922 | 0.952 | -0.030 [-0.045, -0.017] | 4.01e-05 | 0.000801 |
| llama3.3_70b | bfcl | drop_default | 0.007 | 0.942 | 0.952 | -0.010 [-0.022, +0.000] | 0.146 | 1 |
