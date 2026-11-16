# Exp 4: verifier-score distribution (test D)

Shares of atoms by score band, from runs/vgc/<model>/scores.jsonl. τ = 0.8 deletes the ≥ .8 bands; τ = 0.5 also deletes [.5, .8).

| model | dataset | kind | n | mean | < .5 | [.5, .8) | [.8, .95) | ≥ .95 | most common score (share) |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b | metatool | all | 291 | 0.357 | 0.54 | 0.37 | 0.05 | 0.03 | 0 (0.26) |
| llama3.1_8b | metatool | description | 199 | 0.358 | 0.56 | 0.36 | 0.05 | 0.04 | 0 (0.24) |
| llama3.1_8b | metatool | description_sentence | 92 | 0.356 | 0.51 | 0.39 | 0.07 | 0.03 | 0 (0.30) |
| llama3.1_8b | bfcl | all | 5238 | 0.566 | 0.28 | 0.30 | 0.09 | 0.33 | 1 (0.32) |
| llama3.1_8b | rotbench | all | 3068 | 0.376 | 0.47 | 0.34 | 0.03 | 0.16 | 0 (0.40) |
| llama3.1_8b | rotbench_noisy | all | 49567 | 0.325 | 0.52 | 0.33 | 0.03 | 0.12 | 0 (0.47) |
| llama3.3_70b | metatool | all | 291 | 0.434 | 0.43 | 0.45 | 0.08 | 0.04 | 0.5 (0.24) |
| llama3.3_70b | metatool | description | 199 | 0.431 | 0.47 | 0.41 | 0.06 | 0.06 | 0.5 (0.20) |
| llama3.3_70b | metatool | description_sentence | 92 | 0.439 | 0.34 | 0.53 | 0.12 | 0.01 | 0.5 (0.34) |
| llama3.3_70b | bfcl | all | 5238 | 0.623 | 0.22 | 0.29 | 0.11 | 0.38 | 1 (0.36) |
| llama3.3_70b | rotbench | all | 3068 | 0.429 | 0.40 | 0.36 | 0.06 | 0.18 | 0 (0.35) |
| llama3.3_70b | rotbench_noisy | all | 49567 | 0.380 | 0.45 | 0.35 | 0.05 | 0.15 | 0 (0.41) |
| qwen2.5_14b | metatool | all | 291 | 0.451 | 0.37 | 0.48 | 0.11 | 0.03 | 0.5 (0.24) |
| qwen2.5_14b | metatool | description | 199 | 0.465 | 0.39 | 0.45 | 0.12 | 0.05 | 0.6 (0.20) |
| qwen2.5_14b | metatool | description_sentence | 92 | 0.421 | 0.33 | 0.57 | 0.10 | 0.01 | 0.5 (0.35) |
| qwen2.5_14b | bfcl | all | 5238 | 0.637 | 0.21 | 0.27 | 0.14 | 0.39 | 1 (0.37) |
| qwen2.5_14b | rotbench | all | 3068 | 0.436 | 0.39 | 0.35 | 0.08 | 0.17 | 0 (0.34) |
| qwen2.5_14b | rotbench_noisy | all | 49567 | 0.390 | 0.44 | 0.34 | 0.07 | 0.15 | 0 (0.40) |
| qwen2.5_32b | metatool | all | 291 | 0.431 | 0.43 | 0.39 | 0.14 | 0.03 | 0 (0.22) |
| qwen2.5_32b | metatool | description | 199 | 0.480 | 0.37 | 0.42 | 0.17 | 0.04 | 0.5 (0.20) |
| qwen2.5_32b | metatool | description_sentence | 92 | 0.326 | 0.57 | 0.33 | 0.09 | 0.02 | 0 (0.37) |
| qwen2.5_32b | bfcl | all | 5238 | 0.634 | 0.22 | 0.26 | 0.14 | 0.38 | 1 (0.36) |
| qwen2.5_32b | rotbench | all | 3068 | 0.425 | 0.40 | 0.36 | 0.08 | 0.16 | 0 (0.35) |
| qwen2.5_32b | rotbench_noisy | all | 49567 | 0.377 | 0.46 | 0.34 | 0.07 | 0.14 | 0 (0.42) |
| qwen2.5_7b | metatool | all | 291 | 0.426 | 0.41 | 0.47 | 0.10 | 0.02 | 0.5 (0.28) |
| qwen2.5_7b | metatool | description | 199 | 0.428 | 0.43 | 0.45 | 0.10 | 0.03 | 0.5 (0.23) |
| qwen2.5_7b | metatool | description_sentence | 92 | 0.420 | 0.37 | 0.52 | 0.10 | 0.01 | 0.5 (0.38) |
| qwen2.5_7b | bfcl | all | 5238 | 0.563 | 0.27 | 0.31 | 0.12 | 0.30 | 1 (0.28) |
| qwen2.5_7b | rotbench | all | 3068 | 0.406 | 0.42 | 0.37 | 0.06 | 0.15 | 0 (0.36) |
| qwen2.5_7b | rotbench_noisy | all | 49567 | 0.365 | 0.46 | 0.36 | 0.05 | 0.12 | 0 (0.42) |
