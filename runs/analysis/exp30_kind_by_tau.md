# Exp 30 (RQ1): what VGC deletes, by kind

4 datasets x 5 target models x τ in {0.95, 0.9, 0.8, 0.7, 0.5}; each unique tool counts once. Recomputed from the stored scores, no model calls. Per-model rows: exp30_kind_by_tau.csv.

## Top kind per dataset and τ (shares averaged over the 5 models)

`share_of_deleted_tokens`: the kind's part of all deleted tokens. `models_where_top`: models in which the same kind is first by tokens. `top_kind_by_count` uses atom counts. `most_removed_kind` is the kind that loses the largest share of its own tokens (`kind_tokens_removed_share`).

| dataset | tau | models | top_kind_by_tokens | share_of_deleted_tokens | models_where_top | second_kind | second_share | top_kind_by_count | share_of_deleted | most_removed_kind | kind_tokens_removed_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| metatool | 0.950 | 5 | description | 0.895 | 5 | description_sentence | 0.105 | description | 0.831 | description | 0.025 |
| metatool | 0.900 | 5 | description | 0.895 | 5 | description_sentence | 0.105 | description | 0.831 | description | 0.025 |
| metatool | 0.800 | 5 | description | 0.820 | 5 | description_sentence | 0.180 | description | 0.764 | description_sentence | 0.149 |
| metatool | 0.700 | 5 | description | 0.824 | 5 | description_sentence | 0.176 | description | 0.769 | description_sentence | 0.151 |
| metatool | 0.500 | 5 | description | 0.917 | 5 | description_sentence | 0.083 | description | 0.852 | description_sentence | 0.622 |
| bfcl | 0.950 | 5 | param_description | 0.575 | 5 | description | 0.264 | param_description | 0.527 | default | 0.515 |
| bfcl | 0.900 | 5 | param_description | 0.572 | 5 | description | 0.269 | param_description | 0.527 | default | 0.515 |
| bfcl | 0.800 | 5 | param_description | 0.522 | 5 | description | 0.351 | param_description | 0.503 | description | 0.707 |
| bfcl | 0.700 | 5 | param_description | 0.522 | 5 | description | 0.351 | param_description | 0.503 | description | 0.709 |
| bfcl | 0.500 | 5 | param_description | 0.583 | 5 | description | 0.339 | param_description | 0.598 | description | 0.949 |
| rotbench | 0.950 | 5 | param_description | 0.365 | 4 | optional_property | 0.290 | param_description | 0.352 | description | 0.116 |
| rotbench | 0.900 | 5 | param_description | 0.367 | 4 | optional_property | 0.288 | param_description | 0.353 | description | 0.116 |
| rotbench | 0.800 | 5 | param_description | 0.324 | 5 | description | 0.299 | param_description | 0.306 | description | 0.252 |
| rotbench | 0.700 | 5 | param_description | 0.324 | 4 | description | 0.300 | param_description | 0.306 | description | 0.253 |
| rotbench | 0.500 | 5 | description | 0.395 | 5 | param_description | 0.366 | description | 0.377 | description | 0.746 |
| rotbench_noisy | 0.950 | 5 | param_description | 0.433 | 5 | optional_property | 0.258 | param_description | 0.376 | param_description_sentence | 0.091 |
| rotbench_noisy | 0.900 | 5 | param_description | 0.433 | 5 | optional_property | 0.257 | param_description | 0.375 | param_description_sentence | 0.091 |
| rotbench_noisy | 0.800 | 5 | param_description | 0.395 | 5 | description | 0.240 | param_description | 0.332 | description | 0.174 |
| rotbench_noisy | 0.700 | 5 | param_description | 0.395 | 5 | description | 0.240 | param_description | 0.333 | description | 0.175 |
| rotbench_noisy | 0.500 | 5 | param_description | 0.413 | 5 | description | 0.378 | param_description | 0.389 | description | 0.691 |

## Every kind (mean over the 5 models)

| dataset | tau | kind | share_of_deleted | share_of_deleted_tokens | kind_tokens_removed_share |
|---|---|---|---|---|---|
| metatool | 0.950 | description | 0.831 | 0.895 | 0.025 |
| metatool | 0.950 | description_sentence | 0.169 | 0.105 | 0.012 |
| metatool | 0.900 | description | 0.831 | 0.895 | 0.025 |
| metatool | 0.900 | description_sentence | 0.169 | 0.105 | 0.012 |
| metatool | 0.800 | description | 0.764 | 0.820 | 0.105 |
| metatool | 0.800 | description_sentence | 0.236 | 0.180 | 0.149 |
| metatool | 0.700 | description | 0.769 | 0.824 | 0.106 |
| metatool | 0.700 | description_sentence | 0.231 | 0.176 | 0.151 |
| metatool | 0.500 | description | 0.852 | 0.917 | 0.494 |
| metatool | 0.500 | description_sentence | 0.148 | 0.083 | 0.622 |
| bfcl | 0.950 | param_description | 0.527 | 0.575 | 0.345 |
| bfcl | 0.950 | description | 0.189 | 0.264 | 0.384 |
| bfcl | 0.950 | param_description_sentence | 0.141 | 0.088 | 0.255 |
| bfcl | 0.950 | enum_value | 0.088 | 0.028 | 0.444 |
| bfcl | 0.950 | enum | 0.014 | 0.016 | 0.138 |
| bfcl | 0.950 | default | 0.031 | 0.015 | 0.515 |
| bfcl | 0.950 | optional_property | 0.008 | 0.013 | 0.019 |
| bfcl | 0.950 | description_sentence | 0.002 | 0.001 | 0.226 |
| bfcl | 0.900 | param_description | 0.527 | 0.572 | 0.347 |
| bfcl | 0.900 | description | 0.192 | 0.269 | 0.395 |
| bfcl | 0.900 | param_description_sentence | 0.139 | 0.087 | 0.256 |
| bfcl | 0.900 | enum_value | 0.087 | 0.028 | 0.444 |
| bfcl | 0.900 | enum | 0.013 | 0.015 | 0.138 |
| bfcl | 0.900 | default | 0.031 | 0.015 | 0.515 |
| bfcl | 0.900 | optional_property | 0.008 | 0.013 | 0.019 |
| bfcl | 0.900 | description_sentence | 0.002 | 0.001 | 0.226 |
| bfcl | 0.800 | param_description | 0.503 | 0.522 | 0.431 |
| bfcl | 0.800 | description | 0.265 | 0.351 | 0.707 |
| bfcl | 0.800 | param_description_sentence | 0.118 | 0.073 | 0.330 |
| bfcl | 0.800 | enum_value | 0.070 | 0.020 | 0.444 |
| bfcl | 0.800 | enum | 0.011 | 0.011 | 0.138 |
| bfcl | 0.800 | default | 0.025 | 0.011 | 0.515 |
| bfcl | 0.800 | optional_property | 0.007 | 0.010 | 0.019 |
| bfcl | 0.800 | description_sentence | 0.002 | 0.002 | 0.523 |
| bfcl | 0.700 | param_description | 0.503 | 0.522 | 0.431 |
| bfcl | 0.700 | description | 0.265 | 0.351 | 0.709 |
| bfcl | 0.700 | param_description_sentence | 0.118 | 0.073 | 0.330 |
| bfcl | 0.700 | enum_value | 0.070 | 0.020 | 0.444 |
| bfcl | 0.700 | enum | 0.011 | 0.011 | 0.138 |
| bfcl | 0.700 | default | 0.025 | 0.011 | 0.515 |
| bfcl | 0.700 | optional_property | 0.007 | 0.010 | 0.019 |
| bfcl | 0.700 | description_sentence | 0.002 | 0.002 | 0.532 |
| bfcl | 0.500 | param_description | 0.598 | 0.583 | 0.691 |
| bfcl | 0.500 | description | 0.272 | 0.339 | 0.949 |
| bfcl | 0.500 | optional_property | 0.019 | 0.029 | 0.080 |
| bfcl | 0.500 | param_description_sentence | 0.035 | 0.021 | 0.406 |
| bfcl | 0.500 | enum_value | 0.055 | 0.014 | 0.445 |
| bfcl | 0.500 | enum | 0.008 | 0.008 | 0.143 |
| bfcl | 0.500 | default | 0.013 | 0.005 | 0.554 |
| bfcl | 0.500 | description_sentence | 0.001 | 0.001 | 0.875 |
| rotbench | 0.950 | param_description | 0.352 | 0.365 | 0.086 |
| rotbench | 0.950 | optional_property | 0.201 | 0.290 | 0.054 |
| rotbench | 0.950 | description | 0.210 | 0.201 | 0.116 |
| rotbench | 0.950 | param_description_sentence | 0.204 | 0.121 | 0.080 |
| rotbench | 0.950 | description_sentence | 0.033 | 0.022 | 0.055 |
| rotbench | 0.900 | param_description | 0.353 | 0.367 | 0.086 |
| rotbench | 0.900 | optional_property | 0.201 | 0.288 | 0.054 |
| rotbench | 0.900 | description | 0.210 | 0.201 | 0.116 |
| rotbench | 0.900 | param_description_sentence | 0.204 | 0.121 | 0.080 |
| rotbench | 0.900 | description_sentence | 0.033 | 0.022 | 0.055 |
| rotbench | 0.800 | param_description | 0.306 | 0.324 | 0.100 |
| rotbench | 0.800 | description | 0.296 | 0.299 | 0.252 |
| rotbench | 0.800 | optional_property | 0.146 | 0.196 | 0.054 |
| rotbench | 0.800 | param_description_sentence | 0.213 | 0.155 | 0.131 |
| rotbench | 0.800 | description_sentence | 0.038 | 0.026 | 0.141 |
| rotbench | 0.700 | param_description | 0.306 | 0.324 | 0.100 |
| rotbench | 0.700 | description | 0.296 | 0.300 | 0.253 |
| rotbench | 0.700 | optional_property | 0.147 | 0.196 | 0.054 |
| rotbench | 0.700 | param_description_sentence | 0.213 | 0.155 | 0.131 |
| rotbench | 0.700 | description_sentence | 0.038 | 0.026 | 0.141 |
| rotbench | 0.500 | description | 0.377 | 0.395 | 0.746 |
| rotbench | 0.500 | param_description | 0.372 | 0.366 | 0.198 |
| rotbench | 0.500 | param_description_sentence | 0.135 | 0.120 | 0.247 |
| rotbench | 0.500 | optional_property | 0.087 | 0.097 | 0.059 |
| rotbench | 0.500 | description_sentence | 0.029 | 0.022 | 0.687 |
| rotbench_noisy | 0.950 | param_description | 0.376 | 0.433 | 0.081 |
| rotbench_noisy | 0.950 | optional_property | 0.197 | 0.258 | 0.046 |
| rotbench_noisy | 0.950 | description | 0.157 | 0.149 | 0.073 |
| rotbench_noisy | 0.950 | param_description_sentence | 0.248 | 0.146 | 0.091 |
| rotbench_noisy | 0.950 | description_sentence | 0.023 | 0.014 | 0.034 |
| rotbench_noisy | 0.900 | param_description | 0.375 | 0.433 | 0.081 |
| rotbench_noisy | 0.900 | optional_property | 0.197 | 0.257 | 0.046 |
| rotbench_noisy | 0.900 | description | 0.158 | 0.150 | 0.073 |
| rotbench_noisy | 0.900 | param_description_sentence | 0.248 | 0.146 | 0.091 |
| rotbench_noisy | 0.900 | description_sentence | 0.023 | 0.014 | 0.034 |
| rotbench_noisy | 0.800 | param_description | 0.332 | 0.395 | 0.100 |
| rotbench_noisy | 0.800 | description | 0.241 | 0.240 | 0.174 |
| rotbench_noisy | 0.800 | param_description_sentence | 0.258 | 0.176 | 0.149 |
| rotbench_noisy | 0.800 | optional_property | 0.142 | 0.172 | 0.046 |
| rotbench_noisy | 0.800 | description_sentence | 0.027 | 0.017 | 0.096 |
| rotbench_noisy | 0.700 | param_description | 0.333 | 0.395 | 0.100 |
| rotbench_noisy | 0.700 | description | 0.241 | 0.240 | 0.175 |
| rotbench_noisy | 0.700 | param_description_sentence | 0.258 | 0.176 | 0.149 |
| rotbench_noisy | 0.700 | optional_property | 0.142 | 0.172 | 0.046 |
| rotbench_noisy | 0.700 | description_sentence | 0.027 | 0.017 | 0.096 |
| rotbench_noisy | 0.500 | param_description | 0.389 | 0.413 | 0.213 |
| rotbench_noisy | 0.500 | description | 0.364 | 0.378 | 0.691 |
| rotbench_noisy | 0.500 | param_description_sentence | 0.146 | 0.115 | 0.285 |
| rotbench_noisy | 0.500 | optional_property | 0.075 | 0.077 | 0.050 |
| rotbench_noisy | 0.500 | description_sentence | 0.027 | 0.018 | 0.688 |
