# Exp 34: verifier-guided compression

LLMLingua-2 at the same saving is interpolated between its measured rates.

| dataset | model | condition | Δ vs none | schema saving | +/− | Holm p | LLMLingua-2 Δ at same saving (interpolated) | ours − LLMLingua-2 |
|---|---|---|---|---|---|---|---|---|
| metatool | qwen2.5 | vgc_ll@0.8 | -0.006 | 23.4% | 55/61 | 1.0 | -0.001 | -0.005 |
| metatool | qwen2.5 | vgc_ll@0.5 | -0.007 | 33.7% | 67/74 | 1.0 | -0.010 | +0.003 |
| metatool | qwen2.5 | vgc_lld@0.8 | -0.022 | 28.0% | 61/83 | 0.2394 | -0.003 | -0.019 |
| metatool | qwen2.5 | vgc_lld@0.5 | -0.106 | 53.7% | 61/167 | 0.0 |  |  |
| metatool | qwen2.5 | llmlingua2@0.25 | -0.047 | 45.0% | 72/119 |  |  |  |
| metatool | qwen2.5 | llmlingua2@0.5 | -0.005 | 32.2% | 62/67 |  |  |  |
| metatool | qwen2.5 | llmlingua2@0.75 | +0.001 | 18.0% | 46/45 |  |  |  |
| metatool | qwen2.5 | llmlingua2@0.9 | -0.014 | 7.4% | 35/49 |  |  |  |
| metatool | qwen2.5 | easytool | +0.007 | 18.0% | 53/46 |  |  |  |
| metatool | qwen2.5 | vgc_kind_b | -0.037 | 8.1% | 46/83 |  |  |  |
| metatool | qwen2.5 | vgc@0.8 | -0.033 | 8.1% | 47/80 |  |  |  |
| metatool | qwen2.5 | vgc@0.5 | -0.101 | 41.4% | 63/164 |  |  |  |
| metatool | qwen2.5 | no_desc | -0.156 | 73.6% | 71/227 |  |  |  |
| metatool | llama3.1 | vgc_ll@0.8 | -0.040 | 28.5% | 41/81 | 0.0004 | -0.040 | +0.000 |
| metatool | llama3.1 | vgc_ll@0.5 | -0.071 | 38.5% | 41/112 | 0.0 | -0.057 | -0.014 |
| metatool | llama3.1 | vgc_lld@0.8 | -0.052 | 30.6% | 42/94 | 0.0 | -0.045 | -0.007 |
| metatool | llama3.1 | vgc_lld@0.5 | -0.132 | 51.6% | 34/166 | 0.0 |  |  |
| metatool | llama3.1 | llmlingua2@0.25 | -0.067 | 45.0% | 46/113 |  |  |  |
| metatool | llama3.1 | llmlingua2@0.5 | -0.048 | 32.2% | 44/92 |  |  |  |
| metatool | llama3.1 | llmlingua2@0.75 | -0.018 | 18.0% | 35/53 |  |  |  |
| metatool | llama3.1 | llmlingua2@0.9 | -0.002 | 7.4% | 38/40 |  |  |  |
| metatool | llama3.1 | easytool | +0.026 | 12.2% | 74/48 |  |  |  |
| metatool | llama3.1 | vgc_kind_b | -0.004 | 5.0% | 41/45 |  |  |  |
| metatool | llama3.1 | vgc@0.8 | -0.001 | 5.0% | 41/42 |  |  |  |
| metatool | llama3.1 | vgc@0.5 | -0.087 | 31.4% | 49/136 |  |  |  |
| metatool | llama3.1 | no_desc | -0.220 | 73.6% | 42/262 |  |  |  |
| bfcl | qwen2.5 | vgc_ll@0.8 | -0.028 | 14.1% | 10/27 | 0.0076 | -0.051 | +0.022 |
| bfcl | qwen2.5 | vgc_ll@0.5 | -0.125 | 18.0% | 10/85 | 0.0 | -0.128 | +0.003 |
| bfcl | qwen2.5 | vgc_lld@0.8 | -0.048 | 26.8% | 10/39 | 0.0 |  |  |
| bfcl | qwen2.5 | vgc_lld@0.5 | -0.120 | 36.6% | 9/81 | 0.0 |  |  |
| bfcl | qwen2.5 | llmlingua2@0.25 | -0.150 | 19.1% | 7/97 |  |  |  |
| bfcl | qwen2.5 | llmlingua2@0.5 | -0.033 | 13.2% | 6/26 |  |  |  |
| bfcl | qwen2.5 | llmlingua2@0.75 | +0.003 | 7.2% | 7/5 |  |  |  |
| bfcl | qwen2.5 | llmlingua2@0.9 | +0.002 | 3.3% | 3/2 |  |  |  |
| bfcl | qwen2.5 | easytool | -0.042 | 8.0% | 5/30 |  |  |  |
| bfcl | qwen2.5 | vgc_kind_b | -0.012 | 18.5% | 4/11 |  |  |  |
| bfcl | qwen2.5 | vgc_text@0.8 | -0.015 | 20.9% | 8/17 |  |  |  |
| bfcl | qwen2.5 | vgc@0.8 | -0.032 | 21.5% | 8/27 |  |  |  |
| bfcl | qwen2.5 | vgc@0.5 | -0.063 | 31.1% | 12/50 |  |  |  |
| bfcl | qwen2.5 | no_desc | -0.123 | 38.4% | 9/83 |  |  |  |
| bfcl | llama3.1 | vgc_ll@0.8 | -0.045 | 13.0% | 10/37 | 0.0001 | -0.063 | +0.018 |
| bfcl | llama3.1 | vgc_ll@0.5 | -0.117 | 17.4% | 15/85 | 0.0 | -0.127 | +0.010 |
| bfcl | llama3.1 | vgc_lld@0.8 | -0.055 | 24.0% | 12/45 | 0.0 |  |  |
| bfcl | llama3.1 | vgc_lld@0.5 | -0.132 | 35.3% | 17/96 | 0.0 |  |  |
| bfcl | llama3.1 | llmlingua2@0.25 | -0.153 | 19.1% | 11/103 |  |  |  |
| bfcl | llama3.1 | llmlingua2@0.5 | -0.065 | 13.2% | 13/52 |  |  |  |
| bfcl | llama3.1 | llmlingua2@0.75 | -0.015 | 7.3% | 6/15 |  |  |  |
| bfcl | llama3.1 | llmlingua2@0.9 | -0.013 | 3.3% | 4/12 |  |  |  |
| bfcl | llama3.1 | easytool | -0.037 | 1.5% | 11/33 |  |  |  |
| bfcl | llama3.1 | vgc_kind_b | -0.012 | 16.4% | 14/21 |  |  |  |
| bfcl | llama3.1 | vgc_text@0.8 | -0.025 | 18.6% | 13/28 |  |  |  |
| bfcl | llama3.1 | vgc@0.8 | -0.043 | 19.6% | 13/39 |  |  |  |
| bfcl | llama3.1 | vgc@0.5 | -0.063 | 30.4% | 16/54 |  |  |  |
| bfcl | llama3.1 | no_desc | -0.178 | 38.4% | 15/122 |  |  |  |
| rotbench | qwen2.5 | vgc_ll@0.8 | -0.017 | 16.2% | 6/9 | 0.8004 | -0.024 | +0.007 |
| rotbench | qwen2.5 | vgc_ll@0.5 | -0.051 | 28.4% | 6/15 | 0.3136 | -0.053 | +0.001 |
| rotbench | qwen2.5 | vgc_lld@0.8 | -0.029 | 25.4% | 4/9 | 0.8004 | -0.043 | +0.014 |
| rotbench | qwen2.5 | vgc_lld@0.5 | -0.034 | 47.9% | 8/14 | 0.8004 |  |  |
| rotbench | qwen2.5 | llmlingua2@0.25 | -0.074 | 34.7% | 6/19 |  |  |  |
| rotbench | qwen2.5 | llmlingua2@0.5 | -0.034 | 22.9% | 4/10 |  |  |  |
| rotbench | qwen2.5 | llmlingua2@0.75 | -0.017 | 11.5% | 3/6 |  |  |  |
| rotbench | qwen2.5 | llmlingua2@0.9 | -0.017 | 5.2% | 1/4 |  |  |  |
| rotbench | qwen2.5 | easytool | -0.011 | 17.8% | 5/7 |  |  |  |
| rotbench | qwen2.5 | vgc_kind_b | -0.011 | 7.2% | 4/6 |  |  |  |
| rotbench | qwen2.5 | vgc_text@0.8 | -0.023 | 8.4% | 5/9 |  |  |  |
| rotbench | qwen2.5 | vgc@0.8 | -0.023 | 10.3% | 6/10 |  |  |  |
| rotbench | qwen2.5 | vgc@0.5 | -0.057 | 25.2% | 5/15 |  |  |  |
| rotbench | qwen2.5 | no_desc | -0.057 | 57.7% | 8/18 |  |  |  |
| rotbench | llama3.1 | vgc_ll@0.8 | -0.023 | 15.8% | 8/12 | 0.5034 | -0.042 | +0.019 |
| rotbench | llama3.1 | vgc_ll@0.5 | -0.069 | 28.1% | 6/18 | 0.0908 | -0.056 | -0.013 |
| rotbench | llama3.1 | vgc_lld@0.8 | -0.051 | 25.1% | 5/14 | 0.1908 | -0.050 | -0.001 |
| rotbench | llama3.1 | vgc_lld@0.5 | -0.057 | 46.5% | 9/19 | 0.1908 |  |  |
| rotbench | llama3.1 | llmlingua2@0.25 | -0.069 | 34.5% | 5/17 |  |  |  |
| rotbench | llama3.1 | llmlingua2@0.5 | -0.046 | 23.0% | 7/15 |  |  |  |
| rotbench | llama3.1 | llmlingua2@0.75 | -0.040 | 11.6% | 4/11 |  |  |  |
| rotbench | llama3.1 | llmlingua2@0.9 | -0.046 | 5.2% | 2/10 |  |  |  |
| rotbench | llama3.1 | easytool | -0.029 | 11.7% | 6/11 |  |  |  |
| rotbench | llama3.1 | vgc_kind_b | +0.000 | 8.9% | 7/7 |  |  |  |
| rotbench | llama3.1 | vgc_text@0.8 | -0.023 | 9.5% | 4/8 |  |  |  |
| rotbench | llama3.1 | vgc@0.8 | -0.034 | 10.2% | 2/8 |  |  |  |
| rotbench | llama3.1 | vgc@0.5 | -0.034 | 21.2% | 7/13 |  |  |  |
| rotbench | llama3.1 | no_desc | -0.074 | 57.4% | 6/19 |  |  |  |
