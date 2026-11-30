# Exp 38: knee of the accuracy-saving curve, and safe-to-skip order

| dataset | model | safe budget (≤1 pt, n.s.) | knee (marginal cost > 2 pts per 10%) | break (>3 pts) |
|---|---|---|---|---|
| bfcl | Llama 8B | 14.2% vgc_kind_b_short (-0.5) | 14.0% vgc_kind_b_fmt (-0.2) | 24.0% vgc_text_j70b@0.8 (-4.2) |
| bfcl | Llama 70B | 22.3% vgc_kind_d03 (+0.0) | 22.3% vgc_kind_d03 (0.0) | 30.8% vgc_text@0.5 (-4.5) |
| bfcl | Qwen 14B | 17.4% vgc_kind_b_short (+0.0) | 17.1% vgc_kind_b_fmt (0.2) | 23.7% vgc_text@0.8 (-3.2) |
| bfcl | Qwen 32B | 17.3% vgc_kind_b_short (-0.3) | 11.4% drop_description (0.3) | 31.5% vgc_keepstruct@0.5 (-5.0) |
| bfcl | Qwen 7B | 15.7% vgc_kind_b_short (+0.2) | 15.7% vgc_kind_b_short (0.2) | 21.5% vgc@0.7 (-3.2) |
| metatool | Llama 8B | 17.7% vgc_j70b@0.8 (+0.6) | 12.2% easytool (2.6) | 29.0% vgccee@0.29 (-3.8) |
| metatool | Llama 70B | 18.0% llmlingua2@0.75 (+0.0) | 18.0% llmlingua2@0.75 (0.0) | 45.0% llmlingua2@0.25 (-6.1) |
| metatool | Qwen 14B | 7.4% llmlingua2@0.9 (-0.3) | 18.2% easytool (-1.5) | 27.7% easytool_last@0.75 (-3.7) |
| metatool | Qwen 32B | 15.7% easytool (-0.9) | 45.0% llmlingua2@0.25 (-5.2) | 45.0% llmlingua2@0.25 (-5.2) |
| metatool | Qwen 7B | 33.7% vgc_ll@0.5 (-0.7) | 33.7% vgc_ll@0.5 (-0.7) | 45.0% llmlingua2@0.25 (-4.7) |
| rotbench | Llama 8B | 49.9% vgc_kind_b_rmopt (+5.7) | 49.9% vgc_kind_b_rmopt (5.7) | 57.4% no_desc (-7.4) |
| rotbench | Llama 70B | 48.0% vgc_kind_b_rmopt (+2.9) | 48.0% vgc_kind_b_rmopt (2.9) | 57.4% no_desc (-7.4) |
| rotbench | Qwen 14B | 57.7% no_desc (-0.6) | 47.1% vgc_kind_b_rmopt (6.9) | %  () |
| rotbench | Qwen 32B | 57.7% no_desc (+5.7) | 48.2% vgc_kind_b_rmopt (8.6) | %  () |
| rotbench | Qwen 7B | 48.3% vgc_kind_b_rmopt (+11.4) | 48.3% vgc_kind_b_rmopt (11.4) | 57.7% no_desc (-5.7) |
| rotbench_noisy | Llama 8B | 47.4% vgc_kind_b_rmopt (+6.1) | 47.4% vgc_kind_b_rmopt (6.1) | 56.8% no_desc (-5.3) |
| rotbench_noisy | Llama 70B | 46.5% vgc_kind_b_rmopt (+5.8) | 46.5% vgc_kind_b_rmopt (5.8) | 56.8% no_desc (-5.0) |
| rotbench_noisy | Qwen 14B | 45.6% vgc_kind_b_rmopt (+7.7) | 45.6% vgc_kind_b_rmopt (7.7) | 57.1% no_desc (-5.5) |
| rotbench_noisy | Qwen 32B | 46.6% vgc_kind_b_rmopt (+7.6) | 46.6% vgc_kind_b_rmopt (7.6) | 57.1% no_desc (-5.7) |
| rotbench_noisy | Qwen 7B | 46.6% vgc_kind_b_rmopt (+7.4) | 46.6% vgc_kind_b_rmopt (7.4) | 57.1% no_desc (-6.7) |

## Points lost per 10% of schema tokens saved, by kind (mean over models; lower = safer to skip)

- bfcl: description +0.00 (saves 11.4%, +0.0 pts); param_description +4.44 (saves 27.1%, -12.0 pts); optional_property +7.68 (saves 11.8%, -9.0 pts); enum +12.75 (saves 2.4%, -3.1 pts); default +14.29 (saves 0.7%, -1.0 pts)
- rotbench: optional_property -0.36 (saves 28.2%, +1.0 pts); param_description +0.16 (saves 43.5%, -0.7 pts); description +2.39 (saves 13.9%, -3.3 pts)
- rotbench_noisy: optional_property -0.50 (saves 27.5%, +1.4 pts); param_description +0.55 (saves 43.2%, -2.4 pts); description +1.68 (saves 13.6%, -2.3 pts)
