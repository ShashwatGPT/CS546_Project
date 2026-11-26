# Exp 35: VGC-Adapt (calibrated), replayed from stored rows

500 random splits; EPS 0.01; test_delta is accuracy minus vanilla on the test tasks.

## 50 calibration tasks, rule `acc` (mean over the 5 models)

| dataset | VGC-Adapt (1 knob): delta | saved | feature prior: delta | saved | all VGC variants: delta | saved | baselines: delta | saved | fixed vgc_kind_b: delta | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| metatool | -0.019 | 9.1% | -0.019 | 9.1% | -0.025 | 10.1% | -0.016 | 17.2% | -0.019 | 9.1% |
| bfcl | -0.001 | 15.8% | -0.000 | 15.7% | -0.013 | 16.8% | -0.016 | 10.1% | -0.012 | 19.0% |
| rotbench | +0.057 | 43.1% | +0.071 | 48.3% | +0.050 | 40.3% | -0.016 | 19.2% | -0.019 | 7.3% |
| rotbench_noisy | +0.057 | 39.5% | +0.069 | 46.5% | +0.050 | 39.1% | -0.014 | 17.7% | +0.000 | 6.2% |

## 50 calibration tasks, rule `save` (mean over the 5 models)

| dataset | VGC-Adapt (1 knob): delta | saved | feature prior: delta | saved | all VGC variants: delta | saved | baselines: delta | saved | fixed vgc_kind_b: delta | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| metatool | -0.019 | 9.1% | -0.019 | 9.1% | -0.038 | 14.7% | -0.038 | 27.8% | -0.019 | 9.1% |
| bfcl | -0.001 | 15.8% | -0.000 | 15.7% | -0.022 | 19.8% | -0.025 | 12.5% | -0.012 | 19.0% |
| rotbench | +0.057 | 43.1% | +0.071 | 48.3% | +0.062 | 45.1% | -0.020 | 31.6% | -0.019 | 7.3% |
| rotbench_noisy | +0.057 | 39.5% | +0.069 | 46.5% | +0.063 | 44.3% | -0.027 | 29.9% | +0.000 | 6.2% |

## 100 calibration tasks, rule `acc` (mean over the 5 models)

| dataset | VGC-Adapt (1 knob): delta | saved | feature prior: delta | saved | all VGC variants: delta | saved | baselines: delta | saved | fixed vgc_kind_b: delta | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| metatool | -0.019 | 9.1% | -0.019 | 9.1% | -0.015 | 6.4% | -0.009 | 14.0% | -0.019 | 9.1% |
| bfcl | -0.000 | 15.7% | -0.000 | 15.7% | -0.007 | 14.0% | -0.006 | 7.5% | -0.012 | 19.0% |
| rotbench | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| rotbench_noisy | +0.062 | 42.0% | +0.069 | 46.5% | +0.060 | 42.4% | -0.010 | 14.6% | +0.000 | 6.2% |

## 100 calibration tasks, rule `save` (mean over the 5 models)

| dataset | VGC-Adapt (1 knob): delta | saved | feature prior: delta | saved | all VGC variants: delta | saved | baselines: delta | saved | fixed vgc_kind_b: delta | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| metatool | -0.019 | 9.1% | -0.019 | 9.1% | -0.029 | 11.8% | -0.029 | 25.8% | -0.019 | 9.1% |
| bfcl | -0.000 | 15.7% | -0.000 | 15.7% | -0.018 | 20.7% | -0.019 | 12.2% | -0.012 | 19.0% |
| rotbench | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| rotbench_noisy | +0.062 | 42.0% | +0.069 | 46.5% | +0.068 | 46.0% | -0.026 | 29.0% | +0.000 | 6.2% |

