# Exp 36: VGC-Adapt with a label-free probe; Pareto position

Probe: 50 unlabelled tasks, 500 random probes; remove optional properties when u > 0.5 (at least 5 optional fills). Accuracy is the change from vanilla on the tasks outside the probe.

## u (share of the model's optional fills that are not grounded), all tasks

| dataset | qwen2.5_7b | llama3.1_8b | qwen2.5_14b | qwen2.5_32b | llama3.3_70b |
|---|---|---|---|---|---|
| metatool | no optional fills | no optional fills | no optional fills | no optional fills | no optional fills |
| bfcl | 0.28 | 0.34 | 0.26 | 0.26 | 0.32 |
| rotbench | 0.73 | 0.73 | 0.60 | 0.62 | 0.75 |
| rotbench_noisy | 0.70 | 0.75 | 0.63 | 0.64 | 0.71 |

## Probe rule vs labelled rule vs tuned baselines (mean over the 5 models)

| dataset | remove chosen | probe (no labels): delta | saved | Exp 35 (50 labels): delta | saved | baselines tuned on 50 labels: delta | saved |
|---|---|---|---|---|---|---|---|
| metatool | 0% | -0.019 | 9.1% | -0.019 | 9.1% | -0.016 | 16.7% |
| bfcl | 2% | -0.005 | 16.2% | -0.001 | 15.8% | -0.016 | 10.1% |
| rotbench | 97% | +0.068 | 46.9% | +0.056 | 42.3% | -0.016 | 19.4% |
| rotbench_noisy | 95% | +0.066 | 44.5% | +0.058 | 39.6% | -0.014 | 18.1% |

## Mechanism: effect of removing optional properties, by whether the vanilla reply invented an optional value

| dataset | vanilla invented one | tasks (5 models) | gained | lost | net per task |
|---|---|---|---|---|---|
| bfcl | yes | 356 | 13 | 217 | -0.573 |
| bfcl | no | 2644 | 20 | 499 | -0.181 |
| rotbench | yes | 289 | 97 | 12 | +0.294 |
| rotbench | no | 586 | 39 | 53 | -0.024 |
| rotbench_noisy | yes | 1946 | 476 | 43 | +0.223 |
| rotbench_noisy | no | 4179 | 285 | 300 | -0.004 |

## Pareto frontier (mean over the 5 models, every non-retrieval condition run on all 5)

- **metatool**: VGC-Adapt -0.019 at 9.1% saved; on the mean frontier: NO; on the model's own frontier in 0 of 5 models. Frontier: none (+0.000, 0.0%), easytool (-0.001, 17.1%), llmlingua2@0.75 (-0.009, 18.0%), llmlingua2@0.5 (-0.029, 32.2%), llmlingua2@0.25 (-0.063, 45.0%), vgc_kind_d03 (-0.143, 55.1%), no_desc (-0.190, 73.6%).
- **bfcl**: VGC-Adapt -0.000 at 15.7% saved; on the mean frontier: yes; on the model's own frontier in 2 of 5 models. Frontier: llmlingua2@0.75 (+0.001, 7.3%), drop_description (+0.000, 11.4%), vgc_kind_b_fmt (-0.000, 15.7%), VGC-Adapt (-0.000, 15.7%), vgc_kind_b_short (-0.001, 16.0%), vgc_kind_a (-0.012, 21.7%), vgc_kind_d03 (-0.013, 22.2%), vgc_text@0.5 (-0.046, 30.6%), vgc_keepstruct@0.5 (-0.048, 30.9%), vgc@0.5 (-0.085, 31.7%), no_desc (-0.122, 38.4%).
- **rotbench**: VGC-Adapt +0.071 at 48.3% saved; on the mean frontier: yes; on the model's own frontier in 5 of 5 models. Frontier: vgc_kind_b_rmopt (+0.071, 48.3%), VGC-Adapt (+0.071, 48.3%), no_desc (-0.031, 57.6%).
- **rotbench_noisy**: VGC-Adapt +0.069 at 46.5% saved; on the mean frontier: yes; on the model's own frontier in 5 of 5 models. Frontier: vgc_kind_b_rmopt (+0.069, 46.5%), VGC-Adapt (+0.069, 46.5%), no_desc (-0.056, 57.0%).
