# Exp 1: over-filling on RoTBench (test A)

Over-fill = a call to a gold tool with parameters the gold call lacks. Rate over all tasks; diff vs none on the same tasks (McNemar, Holm over all rows below).

| model | dataset | condition | over-fill | over-fill given ts | PI | CF | diff vs none | 95% CI | Holm p |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b | rotbench | none | 0.297 | 0.525 | 0.269 | 0.223 | — | — | — |
| llama3.1_8b | rotbench | drop_optional_property | 0.286 | 0.538 | 0.246 | 0.206 | -0.011 | [-0.057, +0.034] | 1 |
| llama3.1_8b | rotbench | last@0.25 | 0.286 | 0.588 | 0.200 | 0.160 | -0.011 | [-0.063, +0.040] | 1 |
| llama3.1_8b | rotbench | no_desc | 0.291 | 0.614 | 0.183 | 0.149 | -0.006 | [-0.063, +0.051] | 1 |
| llama3.3_70b | rotbench | none | 0.229 | 0.435 | 0.297 | 0.269 | — | — | — |
| llama3.3_70b | rotbench | last@0.25 | 0.166 | 0.408 | 0.240 | 0.206 | -0.063 | [-0.120, -0.006] | 0.553 |
| llama3.3_70b | rotbench | no_desc | 0.149 | 0.377 | 0.240 | 0.194 | -0.080 | [-0.137, -0.023] | 0.122 |
| qwen2.5_14b | rotbench | none | 0.234 | 0.345 | 0.440 | 0.360 | — | — | — |
| qwen2.5_14b | rotbench | last@0.25 | 0.229 | 0.357 | 0.406 | 0.314 | -0.006 | [-0.057, +0.046] | 1 |
| qwen2.5_14b | rotbench | no_desc | 0.166 | 0.266 | 0.451 | 0.354 | -0.069 | [-0.131, -0.006] | 0.551 |
| qwen2.5_32b | rotbench | none | 0.297 | 0.416 | 0.411 | 0.337 | — | — | — |
| qwen2.5_32b | rotbench | last@0.25 | 0.229 | 0.308 | 0.514 | 0.423 | -0.069 | [-0.131, -0.006] | 0.551 |
| qwen2.5_32b | rotbench | no_desc | 0.160 | 0.239 | 0.509 | 0.394 | -0.137 | [-0.200, -0.080] | 0.000347 |
| qwen2.5_7b | rotbench | none | 0.337 | 0.484 | 0.349 | 0.297 | — | — | — |
| qwen2.5_7b | rotbench | drop_optional_property | 0.331 | 0.487 | 0.349 | 0.269 | -0.006 | [-0.051, +0.034] | 1 |
| qwen2.5_7b | rotbench | last@0.25 | 0.326 | 0.533 | 0.280 | 0.217 | -0.011 | [-0.051, +0.029] | 1 |
| qwen2.5_7b | rotbench | no_desc | 0.337 | 0.532 | 0.297 | 0.240 | +0.000 | [-0.046, +0.046] | 1 |
| llama3.1_8b | rotbench_noisy | none | 0.268 | 0.561 | 0.208 | 0.140 | — | — | — |
| llama3.1_8b | rotbench_noisy | drop_optional_property | 0.275 | 0.574 | 0.202 | 0.135 | +0.007 | [-0.011, +0.024] | 1 |
| llama3.1_8b | rotbench_noisy | last@0.25 | 0.239 | 0.593 | 0.162 | 0.104 | -0.029 | [-0.049, -0.008] | 0.0955 |
| llama3.1_8b | rotbench_noisy | no_desc | 0.220 | 0.603 | 0.144 | 0.087 | -0.048 | [-0.069, -0.026] | 0.000361 |
| llama3.3_70b | rotbench_noisy | none | 0.171 | 0.416 | 0.237 | 0.162 | — | — | — |
| llama3.3_70b | rotbench_noisy | last@0.25 | 0.127 | 0.382 | 0.206 | 0.140 | -0.043 | [-0.065, -0.021] | 0.00227 |
| llama3.3_70b | rotbench_noisy | no_desc | 0.097 | 0.364 | 0.170 | 0.112 | -0.073 | [-0.096, -0.052] | 8.25e-10 |
| qwen2.5_14b | rotbench_noisy | none | 0.237 | 0.396 | 0.361 | 0.242 | — | — | — |
| qwen2.5_14b | rotbench_noisy | last@0.25 | 0.209 | 0.390 | 0.324 | 0.224 | -0.028 | [-0.048, -0.007] | 0.128 |
| qwen2.5_14b | rotbench_noisy | no_desc | 0.162 | 0.347 | 0.301 | 0.187 | -0.074 | [-0.096, -0.052] | 1.13e-09 |
| qwen2.5_32b | rotbench_noisy | none | 0.287 | 0.427 | 0.384 | 0.258 | — | — | — |
| qwen2.5_32b | rotbench_noisy | last@0.25 | 0.225 | 0.368 | 0.385 | 0.254 | -0.061 | [-0.082, -0.039] | 1.38e-06 |
| qwen2.5_32b | rotbench_noisy | no_desc | 0.180 | 0.338 | 0.347 | 0.201 | -0.107 | [-0.131, -0.084] | 3.1e-17 |
| qwen2.5_7b | rotbench_noisy | none | 0.292 | 0.499 | 0.288 | 0.213 | — | — | — |
| qwen2.5_7b | rotbench_noisy | drop_optional_property | 0.264 | 0.463 | 0.301 | 0.220 | -0.028 | [-0.047, -0.009] | 0.0718 |
| qwen2.5_7b | rotbench_noisy | last@0.25 | 0.242 | 0.490 | 0.251 | 0.167 | -0.051 | [-0.071, -0.030] | 3.2e-05 |
| qwen2.5_7b | rotbench_noisy | no_desc | 0.224 | 0.489 | 0.229 | 0.146 | -0.069 | [-0.091, -0.046] | 1.36e-07 |
