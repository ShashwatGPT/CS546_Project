# Baseline results

Main metric per dataset (change against no compression) and the share of schema tokens saved. MetaTool: selection accuracy; BFCL: argument (AST) accuracy; RoTBench: content filling (CF).

| model | condition | metatool | metatool_saved | bfcl | bfcl_saved | rotbench | rotbench_saved |
|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | none | 0.537 (+0.000) | 0% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | first@0.75 | 0.540 (+0.003) | 14% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | first@0.5 | 0.543 (+0.007) | 29% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | first@0.25 | 0.470 (-0.067) | 43% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | last@0.75 | 0.533 (-0.003) | 14% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | last@0.5 | 0.523 (-0.013) | 29% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | last@0.25 | 0.497 (-0.040) | 43% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.75 | 0.533 (-0.003) | 18% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.5 | 0.540 (+0.003) | 32% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.25 | 0.503 (-0.033) | 45% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | no_desc | 0.393 (-0.143) | 74% |  |  |  |  |

## qwen2.5_7b-instruct-q8_0 · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.537 [0.480, 0.593] | 300 | 6144.000 | 0.000 | 1.000 | 0.093 | 0.000 | 2.645 | 5.382 | 7.370 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.540 [0.480, 0.597] | 300 | 5268.000 | 0.143 | 0.997 | 0.070 | 0.000 | 3.011 | 6.399 | 6.058 | 0.003 | 21 | 20 | 1.000 |
| first@0.5 | 0.543 [0.487, 0.600] | 300 | 4373.000 | 0.288 | 1.000 | 0.057 | 0.000 | 2.282 | 4.474 | 6.742 | 0.007 | 19 | 17 | 0.868 |
| first@0.25 | 0.470 [0.413, 0.527] | 300 | 3491.000 | 0.432 | 1.000 | 0.067 | 0.000 | 1.794 | 3.801 | 8.264 | -0.067 | 17 | 37 | 0.009 |
| last@0.75 | 0.533 [0.477, 0.587] | 300 | 5277.000 | 0.141 | 1.000 | 0.057 | 0.000 | 3.267 | 8.178 | 5.833 | -0.003 | 18 | 19 | 1.000 |
| last@0.5 | 0.523 [0.467, 0.580] | 300 | 4370.000 | 0.289 | 1.000 | 0.063 | 0.000 | 3.695 | 7.426 | 4.271 | -0.013 | 28 | 32 | 0.699 |
| last@0.25 | 0.497 [0.440, 0.550] | 300 | 3494.000 | 0.431 | 0.997 | 0.057 | 0.003 | 1.664 | 3.941 | 9.316 | -0.040 | 29 | 41 | 0.188 |
| llmlingua2@0.75 | 0.533 [0.473, 0.587] | 300 | 5039.000 | 0.180 | 1.000 | 0.080 | 0.000 | 2.091 | 3.783 | 7.631 | -0.003 | 12 | 13 | 1.000 |
| llmlingua2@0.5 | 0.540 [0.480, 0.597] | 300 | 4167.000 | 0.322 | 1.000 | 0.060 | 0.000 | 1.858 | 3.850 | 8.099 | 0.003 | 22 | 21 | 1.000 |
| llmlingua2@0.25 | 0.503 [0.447, 0.560] | 300 | 3381.000 | 0.450 | 1.000 | 0.043 | 0.000 | 1.644 | 3.443 | 8.684 | -0.033 | 25 | 35 | 0.245 |
| no_desc | 0.393 [0.337, 0.447] | 300 | 1621.000 | 0.736 | 1.000 | 0.100 | 0.000 | 0.776 | 1.584 | 15.801 | -0.143 | 21 | 64 | 0.000 |

## Main metric by category (no compression)

| model | dataset | category | n | metric | accuracy |
|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | metatool | single_tool | 300 | selection | 0.537 |
