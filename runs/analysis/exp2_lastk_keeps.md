# Exp 2: what last-k keeps that first-k drops (test B)

Cue = a format/example cue in the span first@r dropped from the gold tool's descriptions. last_only = tasks last@r gets right and first@r wrong; first_only = the reverse. Fisher exact last_only vs first_only, Holm over per-model rows. Descriptions missing from the table: 0 (skipped).

| model | dataset | r | cue (all) | n last-only | cue (last-only) | n first-only | cue (first-only) | Holm p |
|---|---|---|---|---|---|---|---|---|
| llama3.1_8b | rotbench | 0.75 | 0.337 | 11 | 0.364 | 7 | 0.429 | 1.000 |
| llama3.3_70b | rotbench | 0.75 | 0.337 | 11 | 0.273 | 8 | 0.500 | 1.000 |
| qwen2.5_14b | rotbench | 0.75 | 0.337 | 17 | 0.529 | 8 | 0.375 | 1.000 |
| qwen2.5_32b | rotbench | 0.75 | 0.337 | 9 | 0.222 | 11 | 0.545 | 1.000 |
| qwen2.5_7b | rotbench | 0.75 | 0.337 | 5 | 0.600 | 13 | 0.615 | 1.000 |
| pooled | rotbench | 0.75 | 0.337 | 53 | 0.396 | 47 | 0.511 | — |
| llama3.1_8b | rotbench | 0.5 | 0.400 | 6 | 0.333 | 6 | 0.333 | 1.000 |
| llama3.3_70b | rotbench | 0.5 | 0.400 | 11 | 0.545 | 3 | 0.667 | 1.000 |
| qwen2.5_14b | rotbench | 0.5 | 0.400 | 14 | 0.643 | 13 | 0.538 | 1.000 |
| qwen2.5_32b | rotbench | 0.5 | 0.400 | 16 | 0.688 | 12 | 0.500 | 1.000 |
| qwen2.5_7b | rotbench | 0.5 | 0.400 | 12 | 0.667 | 11 | 0.455 | 1.000 |
| pooled | rotbench | 0.5 | 0.400 | 59 | 0.610 | 45 | 0.489 | — |
| llama3.1_8b | rotbench | 0.25 | 0.406 | 8 | 0.375 | 7 | 0.286 | 1.000 |
| llama3.3_70b | rotbench | 0.25 | 0.406 | 9 | 0.444 | 8 | 0.375 | 1.000 |
| qwen2.5_14b | rotbench | 0.25 | 0.406 | 13 | 0.462 | 16 | 0.562 | 1.000 |
| qwen2.5_32b | rotbench | 0.25 | 0.406 | 19 | 0.632 | 9 | 0.444 | 1.000 |
| qwen2.5_7b | rotbench | 0.25 | 0.406 | 6 | 0.667 | 13 | 0.308 | 1.000 |
| pooled | rotbench | 0.25 | 0.406 | 55 | 0.527 | 53 | 0.415 | — |
| llama3.1_8b | rotbench_noisy | 0.75 | 0.373 | 41 | 0.317 | 32 | 0.375 | 1.000 |
| llama3.3_70b | rotbench_noisy | 0.75 | 0.373 | 70 | 0.514 | 41 | 0.537 | 1.000 |
| qwen2.5_14b | rotbench_noisy | 0.75 | 0.373 | 89 | 0.674 | 64 | 0.484 | 0.777 |
| qwen2.5_32b | rotbench_noisy | 0.75 | 0.373 | 83 | 0.494 | 51 | 0.627 | 1.000 |
| qwen2.5_7b | rotbench_noisy | 0.75 | 0.373 | 70 | 0.700 | 56 | 0.500 | 1.000 |
| pooled | rotbench_noisy | 0.75 | 0.373 | 353 | 0.564 | 244 | 0.512 | — |
| llama3.1_8b | rotbench_noisy | 0.5 | 0.434 | 48 | 0.458 | 47 | 0.213 | 0.646 |
| llama3.3_70b | rotbench_noisy | 0.5 | 0.434 | 74 | 0.568 | 37 | 0.568 | 1.000 |
| qwen2.5_14b | rotbench_noisy | 0.5 | 0.434 | 92 | 0.728 | 68 | 0.382 | 0.001 |
| qwen2.5_32b | rotbench_noisy | 0.5 | 0.434 | 105 | 0.686 | 71 | 0.394 | 0.008 |
| qwen2.5_7b | rotbench_noisy | 0.5 | 0.434 | 81 | 0.728 | 58 | 0.431 | 0.031 |
| pooled | rotbench_noisy | 0.5 | 0.434 | 400 | 0.655 | 281 | 0.391 | — |
| llama3.1_8b | rotbench_noisy | 0.25 | 0.438 | 28 | 0.393 | 49 | 0.184 | 1.000 |
| llama3.3_70b | rotbench_noisy | 0.25 | 0.438 | 59 | 0.542 | 33 | 0.455 | 1.000 |
| qwen2.5_14b | rotbench_noisy | 0.25 | 0.438 | 94 | 0.702 | 72 | 0.444 | 0.054 |
| qwen2.5_32b | rotbench_noisy | 0.25 | 0.438 | 121 | 0.686 | 75 | 0.413 | 0.009 |
| qwen2.5_7b | rotbench_noisy | 0.25 | 0.438 | 66 | 0.667 | 60 | 0.350 | 0.027 |
| pooled | rotbench_noisy | 0.25 | 0.438 | 368 | 0.641 | 289 | 0.374 | — |
| llama3.1_8b | bfcl | 0.75 | 0.523 | 54 | 0.648 | 16 | 0.812 | 1.000 |
| llama3.3_70b | bfcl | 0.75 | 0.523 | 33 | 0.727 | 12 | 0.500 | 1.000 |
| qwen2.5_14b | bfcl | 0.75 | 0.523 | 36 | 0.694 | 9 | 0.778 | 1.000 |
| qwen2.5_32b | bfcl | 0.75 | 0.523 | 27 | 0.667 | 8 | 0.625 | 1.000 |
| qwen2.5_7b | bfcl | 0.75 | 0.523 | 42 | 0.643 | 11 | 0.545 | 1.000 |
| pooled | bfcl | 0.75 | 0.523 | 192 | 0.672 | 56 | 0.661 | — |
| llama3.1_8b | bfcl | 0.5 | 0.694 | 77 | 0.896 | 20 | 0.950 | 1.000 |
| llama3.3_70b | bfcl | 0.5 | 0.694 | 41 | 0.878 | 15 | 0.867 | 1.000 |
| qwen2.5_14b | bfcl | 0.5 | 0.694 | 57 | 0.807 | 11 | 0.727 | 1.000 |
| qwen2.5_32b | bfcl | 0.5 | 0.694 | 35 | 0.829 | 12 | 0.833 | 1.000 |
| qwen2.5_7b | bfcl | 0.5 | 0.694 | 62 | 0.806 | 20 | 0.800 | 1.000 |
| pooled | bfcl | 0.5 | 0.694 | 272 | 0.846 | 78 | 0.846 | — |
| llama3.1_8b | bfcl | 0.25 | 0.756 | 62 | 0.935 | 29 | 0.828 | 1.000 |
| llama3.3_70b | bfcl | 0.25 | 0.756 | 45 | 0.956 | 19 | 0.895 | 1.000 |
| qwen2.5_14b | bfcl | 0.25 | 0.756 | 44 | 0.955 | 21 | 0.905 | 1.000 |
| qwen2.5_32b | bfcl | 0.25 | 0.756 | 38 | 0.974 | 18 | 0.833 | 1.000 |
| qwen2.5_7b | bfcl | 0.25 | 0.756 | 56 | 0.929 | 27 | 0.926 | 1.000 |
| pooled | bfcl | 0.25 | 0.756 | 245 | 0.947 | 114 | 0.877 | — |
