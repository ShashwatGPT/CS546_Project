# Exp 15 (H3): clean-name scores against noisy-name scores, noisy RoTBench

`vgc_cn@τ` against `vgc@τ`, both evaluated on the noisy schema; `diff` = vgc_cn - vgc on `cf` (paired bootstrap interval, McNemar, Holm over these rows). Direct pairs at the same τ; the savings differ. All metrics and each arm against the full schema: exp15_clean_names.csv.

| model | tau | n | saving_vgc_cn | saving_vgc | acc_none | acc_vgc_cn | acc_vgc | diff | ci_lo | ci_hi | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5_7b-instruct-q8_0 | 0.8 | 1225 | 0.100 | 0.088 | 0.213 | 0.198 | 0.207 | -0.008 | -0.020 | 0.004 | 0.229 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | 0.5 | 1225 | 0.252 | 0.235 | 0.213 | 0.184 | 0.185 | -0.002 | -0.014 | 0.010 | 0.894 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | 0.8 | 1225 | 0.112 | 0.096 | 0.242 | 0.225 | 0.233 | -0.007 | -0.022 | 0.007 | 0.386 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | 0.5 | 1225 | 0.253 | 0.239 | 0.242 | 0.205 | 0.221 | -0.016 | -0.031 | -0.002 | 0.033 | 0.330 |
| qwen2.5_32b-instruct-q8_0 | 0.8 | 1225 | 0.096 | 0.088 | 0.258 | 0.241 | 0.256 | -0.016 | -0.029 | -0.002 | 0.034 | 0.330 |
| qwen2.5_32b-instruct-q8_0 | 0.5 | 1225 | 0.256 | 0.239 | 0.258 | 0.229 | 0.233 | -0.004 | -0.016 | 0.009 | 0.615 | 1.000 |
| llama3.1_8b-instruct-q8_0 | 0.8 | 1225 | 0.100 | 0.083 | 0.140 | 0.140 | 0.144 | -0.004 | -0.015 | 0.007 | 0.542 | 1.000 |
| llama3.1_8b-instruct-q8_0 | 0.5 | 1225 | 0.208 | 0.194 | 0.140 | 0.126 | 0.126 | 0.000 | -0.011 | 0.011 | 1.000 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | 0.8 | 1225 | 0.098 | 0.092 | 0.162 | 0.164 | 0.162 | 0.002 | -0.008 | 0.014 | 0.771 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | 0.5 | 1225 | 0.247 | 0.232 | 0.162 | 0.149 | 0.149 | -0.001 | -0.013 | 0.011 | 1.000 | 1.000 |
