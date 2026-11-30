# Exp 39: is "structure" discoverable? Per-atom harm against what the atom constrains

harm = Exp 5's per-atom estimate (flip rate when E18's random seeds delete the atom minus when they keep it; > 0 hurts). constrains = the atom pins down a value the gold call uses. CIs: bootstrap over tools.

## llama3.1_8b, bfcl (2930 atoms, 502 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| default | 61 | 0.49 | +0.1079 | 0.66 | +0.092 [-0.113, +0.297] |
| description | 394 | 0.71 | -0.0664 | 0.06 | -0.045 [-0.242, +0.164] |
| description_sentence | 16 | 0.52 | +0.0938 | 0.12 | +0.750 [+0.423, +1.091] |
| enum | 77 | 0.12 | +0.0898 | 0.60 | -0.147 [-0.353, +0.068] |
| enum_value | 280 | 0.45 | +0.0714 | 0.19 | +0.053 [-0.058, +0.166] |
| optional_property | 308 | 0.06 | +0.1694 | 0.93 | +0.120 [-0.028, +0.270] |
| param_description | 1178 | 0.67 | +0.0137 | 0.19 | +0.206 [+0.146, +0.271] |
| param_description_sentence | 616 | 0.61 | +0.1080 | 0.24 | +0.115 [+0.050, +0.181] |

- Pooled: constrains − not +0.156 [+0.112, +0.205]; structural kinds − text +0.092 [+0.045, +0.140]; text with a format cue − without +0.019 [-0.026, +0.067].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.099 [+0.053, +0.145]; agrees with the gold version on 89% of atoms.
- Rule kind-aware (delete all non-structural): deletes 2204 atoms, 110711 chars, summed harm +58.000, harm per 1,000 chars +0.524.
- Rule criterion, gold (delete all with constrains = 0): deletes 2110 atoms, 95007 chars, summed harm +11.583, harm per 1,000 chars +0.122.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 2208 atoms, 105369 chars, summed harm +54.250, harm per 1,000 chars +0.515.
- Value atoms (enum, enum value, default): 418; 164 score ≥ 0.8 (exact-match judge, so these were rebuilt literally); their mean harm +0.1072 vs +0.0627 below 0.8.

## llama3.1_8b, rotbench (478 atoms, 83 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 52 | 0.60 | -0.0391 | 0.02 | +0.040 [-0.028, +0.109] |
| description_sentence | 19 | 0.37 | +0.0175 | 0.05 | -0.019 [-0.078, +0.029] |
| optional_property | 123 | 0.02 | +0.0277 | 0.18 | +0.074 [-0.024, +0.216] |
| param_description | 180 | 0.52 | +0.0086 | 0.04 | -0.143 [-0.506, +0.043] |
| param_description_sentence | 104 | 0.40 | +0.0280 | 0.07 | -0.107 [-0.322, +0.005] |

- Pooled: constrains − not +0.002 [-0.120, +0.107]; structural kinds − text +0.020 [-0.011, +0.062]; text with a format cue − without +0.018 [-0.040, +0.089].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.013 [-0.055, +0.085]; agrees with the gold version on 86% of atoms.
- Rule kind-aware (delete all non-structural): deletes 355 atoms, 22899 chars, summed harm +2.761, harm per 1,000 chars +0.121.
- Rule criterion, gold (delete all with constrains = 0): deletes 440 atoms, 30457 chars, summed harm +5.619, harm per 1,000 chars +0.185.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 391 atoms, 25825 chars, summed harm +4.119, harm per 1,000 chars +0.160.
- Optional properties (86): Spearman(invites, harm) -0.092; harm where the model over-fills the property − where it never does -0.062 [-0.237, +0.070] (negative = removing it helps).

## llama3.1_8b, rotbench_noisy (5453 atoms, 1054 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 625 | 0.54 | +0.0224 | 0.01 | -0.023 [-0.039, -0.006] |
| description_sentence | 133 | 0.40 | +0.0177 | 0.04 | -0.018 [-0.051, +0.007] |
| optional_property | 1277 | 0.02 | -0.0031 | 0.13 | -0.011 [-0.045, +0.021] |
| param_description | 2219 | 0.47 | -0.0047 | 0.09 | +0.018 [-0.002, +0.039] |
| param_description_sentence | 1199 | 0.44 | -0.0051 | 0.11 | -0.007 [-0.037, +0.016] |

- Pooled: constrains − not -0.002 [-0.021, +0.015]; structural kinds − text -0.003 [-0.009, +0.003]; text with a format cue − without +0.005 [-0.008, +0.019].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not -0.006 [-0.022, +0.008]; agrees with the gold version on 89% of atoms.
- Rule kind-aware (delete all non-structural): deletes 4176 atoms, 262467 chars, summed harm -0.074, harm per 1,000 chars -0.000.
- Rule criterion, gold (delete all with constrains = 0): deletes 4942 atoms, 331348 chars, summed harm -2.887, harm per 1,000 chars -0.009.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 4850 atoms, 328186 chars, summed harm -0.345, harm per 1,000 chars -0.001.
- Optional properties (600): Spearman(invites, harm) +0.012; harm where the model over-fills the property − where it never does +0.012 [-0.010, +0.034] (negative = removing it helps).

## llama3.3_70b, bfcl (2842 atoms, 492 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| default | 60 | 0.60 | +0.0549 | 0.63 | +0.102 [-0.020, +0.245] |
| description | 389 | 0.76 | -0.0448 | 0.06 | -0.026 [-0.171, +0.104] |
| description_sentence | 17 | 0.66 | +0.0049 | 0.12 | -0.100 [-0.681, +0.488] |
| enum | 76 | 0.20 | -0.0082 | 0.61 | -0.069 [-0.258, +0.125] |
| enum_value | 268 | 0.60 | +0.0113 | 0.18 | +0.232 [+0.119, +0.355] |
| optional_property | 304 | 0.07 | +0.0724 | 0.93 | -0.008 [-0.160, +0.108] |
| param_description | 1147 | 0.72 | +0.0080 | 0.19 | +0.084 [+0.029, +0.141] |
| param_description_sentence | 581 | 0.65 | +0.0848 | 0.24 | +0.042 [-0.020, +0.106] |

- Pooled: constrains − not +0.076 [+0.039, +0.114]; structural kinds − text +0.020 [-0.024, +0.062]; text with a format cue − without -0.007 [-0.050, +0.034].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.063 [+0.017, +0.108]; agrees with the gold version on 85% of atoms.
- Rule kind-aware (delete all non-structural): deletes 2134 atoms, 108079 chars, summed harm +41.042, harm per 1,000 chars +0.380.
- Rule criterion, gold (delete all with constrains = 0): deletes 2044 atoms, 92363 chars, summed harm +5.625, harm per 1,000 chars +0.061.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 2279 atoms, 112942 chars, summed harm +26.708, harm per 1,000 chars +0.236.
- Value atoms (enum, enum value, default): 404; 212 score ≥ 0.8 (exact-match judge, so these were rebuilt literally); their mean harm +0.0108 vs +0.0178 below 0.8.

## llama3.3_70b, rotbench (526 atoms, 86 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 60 | 0.63 | -0.0065 | 0.02 | +0.007 [-0.023, +0.037] |
| description_sentence | 18 | 0.34 | +0.0046 | 0.06 | -0.005 [-0.014, +0.000] |
| optional_property | 145 | 0.09 | -0.0054 | 0.19 | -0.003 [-0.030, +0.018] |
| param_description | 200 | 0.59 | -0.0084 | 0.04 | -0.013 [-0.113, +0.053] |
| param_description_sentence | 103 | 0.52 | -0.0227 | 0.07 | +0.063 [+0.000, +0.181] |

- Pooled: constrains − not +0.007 [-0.009, +0.025]; structural kinds − text +0.006 [-0.006, +0.022]; text with a format cue − without -0.008 [-0.024, +0.007].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not -0.029 [-0.101, +0.015]; agrees with the gold version on 90% of atoms.
- Rule kind-aware (delete all non-structural): deletes 381 atoms, 24275 chars, summed harm -4.324, harm per 1,000 chars -0.178.
- Rule criterion, gold (delete all with constrains = 0): deletes 483 atoms, 33589 chars, summed harm -4.986, harm per 1,000 chars -0.148.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 467 atoms, 32798 chars, summed harm -3.042, harm per 1,000 chars -0.093.
- Optional properties (78): Spearman(invites, harm) +0.043; harm where the model over-fills the property − where it never does -0.000 [-0.041, +0.028] (negative = removing it helps).

## llama3.3_70b, rotbench_noisy (5822 atoms, 1057 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 634 | 0.59 | -0.0006 | 0.01 | +0.001 [-0.016, +0.018] |
| description_sentence | 148 | 0.41 | -0.0163 | 0.05 | +0.017 [-0.012, +0.051] |
| optional_property | 1447 | 0.09 | -0.0043 | 0.13 | +0.004 [-0.028, +0.036] |
| param_description | 2391 | 0.52 | -0.0009 | 0.09 | +0.047 [+0.023, +0.074] |
| param_description_sentence | 1202 | 0.54 | +0.0007 | 0.10 | +0.007 [-0.014, +0.028] |

- Pooled: constrains − not +0.021 [+0.005, +0.038]; structural kinds − text -0.003 [-0.011, +0.003]; text with a format cue − without -0.007 [-0.022, +0.007].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.006 [-0.023, +0.030]; agrees with the gold version on 90% of atoms.
- Rule kind-aware (delete all non-structural): deletes 4375 atoms, 269404 chars, summed harm -4.014, harm per 1,000 chars -0.015.
- Rule criterion, gold (delete all with constrains = 0): deletes 5290 atoms, 351418 chars, summed harm -19.608, harm per 1,000 chars -0.056.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 5398 atoms, 368328 chars, summed harm -11.897, harm per 1,000 chars -0.032.
- Optional properties (568): Spearman(invites, harm) +0.008; harm where the model over-fills the property − where it never does -0.004 [-0.031, +0.020] (negative = removing it helps).

## qwen2.5_14b, bfcl (2874 atoms, 489 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| default | 58 | 0.60 | +0.0647 | 0.62 | +0.055 [-0.112, +0.218] |
| description | 378 | 0.84 | -0.0615 | 0.06 | +0.032 [-0.095, +0.134] |
| description_sentence | 16 | 0.72 | +0.0312 | 0.12 | +0.155 [-0.167, +0.519] |
| enum | 74 | 0.19 | -0.0563 | 0.57 | +0.176 [-0.052, +0.412] |
| enum_value | 258 | 0.49 | +0.0187 | 0.17 | +0.285 [+0.125, +0.447] |
| optional_property | 316 | 0.07 | +0.1105 | 0.92 | +0.099 [+0.028, +0.179] |
| param_description | 1167 | 0.72 | +0.0198 | 0.19 | +0.138 [+0.085, +0.195] |
| param_description_sentence | 607 | 0.69 | +0.0843 | 0.23 | +0.111 [+0.042, +0.186] |

- Pooled: constrains − not +0.133 [+0.094, +0.174]; structural kinds − text +0.032 [-0.021, +0.085]; text with a format cue − without +0.039 [-0.010, +0.094].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.077 [+0.035, +0.121]; agrees with the gold version on 86% of atoms.
- Rule kind-aware (delete all non-structural): deletes 2168 atoms, 108600 chars, summed harm +51.500, harm per 1,000 chars +0.474.
- Rule criterion, gold (delete all with constrains = 0): deletes 2071 atoms, 93173 chars, summed harm -11.500, harm per 1,000 chars -0.123.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 2257 atoms, 110660 chars, summed harm +33.833, harm per 1,000 chars +0.306.
- Value atoms (enum, enum value, default): 390; 176 score ≥ 0.8 (exact-match judge, so these were rebuilt literally); their mean harm +0.0701 vs -0.0370 below 0.8.

## qwen2.5_14b, rotbench (565 atoms, 83 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 59 | 0.64 | +0.0552 | 0.02 | -0.056 [-0.130, +0.005] |
| description_sentence | 20 | 0.42 | +0.0250 | 0.05 | -0.026 [-0.083, +0.020] |
| optional_property | 155 | 0.09 | -0.0083 | 0.19 | +0.003 [-0.084, +0.116] |
| param_description | 216 | 0.60 | -0.0169 | 0.04 | +0.246 [+0.029, +0.514] |
| param_description_sentence | 115 | 0.53 | +0.0158 | 0.05 | +0.008 [-0.033, +0.067] |

- Pooled: constrains − not +0.045 [-0.042, +0.152]; structural kinds − text -0.013 [-0.033, +0.007]; text with a format cue − without -0.001 [-0.076, +0.069].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not -0.009 [-0.055, +0.038]; agrees with the gold version on 92% of atoms.
- Rule kind-aware (delete all non-structural): deletes 410 atoms, 26320 chars, summed harm +1.937, harm per 1,000 chars +0.074.
- Rule criterion, gold (delete all with constrains = 0): deletes 519 atoms, 36615 chars, summed harm -1.302, harm per 1,000 chars -0.036.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 490 atoms, 33579 chars, summed harm +1.120, harm per 1,000 chars +0.033.
- Optional properties (111): Spearman(invites, harm) -0.176; harm where the model over-fills the property − where it never does -0.092 [-0.240, +0.022] (negative = removing it helps).

## qwen2.5_14b, rotbench_noisy (5996 atoms, 1028 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 624 | 0.58 | +0.0232 | 0.01 | -0.023 [-0.046, -0.000] |
| description_sentence | 148 | 0.43 | +0.0236 | 0.04 | -0.025 [-0.064, +0.015] |
| optional_property | 1502 | 0.09 | -0.0114 | 0.13 | -0.002 [-0.045, +0.040] |
| param_description | 2437 | 0.53 | -0.0042 | 0.09 | +0.045 [+0.000, +0.090] |
| param_description_sentence | 1285 | 0.55 | +0.0039 | 0.11 | +0.022 [-0.006, +0.052] |

- Pooled: constrains − not +0.018 [-0.010, +0.048]; structural kinds − text -0.014 [-0.024, -0.005]; text with a format cue − without -0.006 [-0.032, +0.017].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.002 [-0.026, +0.030]; agrees with the gold version on 91% of atoms.
- Rule kind-aware (delete all non-structural): deletes 4494 atoms, 288706 chars, summed harm +12.742, harm per 1,000 chars +0.044.
- Rule criterion, gold (delete all with constrains = 0): deletes 5432 atoms, 374275 chars, summed harm -13.326, harm per 1,000 chars -0.036.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 5347 atoms, 367805 chars, summed harm -4.755, harm per 1,000 chars -0.013.
- Optional properties (869): Spearman(invites, harm) -0.064; harm where the model over-fills the property − where it never does -0.029 [-0.071, +0.012] (negative = removing it helps).

## qwen2.5_32b, bfcl (2837 atoms, 487 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| default | 55 | 0.64 | +0.0515 | 0.62 | +0.096 [-0.035, +0.224] |
| description | 384 | 0.84 | -0.0072 | 0.06 | -0.033 [-0.148, +0.082] |
| description_sentence | 14 | 0.55 | +0.0238 | 0.14 | +0.361 [+0.167, +0.569] |
| enum | 74 | 0.15 | -0.0546 | 0.59 | +0.132 [-0.072, +0.337] |
| enum_value | 261 | 0.62 | -0.0078 | 0.19 | +0.259 [+0.128, +0.399] |
| optional_property | 307 | 0.07 | +0.0136 | 0.93 | -0.026 [-0.103, +0.034] |
| param_description | 1149 | 0.73 | +0.0068 | 0.19 | +0.052 [+0.007, +0.096] |
| param_description_sentence | 593 | 0.61 | +0.0368 | 0.23 | +0.017 [-0.031, +0.068] |

- Pooled: constrains − not +0.045 [+0.015, +0.077]; structural kinds − text -0.011 [-0.060, +0.031]; text with a format cue − without +0.011 [-0.034, +0.050].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.063 [+0.021, +0.108]; agrees with the gold version on 84% of atoms.
- Rule kind-aware (delete all non-structural): deletes 2140 atoms, 107396 chars, summed harm +27.250, harm per 1,000 chars +0.254.
- Rule criterion, gold (delete all with constrains = 0): deletes 2042 atoms, 91989 chars, summed harm -5.542, harm per 1,000 chars -0.060.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 2281 atoms, 112850 chars, summed harm -5.458, harm per 1,000 chars -0.048.
- Value atoms (enum, enum value, default): 390; 207 score ≥ 0.8 (exact-match judge, so these were rebuilt literally); their mean harm +0.0076 vs -0.0264 below 0.8.

## qwen2.5_32b, rotbench (542 atoms, 83 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 61 | 0.67 | +0.0456 | 0.02 | -0.046 [-0.123, +0.021] |
| description_sentence | 19 | 0.45 | +0.0351 | 0.05 | -0.037 [-0.087, +0.000] |
| optional_property | 151 | 0.09 | +0.0043 | 0.16 | -0.066 [-0.183, +0.033] |
| param_description | 210 | 0.62 | +0.0034 | 0.04 | +0.048 [-0.077, +0.158] |
| param_description_sentence | 101 | 0.49 | +0.0417 | 0.09 | -0.007 [-0.135, +0.131] |

- Pooled: constrains − not -0.029 [-0.108, +0.041]; structural kinds − text -0.017 [-0.045, +0.010]; text with a format cue − without +0.049 [-0.049, +0.141].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not -0.054 [-0.123, +0.011]; agrees with the gold version on 89% of atoms.
- Rule kind-aware (delete all non-structural): deletes 391 atoms, 25746 chars, summed harm +8.366, harm per 1,000 chars +0.325.
- Rule criterion, gold (delete all with constrains = 0): deletes 498 atoms, 36170 chars, summed harm +9.477, harm per 1,000 chars +0.262.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 455 atoms, 31745 chars, summed harm +11.541, harm per 1,000 chars +0.364.
- Optional properties (115): Spearman(invites, harm) -0.167; harm where the model over-fills the property − where it never does -0.047 [-0.147, +0.059] (negative = removing it helps).

## qwen2.5_32b, rotbench_noisy (5786 atoms, 1007 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 602 | 0.62 | +0.0217 | 0.01 | -0.022 [-0.044, +0.002] |
| description_sentence | 150 | 0.43 | -0.0050 | 0.04 | +0.005 [-0.021, +0.033] |
| optional_property | 1444 | 0.05 | -0.0146 | 0.13 | -0.002 [-0.048, +0.041] |
| param_description | 2372 | 0.56 | +0.0018 | 0.09 | +0.078 [+0.034, +0.125] |
| param_description_sentence | 1218 | 0.49 | -0.0011 | 0.12 | +0.017 [-0.026, +0.058] |

- Pooled: constrains − not +0.030 [-0.001, +0.062]; structural kinds − text -0.018 [-0.029, -0.008]; text with a format cue − without +0.025 [+0.000, +0.051].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not -0.014 [-0.045, +0.013]; agrees with the gold version on 90% of atoms.
- Rule kind-aware (delete all non-structural): deletes 4342 atoms, 276212 chars, summed harm +15.298, harm per 1,000 chars +0.055.
- Rule criterion, gold (delete all with constrains = 0): deletes 5243 atoms, 357830 chars, summed harm -20.010, harm per 1,000 chars -0.056.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 5060 atoms, 341911 chars, summed harm +4.084, harm per 1,000 chars +0.012.
- Optional properties (924): Spearman(invites, harm) -0.071; harm where the model over-fills the property − where it never does -0.041 [-0.076, -0.007] (negative = removing it helps).

## qwen2.5_7b, bfcl (2903 atoms, 491 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| default | 56 | 0.52 | +0.0551 | 0.62 | +0.133 [+0.000, +0.277] |
| description | 395 | 0.81 | -0.0475 | 0.06 | -0.145 [-0.335, +0.040] |
| description_sentence | 17 | 0.66 | +0.1127 | 0.18 | +0.268 [-0.185, +0.964] |
| enum | 82 | 0.22 | +0.0274 | 0.62 | +0.001 [-0.229, +0.223] |
| enum_value | 293 | 0.13 | +0.0717 | 0.18 | +0.162 [+0.038, +0.290] |
| optional_property | 306 | 0.07 | +0.1035 | 0.92 | -0.038 [-0.178, +0.080] |
| param_description | 1157 | 0.68 | +0.0141 | 0.19 | +0.105 [+0.049, +0.163] |
| param_description_sentence | 597 | 0.61 | +0.0898 | 0.24 | +0.068 [-0.005, +0.148] |

- Pooled: constrains − not +0.089 [+0.050, +0.129]; structural kinds − text +0.054 [+0.012, +0.101]; text with a format cue − without -0.013 [-0.063, +0.041].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.095 [+0.052, +0.136]; agrees with the gold version on 86% of atoms.
- Rule kind-aware (delete all non-structural): deletes 2166 atoms, 110094 chars, summed harm +53.083, harm per 1,000 chars +0.482.
- Rule criterion, gold (delete all with constrains = 0): deletes 2090 atoms, 94428 chars, summed harm +27.917, harm per 1,000 chars +0.296.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 2300 atoms, 113892 chars, summed harm +42.667, harm per 1,000 chars +0.375.
- Value atoms (enum, enum value, default): 431; 86 score ≥ 0.8 (exact-match judge, so these were rebuilt literally); their mean harm +0.0397 vs +0.0664 below 0.8.

## qwen2.5_7b, rotbench (540 atoms, 86 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 57 | 0.60 | -0.0020 | 0.02 | +0.002 [-0.064, +0.072] |
| description_sentence | 20 | 0.48 | -0.0417 | 0.05 | +0.044 [-0.042, +0.176] |
| optional_property | 144 | 0.08 | +0.0012 | 0.18 | -0.017 [-0.078, +0.045] |
| param_description | 202 | 0.57 | -0.0025 | 0.03 | -0.042 [-0.221, +0.084] |
| param_description_sentence | 117 | 0.46 | -0.0064 | 0.06 | +0.083 [-0.026, +0.302] |

- Pooled: constrains − not +0.001 [-0.039, +0.042]; structural kinds − text +0.007 [-0.017, +0.032]; text with a format cue − without -0.013 [-0.121, +0.070].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.008 [-0.015, +0.034]; agrees with the gold version on 88% of atoms.
- Rule kind-aware (delete all non-structural): deletes 396 atoms, 25245 chars, summed harm -2.208, harm per 1,000 chars -0.087.
- Rule criterion, gold (delete all with constrains = 0): deletes 498 atoms, 34823 chars, summed harm -1.908, harm per 1,000 chars -0.055.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 456 atoms, 31571 chars, summed harm -2.325, harm per 1,000 chars -0.074.
- Optional properties (105): Spearman(invites, harm) +0.018; harm where the model over-fills the property − where it never does +0.008 [-0.033, +0.046] (negative = removing it helps).

## qwen2.5_7b, rotbench_noisy (5688 atoms, 1032 tools)

| kind | atoms | mean score | mean harm | share constrains | harm, constrains − not [95% CI] |
|---|---|---|---|---|---|
| description | 604 | 0.60 | +0.0265 | 0.01 | -0.027 [-0.051, -0.004] |
| description_sentence | 144 | 0.49 | -0.0197 | 0.03 | +0.020 [-0.002, +0.054] |
| optional_property | 1394 | 0.08 | -0.0095 | 0.13 | -0.018 [-0.052, +0.019] |
| param_description | 2315 | 0.52 | -0.0017 | 0.09 | +0.068 [+0.031, +0.109] |
| param_description_sentence | 1231 | 0.49 | -0.0060 | 0.11 | +0.005 [-0.022, +0.031] |

- Pooled: constrains − not +0.018 [-0.003, +0.040]; structural kinds − text -0.010 [-0.019, -0.002]; text with a format cue − without -0.008 [-0.027, +0.011].
- Label-free version (values from the model's own uncompressed calls): constrains_self − not +0.005 [-0.016, +0.026]; agrees with the gold version on 89% of atoms.
- Rule kind-aware (delete all non-structural): deletes 4294 atoms, 266672 chars, summed harm +1.848, harm per 1,000 chars +0.007.
- Rule criterion, gold (delete all with constrains = 0): deletes 5149 atoms, 340486 chars, summed harm -19.244, harm per 1,000 chars -0.057.
- Rule criterion, label-free (delete all with constrains_self = 0): deletes 5004 atoms, 332175 chars, summed harm -13.032, harm per 1,000 chars -0.039.
- Optional properties (823): Spearman(invites, harm) +0.011; harm where the model over-fills the property − where it never does -0.003 [-0.030, +0.024] (negative = removing it helps).

