# Baseline results

Main metric per dataset (change against no compression) and the share of schema tokens saved. MetaTool: selection accuracy; BFCL: argument (AST) accuracy; RoTBench: content filling (CF).

| model | condition | metatool | metatool_saved | bfcl | bfcl_saved | rotbench | rotbench_saved | rotbench_noisy | rotbench_noisy_saved |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | none | 0.564 (+0.000) | 0% | 0.895 (+0.000) | 0% | 0.223 (+0.000) | 0% | 0.140 (+0.000) | 0% |
| llama3.1_8b-instruct-q8_0 | first@0.75 | 0.545 (-0.019) | 14% | 0.825 (-0.070) | 5% | 0.177 (-0.046) | 10% | 0.118 (-0.023) | 10% |
| llama3.1_8b-instruct-q8_0 | first@0.5 | 0.496 (-0.068) | 29% | 0.783 (-0.112) | 11% | 0.177 (-0.046) | 21% | 0.114 (-0.026) | 21% |
| llama3.1_8b-instruct-q8_0 | first@0.25 | 0.414 (-0.150) | 43% | 0.753 (-0.142) | 18% | 0.154 (-0.069) | 32% | 0.122 (-0.019) | 32% |
| llama3.1_8b-instruct-q8_0 | last@0.75 | 0.550 (-0.014) | 14% | 0.888 (-0.007) | 7% | 0.200 (-0.023) | 11% | 0.125 (-0.016) | 11% |
| llama3.1_8b-instruct-q8_0 | last@0.5 | 0.505 (-0.059) | 29% | 0.878 (-0.017) | 13% | 0.177 (-0.046) | 23% | 0.115 (-0.025) | 22% |
| llama3.1_8b-instruct-q8_0 | last@0.25 | 0.464 (-0.100) | 43% | 0.808 (-0.087) | 20% | 0.160 (-0.063) | 34% | 0.104 (-0.036) | 33% |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.75 | 0.546 (-0.018) | 18% | 0.880 (-0.015) | 7% | 0.183 (-0.040) | 12% | 0.136 (-0.005) | 11% |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.5 | 0.516 (-0.048) | 32% | 0.830 (-0.065) | 13% | 0.177 (-0.046) | 23% | 0.124 (-0.016) | 23% |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.25 | 0.497 (-0.067) | 45% | 0.742 (-0.153) | 19% | 0.154 (-0.069) | 35% | 0.107 (-0.033) | 34% |
| llama3.1_8b-instruct-q8_0 | no_desc | 0.344 (-0.220) | 74% | 0.717 (-0.178) | 38% | 0.149 (-0.074) | 57% | 0.087 (-0.053) | 57% |
| llama3.1_8b-instruct-q8_0 | vgc@0.95 | 0.573 (+0.009) | 2% | 0.873 (-0.022) | 15% | 0.189 (-0.034) | 8% | 0.148 (+0.007) | 7% |
| llama3.1_8b-instruct-q8_0 | vgc@0.9 | 0.573 (+0.009) | 2% | 0.873 (-0.022) | 15% | 0.189 (-0.034) | 8% | 0.144 (+0.004) | 7% |
| llama3.1_8b-instruct-q8_0 | vgc@0.8 | 0.563 (-0.001) | 5% | 0.852 (-0.043) | 20% | 0.189 (-0.034) | 10% | 0.144 (+0.004) | 8% |
| llama3.1_8b-instruct-q8_0 | vgc@0.7 | 0.563 (-0.001) | 5% | 0.852 (-0.043) | 20% | 0.189 (-0.034) | 10% | 0.144 (+0.004) | 8% |
| llama3.1_8b-instruct-q8_0 | vgc@0.5 | 0.477 (-0.087) | 31% | 0.832 (-0.063) | 30% | 0.189 (-0.034) | 21% | 0.126 (-0.015) | 19% |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.95 |  |  | 0.885 (-0.010) | 14% | 0.200 (-0.023) | 8% | 0.141 (+0.001) | 6% |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.9 |  |  | 0.885 (-0.010) | 14% | 0.200 (-0.023) | 8% | 0.141 (+0.001) | 6% |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.8 |  |  | 0.870 (-0.025) | 19% | 0.200 (-0.023) | 10% | 0.148 (+0.007) | 8% |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.7 |  |  | 0.868 (-0.027) | 19% | 0.200 (-0.023) | 10% | 0.144 (+0.004) | 8% |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.5 |  |  | 0.850 (-0.045) | 29% | 0.189 (-0.034) | 20% | 0.121 (-0.020) | 19% |
| llama3.1_8b-instruct-q8_0 | drop_description |  |  | 0.890 (-0.005) | 11% | 0.177 (-0.046) | 14% | 0.116 (-0.024) | 14% |
| llama3.1_8b-instruct-q8_0 | drop_param_description |  |  | 0.723 (-0.172) | 27% | 0.200 (-0.023) | 43% | 0.127 (-0.014) | 43% |
| llama3.1_8b-instruct-q8_0 | drop_optional_property |  |  | 0.753 (-0.142) | 12% | 0.206 (-0.017) | 28% | 0.135 (-0.006) | 27% |
| llama3.1_8b-instruct-q8_0 | drop_enum |  |  | 0.868 (-0.027) | 2% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | drop_default |  |  | 0.887 (-0.008) | 1% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | bm25top10 | 0.531 (-0.033) | 95% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | bm25top10_vgc_text@0.8 | 0.525 (-0.039) | 95% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | bm25top5 | 0.492 (-0.072) | 97% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | bm25top5_vgc_text@0.8 | 0.490 (-0.074) | 98% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | dense10 | 0.648 (+0.084) | 95% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | dense10_vgc@0.5 | 0.558 (-0.006) | 96% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | dense10_vgc_text@0.8 | 0.636 (+0.072) | 95% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | dense5 | 0.634 (+0.070) | 98% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | dense5_vgc_text@0.8 | 0.621 (+0.057) | 98% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | easytool | 0.590 (+0.026) | 12% | 0.858 (-0.037) | 1% | 0.194 (-0.029) | 12% |  |  |
| llama3.1_8b-instruct-q8_0 | inverse@0.5 | 0.461 (-0.103) | 31% | 0.695 (-0.200) | 30% | 0.166 (-0.057) | 21% | 0.107 (-0.033) | 19% |
| llama3.1_8b-instruct-q8_0 | inverse@0.8 | 0.556 (-0.008) | 5% | 0.750 (-0.145) | 20% | 0.211 (-0.011) | 10% | 0.131 (-0.009) | 8% |
| llama3.1_8b-instruct-q8_0 | inverse@0.95 | 0.563 (-0.001) | 2% | 0.767 (-0.128) | 15% | 0.211 (-0.011) | 8% | 0.129 (-0.011) | 7% |
| llama3.1_8b-instruct-q8_0 | opaque_none | 0.503 (-0.061) | 0% | 0.893 (-0.002) | 1% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_none | 0.475 (-0.089) | -0% | 0.892 (-0.003) | 1% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.5 | 0.223 (-0.341) | 32% | 0.747 (-0.148) | 31% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.8 | 0.440 (-0.124) | 5% | 0.817 (-0.078) | 20% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.95 | 0.457 (-0.107) | 2% | 0.847 (-0.048) | 15% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.5 | 0.242 (-0.322) | 32% | 0.750 (-0.145) | 31% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.8 | 0.448 (-0.116) | 6% | 0.818 (-0.077) | 20% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.95 | 0.484 (-0.080) | 2% | 0.852 (-0.043) | 15% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | random@0.5_s0 | 0.468 (-0.096) | 32% | 0.762 (-0.133) | 30% | 0.211 (-0.011) | 21% | 0.120 (-0.020) | 19% |
| llama3.1_8b-instruct-q8_0 | random@0.5_s1 | 0.467 (-0.097) | 32% | 0.735 (-0.160) | 30% | 0.200 (-0.023) | 21% | 0.131 (-0.010) | 19% |
| llama3.1_8b-instruct-q8_0 | random@0.5_s2 | 0.470 (-0.094) | 31% | 0.743 (-0.152) | 30% | 0.194 (-0.029) | 21% | 0.130 (-0.011) | 19% |
| llama3.1_8b-instruct-q8_0 | random@0.8_s0 | 0.562 (-0.002) | 5% | 0.802 (-0.093) | 20% | 0.206 (-0.017) | 10% | 0.134 (-0.007) | 8% |
| llama3.1_8b-instruct-q8_0 | random@0.8_s1 | 0.575 (+0.011) | 5% | 0.798 (-0.097) | 19% | 0.194 (-0.029) | 10% | 0.136 (-0.004) | 8% |
| llama3.1_8b-instruct-q8_0 | random@0.8_s2 | 0.561 (-0.003) | 5% | 0.807 (-0.088) | 20% | 0.200 (-0.023) | 10% | 0.136 (-0.004) | 8% |
| llama3.1_8b-instruct-q8_0 | random@0.95_s0 | 0.578 (+0.014) | 2% | 0.825 (-0.070) | 15% | 0.229 (+0.006) | 8% | 0.140 (-0.001) | 7% |
| llama3.1_8b-instruct-q8_0 | random@0.95_s1 | 0.580 (+0.016) | 2% | 0.813 (-0.082) | 15% | 0.200 (-0.023) | 8% | 0.132 (-0.008) | 7% |
| llama3.1_8b-instruct-q8_0 | random@0.95_s2 | 0.576 (+0.012) | 2% | 0.842 (-0.053) | 15% | 0.211 (-0.011) | 8% | 0.137 (-0.003) | 7% |
| llama3.1_8b-instruct-q8_0 | selective_context@0.25 | 0.442 (-0.122) | 42% | 0.797 (-0.098) | 18% | 0.177 (-0.046) | 30% |  |  |
| llama3.1_8b-instruct-q8_0 | selective_context@0.5 | 0.500 (-0.064) | 28% | 0.845 (-0.050) | 12% | 0.137 (-0.086) | 21% |  |  |
| llama3.1_8b-instruct-q8_0 | selective_context@0.75 | 0.542 (-0.022) | 14% | 0.875 (-0.020) | 6% | 0.183 (-0.040) | 11% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_contrast@0.5 | 0.536 (-0.028) | 17% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_contrast@0.8 | 0.578 (+0.014) | 3% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_contrast@0.95 | 0.560 (-0.004) | 1% |  |  |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.5 | 0.472 (-0.092) | 41% | 0.837 (-0.058) | 31% | 0.189 (-0.034) | 22% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.8 | 0.570 (+0.006) | 18% | 0.833 (-0.062) | 25% | 0.171 (-0.051) | 16% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.95 | 0.563 (-0.001) | 0% | 0.873 (-0.022) | 10% | 0.229 (+0.006) | 5% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.5 | 0.484 (-0.080) | 29% | 0.828 (-0.067) | 29% | 0.189 (-0.034) | 20% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.7 | 0.549 (-0.015) | 9% | 0.857 (-0.038) | 21% | 0.200 (-0.023) | 10% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.8 | 0.554 (-0.010) | 5% | 0.865 (-0.030) | 18% | 0.200 (-0.023) | 8% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.9 | 0.583 (+0.019) | 2% | 0.877 (-0.018) | 15% | 0.211 (-0.011) | 5% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.95 | 0.571 (+0.007) | 1% | 0.880 (-0.015) | 14% | 0.223 (+0.000) | 4% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_kind_a | 0.474 (-0.090) | 31% | 0.880 (-0.015) | 20% | 0.177 (-0.046) | 14% | 0.135 (-0.006) | 12% |
| llama3.1_8b-instruct-q8_0 | vgc_kind_b | 0.560 (-0.004) | 5% | 0.883 (-0.012) | 16% | 0.223 (+0.000) | 9% | 0.144 (+0.004) | 7% |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.5 | 0.476 (-0.088) | 41% | 0.847 (-0.048) | 30% | 0.200 (-0.023) | 21% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.8 | 0.571 (+0.007) | 18% | 0.853 (-0.042) | 24% | 0.166 (-0.057) | 16% |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.95 | 0.564 (+0.000) | 0% | 0.892 (-0.003) | 9% | 0.223 (+0.000) | 4% |  |  |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.5 | 0.449 (-0.115) | 41% | 0.838 (-0.057) | 31% | 0.171 (-0.051) | 25% | 0.120 (-0.020) | 23% |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.8 | 0.579 (+0.015) | 8% | 0.853 (-0.042) | 21% | 0.234 (+0.011) | 10% | 0.136 (-0.005) | 9% |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.95 | 0.564 (+0.000) | 1% | 0.865 (-0.030) | 15% | 0.211 (-0.011) | 8% | 0.143 (+0.002) | 6% |
| llama3.1_8b-instruct-q8_0 | vgc_keepstruct@0.5 |  |  | 0.845 (-0.050) | 30% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | vgc_keepstruct@0.8 |  |  | 0.867 (-0.028) | 19% |  |  |  |  |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.5 |  |  | 0.842 (-0.053) | 31% | 0.160 (-0.063) | 23% | 0.125 (-0.016) | 22% |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.8 |  |  | 0.863 (-0.032) | 21% | 0.217 (-0.006) | 8% | 0.140 (+0.000) | 7% |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.95 |  |  | 0.872 (-0.023) | 14% | 0.223 (+0.000) | 6% | 0.140 (+0.000) | 5% |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.5 |  |  |  |  | 0.189 (-0.034) | 19% | 0.135 (-0.006) | 18% |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.8 |  |  |  |  | 0.217 (-0.006) | 9% | 0.144 (+0.003) | 8% |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.95 |  |  |  |  | 0.194 (-0.029) | 8% | 0.141 (+0.001) | 6% |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.5 |  |  |  |  | 0.194 (-0.029) | 19% | 0.128 (-0.012) | 17% |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.8 |  |  |  |  | 0.229 (+0.006) | 9% | 0.140 (-0.001) | 7% |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.95 |  |  |  |  | 0.206 (-0.017) | 7% | 0.144 (+0.003) | 6% |
| llama3.3_70b-instruct-q4_K_M | none | 0.675 (+0.000) | 0% | 0.952 (+0.000) | 0% | 0.269 (+0.000) | 0% |  |  |
| llama3.3_70b-instruct-q4_K_M | first@0.75 | 0.655 (-0.020) | 14% | 0.902 (-0.050) | 5% | 0.234 (-0.034) | 10% |  |  |
| llama3.3_70b-instruct-q4_K_M | first@0.5 | 0.626 (-0.049) | 29% | 0.888 (-0.063) | 11% | 0.211 (-0.057) | 21% |  |  |
| llama3.3_70b-instruct-q4_K_M | first@0.25 | 0.579 (-0.096) | 43% | 0.842 (-0.110) | 18% | 0.200 (-0.069) | 32% |  |  |
| llama3.3_70b-instruct-q4_K_M | last@0.75 | 0.657 (-0.018) | 14% | 0.937 (-0.015) | 7% | 0.251 (-0.017) | 11% |  |  |
| llama3.3_70b-instruct-q4_K_M | last@0.5 | 0.624 (-0.051) | 29% | 0.932 (-0.020) | 13% | 0.257 (-0.011) | 23% |  |  |
| llama3.3_70b-instruct-q4_K_M | last@0.25 | 0.576 (-0.099) | 43% | 0.885 (-0.067) | 20% | 0.206 (-0.063) | 34% |  |  |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.75 | 0.675 (+0.000) | 18% | 0.957 (+0.005) | 7% | 0.246 (-0.023) | 12% |  |  |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.5 | 0.661 (-0.014) | 32% | 0.918 (-0.033) | 13% | 0.234 (-0.034) | 23% |  |  |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.25 | 0.614 (-0.061) | 45% | 0.848 (-0.103) | 19% | 0.189 (-0.080) | 35% |  |  |
| llama3.3_70b-instruct-q4_K_M | no_desc | 0.478 (-0.197) | 74% | 0.852 (-0.100) | 38% | 0.194 (-0.074) | 57% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc@0.95 | 0.672 (-0.003) | 3% | 0.913 (-0.038) | 17% | 0.217 (-0.051) | 8% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc@0.9 | 0.674 (-0.001) | 3% | 0.913 (-0.038) | 17% | 0.211 (-0.057) | 8% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc@0.8 | 0.659 (-0.016) | 8% | 0.895 (-0.057) | 22% | 0.200 (-0.069) | 11% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc@0.7 | 0.658 (-0.017) | 8% | 0.895 (-0.057) | 22% | 0.194 (-0.074) | 10% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc@0.5 | 0.550 (-0.125) | 38% | 0.868 (-0.083) | 32% | 0.223 (-0.046) | 25% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.95 | 0.668 (-0.007) | 3% | 0.950 (-0.002) | 15% | 0.229 (-0.040) | 6% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.9 | 0.672 (-0.003) | 3% | 0.945 (-0.007) | 16% | 0.217 (-0.051) | 6% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.8 | 0.661 (-0.014) | 8% | 0.938 (-0.013) | 21% | 0.211 (-0.057) | 9% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.7 | 0.660 (-0.015) | 8% | 0.937 (-0.015) | 21% | 0.223 (-0.046) | 9% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.5 | 0.552 (-0.123) | 38% | 0.907 (-0.045) | 31% | 0.217 (-0.051) | 23% |  |  |
| llama3.3_70b-instruct-q4_K_M | inverse@0.95 | 0.677 (+0.002) | 3% |  |  |  |  |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s0 | 0.558 (-0.117) | 37% | 0.828 (-0.123) | 32% | 0.189 (-0.080) | 25% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s1 | 0.542 (-0.133) | 38% | 0.812 (-0.140) | 32% | 0.234 (-0.034) | 25% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s2 | 0.543 (-0.132) | 37% | 0.820 (-0.132) | 32% | 0.229 (-0.040) | 25% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s0 | 0.668 (-0.007) | 8% | 0.848 (-0.103) | 22% | 0.189 (-0.080) | 10% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s1 | 0.664 (-0.011) | 8% | 0.850 (-0.102) | 22% | 0.206 (-0.063) | 10% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s2 | 0.651 (-0.024) | 8% | 0.865 (-0.087) | 22% | 0.229 (-0.040) | 10% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s0 | 0.667 (-0.008) | 3% | 0.875 (-0.077) | 17% | 0.217 (-0.051) | 8% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s1 | 0.669 (-0.006) | 3% | 0.877 (-0.075) | 17% | 0.229 (-0.040) | 8% |  |  |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s2 | 0.668 (-0.007) | 3% | 0.890 (-0.062) | 17% | 0.234 (-0.034) | 8% |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_keepstruct@0.5 |  |  | 0.900 (-0.052) | 31% |  |  |  |  |
| llama3.3_70b-instruct-q4_K_M | vgc_keepstruct@0.8 |  |  | 0.937 (-0.015) | 21% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | none | 0.698 (+0.000) | 0% | 0.963 (+0.000) | 0% | 0.360 (+0.000) | 0% | 0.242 (+0.000) | 0% |
| qwen2.5_14b-instruct-q8_0 | first@0.75 | 0.653 (-0.045) | 14% | 0.917 (-0.047) | 5% | 0.291 (-0.069) | 10% | 0.217 (-0.024) | 10% |
| qwen2.5_14b-instruct-q8_0 | first@0.5 | 0.620 (-0.078) | 29% | 0.883 (-0.080) | 11% | 0.320 (-0.040) | 21% | 0.211 (-0.030) | 21% |
| qwen2.5_14b-instruct-q8_0 | first@0.25 | 0.581 (-0.117) | 43% | 0.847 (-0.117) | 18% | 0.331 (-0.029) | 32% | 0.206 (-0.036) | 32% |
| qwen2.5_14b-instruct-q8_0 | last@0.75 | 0.671 (-0.027) | 14% | 0.962 (-0.002) | 7% | 0.343 (-0.017) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | last@0.5 | 0.627 (-0.071) | 29% | 0.960 (-0.003) | 13% | 0.326 (-0.034) | 23% |  |  |
| qwen2.5_14b-instruct-q8_0 | last@0.25 | 0.565 (-0.133) | 43% | 0.885 (-0.078) | 20% | 0.314 (-0.046) | 34% |  |  |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.75 | 0.681 (-0.017) | 18% | 0.973 (+0.010) | 7% | 0.349 (-0.011) | 12% |  |  |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.5 | 0.648 (-0.050) | 32% | 0.942 (-0.022) | 13% | 0.309 (-0.051) | 23% |  |  |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.25 | 0.611 (-0.087) | 45% | 0.843 (-0.120) | 19% | 0.320 (-0.040) | 35% |  |  |
| qwen2.5_14b-instruct-q8_0 | no_desc | 0.503 (-0.195) | 74% | 0.852 (-0.112) | 38% | 0.354 (-0.006) | 58% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc@0.95 | 0.676 (-0.022) | 2% | 0.890 (-0.073) | 17% | 0.354 (-0.006) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc@0.9 | 0.680 (-0.018) | 2% | 0.890 (-0.073) | 18% | 0.360 (+0.000) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc@0.8 | 0.675 (-0.023) | 11% | 0.877 (-0.087) | 25% | 0.314 (-0.046) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc@0.7 | 0.680 (-0.018) | 11% | 0.878 (-0.085) | 25% | 0.326 (-0.034) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc@0.5 | 0.580 (-0.118) | 44% | 0.853 (-0.110) | 32% | 0.320 (-0.040) | 26% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.95 | 0.686 (-0.012) | 2% | 0.940 (-0.023) | 16% | 0.349 (-0.011) | 4% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.9 | 0.681 (-0.017) | 2% | 0.943 (-0.020) | 16% | 0.354 (-0.006) | 4% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.8 | 0.674 (-0.024) | 11% | 0.932 (-0.032) | 24% | 0.354 (-0.006) | 9% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.7 | 0.681 (-0.017) | 11% | 0.930 (-0.033) | 24% | 0.354 (-0.006) | 9% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.5 | 0.579 (-0.119) | 44% | 0.918 (-0.045) | 31% | 0.309 (-0.051) | 23% |  |  |
| qwen2.5_14b-instruct-q8_0 | drop_description |  |  | 0.963 (+0.000) | 11% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | drop_param_description |  |  | 0.842 (-0.122) | 27% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | drop_optional_property |  |  | 0.872 (-0.092) | 12% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | drop_enum |  |  | 0.930 (-0.033) | 2% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | drop_default |  |  | 0.953 (-0.010) | 1% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | inverse@0.5 | 0.583 (-0.115) | 44% |  |  |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | inverse@0.8 | 0.672 (-0.026) | 11% | 0.837 (-0.127) | 25% | 0.337 (-0.023) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | inverse@0.95 | 0.684 (-0.014) | 2% | 0.863 (-0.100) | 17% | 0.331 (-0.029) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s0 | 0.586 (-0.112) | 44% | 0.818 (-0.145) | 32% | 0.337 (-0.023) | 26% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s1 | 0.580 (-0.118) | 44% | 0.807 (-0.157) | 32% | 0.309 (-0.051) | 26% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s2 | 0.576 (-0.122) | 44% | 0.818 (-0.145) | 32% | 0.314 (-0.046) | 26% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s0 | 0.678 (-0.020) | 11% | 0.860 (-0.103) | 25% | 0.314 (-0.046) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s1 | 0.668 (-0.030) | 11% | 0.852 (-0.112) | 25% | 0.354 (-0.006) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s2 | 0.668 (-0.030) | 11% | 0.842 (-0.122) | 24% | 0.349 (-0.011) | 11% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s0 | 0.680 (-0.018) | 2% | 0.887 (-0.077) | 17% | 0.337 (-0.023) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s1 | 0.682 (-0.016) | 2% | 0.875 (-0.088) | 17% | 0.354 (-0.006) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s2 | 0.683 (-0.015) | 2% | 0.892 (-0.072) | 17% | 0.377 (+0.017) | 6% |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_keepstruct@0.5 |  |  | 0.918 (-0.045) | 31% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_keepstruct@0.8 |  |  | 0.930 (-0.033) | 24% |  |  |  |  |
| qwen2.5_14b-instruct-q8_0 | vgc_kind_b |  |  | 0.945 (-0.018) | 21% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | none | 0.679 (+0.000) | 0% | 0.973 (+0.000) | 0% | 0.337 (+0.000) | 0% |  |  |
| qwen2.5_32b-instruct-q8_0 | first@0.75 | 0.648 (-0.031) | 14% | 0.935 (-0.038) | 5% | 0.389 (+0.051) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | first@0.5 | 0.618 (-0.061) | 29% | 0.915 (-0.058) | 11% | 0.377 (+0.040) | 21% |  |  |
| qwen2.5_32b-instruct-q8_0 | first@0.25 | 0.581 (-0.098) | 43% | 0.895 (-0.078) | 18% | 0.366 (+0.029) | 32% |  |  |
| qwen2.5_32b-instruct-q8_0 | last@0.75 | 0.661 (-0.018) | 14% | 0.967 (-0.007) | 7% | 0.377 (+0.040) | 11% |  |  |
| qwen2.5_32b-instruct-q8_0 | last@0.5 | 0.636 (-0.043) | 29% | 0.953 (-0.020) | 13% | 0.400 (+0.063) | 23% |  |  |
| qwen2.5_32b-instruct-q8_0 | last@0.25 | 0.577 (-0.102) | 43% | 0.928 (-0.045) | 20% | 0.423 (+0.086) | 34% |  |  |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.75 | 0.668 (-0.011) | 18% | 0.977 (+0.003) | 7% | 0.400 (+0.063) | 12% |  |  |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.5 | 0.650 (-0.029) | 32% | 0.953 (-0.020) | 13% | 0.389 (+0.051) | 23% |  |  |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.25 | 0.627 (-0.052) | 45% | 0.887 (-0.087) | 19% | 0.366 (+0.029) | 35% |  |  |
| qwen2.5_32b-instruct-q8_0 | no_desc | 0.495 (-0.184) | 74% | 0.877 (-0.097) | 38% | 0.394 (+0.057) | 58% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc@0.95 | 0.679 (+0.000) | 2% | 0.910 (-0.063) | 18% | 0.343 (+0.006) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc@0.9 | 0.678 (-0.001) | 2% | 0.907 (-0.067) | 18% | 0.349 (+0.011) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc@0.8 | 0.662 (-0.017) | 14% | 0.888 (-0.085) | 25% | 0.366 (+0.029) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc@0.7 | 0.664 (-0.015) | 14% | 0.890 (-0.083) | 25% | 0.360 (+0.023) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc@0.5 | 0.558 (-0.121) | 44% | 0.868 (-0.105) | 33% | 0.349 (+0.011) | 26% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.95 | 0.678 (-0.001) | 2% | 0.963 (-0.010) | 16% | 0.343 (+0.006) | 5% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.9 | 0.680 (+0.001) | 2% | 0.963 (-0.010) | 17% | 0.343 (+0.006) | 5% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.8 | 0.663 (-0.016) | 14% | 0.945 (-0.028) | 24% | 0.360 (+0.023) | 9% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.7 | 0.662 (-0.017) | 14% | 0.945 (-0.028) | 24% | 0.354 (+0.017) | 9% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.5 | 0.562 (-0.117) | 44% | 0.923 (-0.050) | 31% | 0.354 (+0.017) | 24% |  |  |
| qwen2.5_32b-instruct-q8_0 | drop_description |  |  | 0.977 (+0.003) | 11% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | drop_param_description |  |  | 0.895 (-0.078) | 27% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | drop_optional_property |  |  | 0.927 (-0.047) | 12% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | drop_enum |  |  | 0.943 (-0.030) | 2% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | drop_default |  |  | 0.962 (-0.012) | 1% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | inverse@0.8 | 0.645 (-0.034) | 14% |  |  |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | inverse@0.95 | 0.684 (+0.005) | 2% | 0.910 (-0.063) | 18% | 0.360 (+0.023) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s0 | 0.565 (-0.114) | 44% | 0.860 (-0.113) | 32% | 0.320 (-0.017) | 26% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s1 | 0.569 (-0.110) | 44% | 0.860 (-0.113) | 33% | 0.360 (+0.023) | 26% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s2 | 0.565 (-0.114) | 44% | 0.855 (-0.118) | 32% | 0.366 (+0.029) | 26% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s0 | 0.659 (-0.020) | 14% | 0.883 (-0.090) | 25% | 0.331 (-0.006) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s1 | 0.649 (-0.030) | 14% | 0.887 (-0.087) | 25% | 0.377 (+0.040) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s2 | 0.671 (-0.008) | 14% | 0.872 (-0.102) | 25% | 0.331 (-0.006) | 10% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s0 | 0.677 (-0.002) | 2% | 0.917 (-0.057) | 18% | 0.354 (+0.017) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s1 | 0.683 (+0.004) | 2% | 0.907 (-0.067) | 18% | 0.331 (-0.006) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s2 | 0.679 (+0.000) | 2% | 0.910 (-0.063) | 18% | 0.354 (+0.017) | 6% |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_keepstruct@0.5 |  |  | 0.923 (-0.050) | 31% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_keepstruct@0.8 |  |  | 0.947 (-0.027) | 24% |  |  |  |  |
| qwen2.5_32b-instruct-q8_0 | vgc_kind_b |  |  | 0.963 (-0.010) | 21% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | none | 0.587 (+0.000) | 0% | 0.957 (+0.000) | 0% | 0.297 (+0.000) | 0% | 0.213 (+0.000) | 0% |
| qwen2.5_7b-instruct-q8_0 | first@0.75 | 0.590 (+0.003) | 14% | 0.897 (-0.060) | 5% | 0.303 (+0.006) | 10% | 0.186 (-0.027) | 10% |
| qwen2.5_7b-instruct-q8_0 | first@0.5 | 0.566 (-0.021) | 29% | 0.873 (-0.083) | 11% | 0.280 (-0.017) | 21% | 0.170 (-0.043) | 21% |
| qwen2.5_7b-instruct-q8_0 | first@0.25 | 0.517 (-0.070) | 43% | 0.822 (-0.135) | 18% | 0.257 (-0.040) | 32% | 0.162 (-0.051) | 32% |
| qwen2.5_7b-instruct-q8_0 | last@0.75 | 0.578 (-0.009) | 14% | 0.948 (-0.008) | 7% | 0.257 (-0.040) | 11% | 0.198 (-0.016) | 11% |
| qwen2.5_7b-instruct-q8_0 | last@0.5 | 0.555 (-0.032) | 29% | 0.943 (-0.013) | 13% | 0.286 (-0.011) | 23% | 0.189 (-0.024) | 22% |
| qwen2.5_7b-instruct-q8_0 | last@0.25 | 0.520 (-0.067) | 43% | 0.870 (-0.087) | 20% | 0.217 (-0.080) | 34% | 0.167 (-0.046) | 34% |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.75 | 0.588 (+0.001) | 18% | 0.960 (+0.003) | 7% | 0.280 (-0.017) | 12% | 0.203 (-0.010) | 11% |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.5 | 0.582 (-0.005) | 32% | 0.923 (-0.033) | 13% | 0.263 (-0.034) | 23% | 0.189 (-0.024) | 23% |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.25 | 0.540 (-0.047) | 45% | 0.807 (-0.150) | 19% | 0.223 (-0.074) | 35% | 0.166 (-0.047) | 34% |
| qwen2.5_7b-instruct-q8_0 | no_desc | 0.431 (-0.156) | 74% | 0.833 (-0.123) | 38% | 0.240 (-0.057) | 58% | 0.146 (-0.067) | 57% |
| qwen2.5_7b-instruct-q8_0 | vgc@0.95 | 0.581 (-0.006) | 1% | 0.925 (-0.032) | 15% | 0.274 (-0.023) | 8% | 0.208 (-0.005) | 7% |
| qwen2.5_7b-instruct-q8_0 | vgc@0.9 | 0.581 (-0.006) | 1% | 0.925 (-0.032) | 15% | 0.269 (-0.029) | 8% | 0.211 (-0.002) | 7% |
| qwen2.5_7b-instruct-q8_0 | vgc@0.8 | 0.554 (-0.033) | 8% | 0.925 (-0.032) | 21% | 0.274 (-0.023) | 10% | 0.207 (-0.007) | 9% |
| qwen2.5_7b-instruct-q8_0 | vgc@0.7 | 0.552 (-0.035) | 8% | 0.925 (-0.032) | 22% | 0.269 (-0.029) | 10% | 0.202 (-0.011) | 9% |
| qwen2.5_7b-instruct-q8_0 | vgc@0.5 | 0.486 (-0.101) | 41% | 0.893 (-0.063) | 31% | 0.240 (-0.057) | 25% | 0.185 (-0.028) | 24% |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.95 |  |  | 0.943 (-0.013) | 14% | 0.274 (-0.023) | 6% | 0.208 (-0.005) | 5% |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.9 |  |  | 0.943 (-0.013) | 14% | 0.274 (-0.023) | 6% | 0.211 (-0.002) | 5% |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.8 |  |  | 0.942 (-0.015) | 21% | 0.274 (-0.023) | 8% | 0.204 (-0.009) | 7% |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.7 |  |  | 0.942 (-0.015) | 21% | 0.280 (-0.017) | 8% | 0.209 (-0.004) | 7% |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.5 |  |  | 0.910 (-0.047) | 31% | 0.251 (-0.046) | 23% | 0.190 (-0.023) | 22% |
| qwen2.5_7b-instruct-q8_0 | drop_description |  |  | 0.957 (+0.000) | 11% | 0.263 (-0.034) | 14% | 0.184 (-0.029) | 14% |
| qwen2.5_7b-instruct-q8_0 | drop_param_description |  |  | 0.830 (-0.127) | 27% | 0.257 (-0.040) | 44% | 0.176 (-0.037) | 43% |
| qwen2.5_7b-instruct-q8_0 | drop_optional_property |  |  | 0.865 (-0.092) | 12% | 0.269 (-0.029) | 28% | 0.220 (+0.007) | 28% |
| qwen2.5_7b-instruct-q8_0 | drop_enum |  |  | 0.923 (-0.033) | 2% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | drop_default |  |  | 0.947 (-0.010) | 1% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | bm25top10 | 0.529 (-0.058) | 95% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | bm25top10_vgc_text@0.8 | 0.524 (-0.063) | 95% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | bm25top5 | 0.494 (-0.093) | 97% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | bm25top5_vgc_text@0.8 | 0.494 (-0.093) | 98% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | dense10 | 0.664 (+0.077) | 95% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | dense10_vgc@0.5 | 0.549 (-0.038) | 97% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | dense10_vgc_text@0.8 | 0.658 (+0.071) | 95% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | dense5 | 0.638 (+0.051) | 98% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | dense5_vgc_text@0.8 | 0.631 (+0.044) | 98% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | easytool | 0.594 (+0.007) | 18% | 0.915 (-0.042) | 8% | 0.286 (-0.011) | 18% |  |  |
| qwen2.5_7b-instruct-q8_0 | inverse@0.5 | 0.484 (-0.103) | 41% | 0.785 (-0.172) | 31% | 0.274 (-0.023) | 25% | 0.179 (-0.034) | 23% |
| qwen2.5_7b-instruct-q8_0 | inverse@0.8 | 0.538 (-0.049) | 8% | 0.827 (-0.130) | 21% | 0.314 (+0.017) | 10% | 0.210 (-0.003) | 9% |
| qwen2.5_7b-instruct-q8_0 | inverse@0.95 | 0.568 (-0.019) | 1% | 0.848 (-0.108) | 15% | 0.303 (+0.006) | 8% | 0.205 (-0.008) | 7% |
| qwen2.5_7b-instruct-q8_0 | opaque_none | 0.366 (-0.221) | -4% | 0.950 (-0.007) | 1% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_none | 0.321 (-0.266) | -6% | 0.948 (-0.008) | 1% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.5 | 0.199 (-0.388) | 37% | 0.830 (-0.127) | 32% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.8 | 0.289 (-0.298) | 3% | 0.888 (-0.068) | 22% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.95 | 0.331 (-0.256) | -4% | 0.898 (-0.058) | 16% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.5 | 0.211 (-0.376) | 37% | 0.830 (-0.127) | 32% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.8 | 0.337 (-0.250) | 4% | 0.885 (-0.072) | 22% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.95 | 0.387 (-0.200) | -3% | 0.895 (-0.062) | 16% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s0 | 0.478 (-0.109) | 41% | 0.823 (-0.133) | 31% | 0.269 (-0.029) | 25% | 0.187 (-0.026) | 23% |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s1 | 0.493 (-0.094) | 41% | 0.822 (-0.135) | 31% | 0.280 (-0.017) | 25% | 0.186 (-0.027) | 23% |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s2 | 0.482 (-0.105) | 41% | 0.830 (-0.127) | 31% | 0.257 (-0.040) | 25% | 0.189 (-0.024) | 23% |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s0 | 0.558 (-0.029) | 8% | 0.868 (-0.088) | 22% | 0.286 (-0.011) | 10% | 0.191 (-0.022) | 9% |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s1 | 0.554 (-0.033) | 8% | 0.868 (-0.088) | 21% | 0.291 (-0.006) | 10% | 0.199 (-0.014) | 9% |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s2 | 0.548 (-0.039) | 8% | 0.877 (-0.080) | 21% | 0.269 (-0.029) | 10% | 0.193 (-0.020) | 9% |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s0 | 0.583 (-0.004) | 1% | 0.882 (-0.075) | 15% | 0.291 (-0.006) | 8% | 0.211 (-0.002) | 6% |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s1 | 0.579 (-0.008) | 1% | 0.875 (-0.082) | 15% | 0.309 (+0.011) | 8% | 0.202 (-0.011) | 6% |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s2 | 0.580 (-0.007) | 1% | 0.898 (-0.058) | 15% | 0.303 (+0.006) | 8% | 0.203 (-0.010) | 7% |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.25 | 0.515 (-0.072) | 42% | 0.865 (-0.092) | 18% | 0.229 (-0.069) | 30% |  |  |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.5 | 0.568 (-0.019) | 28% | 0.903 (-0.053) | 12% | 0.251 (-0.046) | 21% |  |  |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.75 | 0.592 (+0.005) | 14% | 0.937 (-0.020) | 6% | 0.291 (-0.006) | 11% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_contrast@0.5 | 0.542 (-0.045) | 21% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_contrast@0.8 | 0.563 (-0.024) | 4% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_contrast@0.95 | 0.581 (-0.006) | 1% |  |  |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.5 | 0.492 (-0.095) | 45% | 0.893 (-0.063) | 32% | 0.263 (-0.034) | 25% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.8 | 0.532 (-0.055) | 26% | 0.908 (-0.048) | 28% | 0.257 (-0.040) | 18% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.95 | 0.595 (+0.008) | 0% | 0.933 (-0.023) | 10% | 0.286 (-0.011) | 5% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.5 | 0.503 (-0.084) | 36% | 0.902 (-0.055) | 30% | 0.263 (-0.034) | 24% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.7 | 0.537 (-0.050) | 12% | 0.923 (-0.033) | 23% | 0.297 (+0.000) | 11% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.8 | 0.563 (-0.024) | 5% | 0.922 (-0.035) | 19% | 0.280 (-0.017) | 10% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.9 | 0.575 (-0.012) | 3% | 0.928 (-0.028) | 15% | 0.280 (-0.017) | 7% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.95 | 0.577 (-0.010) | 1% | 0.923 (-0.033) | 13% | 0.269 (-0.029) | 6% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_a | 0.481 (-0.106) | 41% | 0.945 (-0.012) | 21% | 0.280 (-0.017) | 16% | 0.191 (-0.022) | 14% |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_b | 0.550 (-0.037) | 8% | 0.945 (-0.012) | 18% | 0.286 (-0.011) | 7% | 0.207 (-0.006) | 6% |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.5 | 0.494 (-0.093) | 45% | 0.913 (-0.043) | 31% | 0.257 (-0.040) | 23% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.8 | 0.527 (-0.060) | 26% | 0.920 (-0.037) | 27% | 0.251 (-0.046) | 16% |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.95 | 0.594 (+0.007) | 0% | 0.950 (-0.007) | 9% | 0.286 (-0.011) | 3% |  |  |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.5 | 0.494 (-0.093) | 31% | 0.867 (-0.090) | 30% | 0.269 (-0.029) | 21% | 0.186 (-0.027) | 19% |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.8 | 0.558 (-0.029) | 5% | 0.902 (-0.055) | 20% | 0.274 (-0.023) | 10% | 0.201 (-0.012) | 8% |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.95 | 0.569 (-0.018) | 2% | 0.905 (-0.052) | 15% | 0.286 (-0.011) | 8% | 0.207 (-0.007) | 7% |
| qwen2.5_7b-instruct-q8_0 | vgc_keepstruct@0.5 |  |  | 0.912 (-0.045) | 31% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | vgc_keepstruct@0.8 |  |  | 0.943 (-0.013) | 21% |  |  |  |  |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.5 |  |  | 0.910 (-0.047) | 29% | 0.280 (-0.017) | 20% | 0.182 (-0.031) | 19% |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.8 |  |  | 0.938 (-0.018) | 19% | 0.286 (-0.011) | 9% | 0.202 (-0.011) | 8% |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.95 |  |  | 0.942 (-0.015) | 14% | 0.297 (+0.000) | 7% | 0.205 (-0.008) | 6% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.5 |  |  |  |  | 0.274 (-0.023) | 23% | 0.192 (-0.021) | 22% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.8 |  |  |  |  | 0.269 (-0.029) | 9% | 0.205 (-0.008) | 8% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.95 |  |  |  |  | 0.269 (-0.029) | 7% | 0.210 (-0.003) | 6% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.5 |  |  |  |  | 0.274 (-0.023) | 21% | 0.198 (-0.015) | 20% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.8 |  |  |  |  | 0.274 (-0.023) | 8% | 0.216 (+0.003) | 7% |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.95 |  |  |  |  | 0.280 (-0.017) | 6% | 0.213 (+0.000) | 5% |

## Savings at no significant accuracy loss

Largest schema-token saving per method whose main metric is not significantly below no compression (paired McNemar p ≥ 0.05, or a drop of at most 0.01), and the stricter version requiring both.

| model | dataset | method | max_saved_no_sig_loss | max_saved_within_1pt |
|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | first | none | none |
| llama3.1_8b-instruct-q8_0 | bfcl | last | 13% (last@0.5) | 7% (last@0.75) |
| llama3.1_8b-instruct-q8_0 | bfcl | llmlingua2 | 7% (llmlingua2@0.75) | none |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc | none | none |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text | 14% (vgc_text@0.9) | none |
| llama3.1_8b-instruct-q8_0 | metatool | first | 14% (first@0.75) | none |
| llama3.1_8b-instruct-q8_0 | metatool | last | 14% (last@0.75) | none |
| llama3.1_8b-instruct-q8_0 | metatool | llmlingua2 | 18% (llmlingua2@0.75) | none |
| llama3.1_8b-instruct-q8_0 | metatool | vgc | 5% (vgc@0.8) | 5% (vgc@0.8) |
| llama3.1_8b-instruct-q8_0 | rotbench | first | 21% (first@0.5) | none |
| llama3.1_8b-instruct-q8_0 | rotbench | last | 23% (last@0.5) | none |
| llama3.1_8b-instruct-q8_0 | rotbench | llmlingua2 | 23% (llmlingua2@0.5) | none |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc | 21% (vgc@0.5) | none |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text | 20% (vgc_text@0.5) | none |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | first | none | none |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | last | none | none |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | llmlingua2 | 11% (llmlingua2@0.75) | 11% (llmlingua2@0.75) |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc | 19% (vgc@0.5) | 8% (vgc@0.7) |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text | 8% (vgc_text@0.7) | 8% (vgc_text@0.7) |
| llama3.3_70b-instruct-q4_K_M | bfcl | first | none | none |
| llama3.3_70b-instruct-q4_K_M | bfcl | last | 7% (last@0.75) | none |
| llama3.3_70b-instruct-q4_K_M | bfcl | llmlingua2 | 7% (llmlingua2@0.75) | 7% (llmlingua2@0.75) |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc | none | none |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text | 21% (vgc_text@0.7) | 16% (vgc_text@0.9) |
| llama3.3_70b-instruct-q4_K_M | metatool | first | none | none |
| llama3.3_70b-instruct-q4_K_M | metatool | last | 14% (last@0.75) | none |
| llama3.3_70b-instruct-q4_K_M | metatool | llmlingua2 | 32% (llmlingua2@0.5) | 18% (llmlingua2@0.75) |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc | 8% (vgc@0.8) | 3% (vgc@0.95) |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text | 8% (vgc_text@0.8) | 3% (vgc_text@0.95) |
| llama3.3_70b-instruct-q4_K_M | rotbench | first | 10% (first@0.75) | none |
| llama3.3_70b-instruct-q4_K_M | rotbench | last | 23% (last@0.5) | none |
| llama3.3_70b-instruct-q4_K_M | rotbench | llmlingua2 | 23% (llmlingua2@0.5) | none |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc | 25% (vgc@0.5) | none |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text | 23% (vgc_text@0.5) | none |
| qwen2.5_14b-instruct-q8_0 | bfcl | first | none | none |
| qwen2.5_14b-instruct-q8_0 | bfcl | last | 13% (last@0.5) | 13% (last@0.5) |
| qwen2.5_14b-instruct-q8_0 | bfcl | llmlingua2 | 7% (llmlingua2@0.75) | none |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc | none | none |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text | none | none |
| qwen2.5_14b-instruct-q8_0 | metatool | first | none | none |
| qwen2.5_14b-instruct-q8_0 | metatool | last | none | none |
| qwen2.5_14b-instruct-q8_0 | metatool | llmlingua2 | 18% (llmlingua2@0.75) | none |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc | 11% (vgc@0.7) | none |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text | 11% (vgc_text@0.7) | none |
| qwen2.5_14b-instruct-q8_0 | rotbench | first | 32% (first@0.25) | none |
| qwen2.5_14b-instruct-q8_0 | rotbench | last | 34% (last@0.25) | none |
| qwen2.5_14b-instruct-q8_0 | rotbench | llmlingua2 | 35% (llmlingua2@0.25) | none |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc | 26% (vgc@0.5) | 6% (vgc@0.9) |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text | 23% (vgc_text@0.5) | 9% (vgc_text@0.8) |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | first | none | none |
| qwen2.5_32b-instruct-q8_0 | bfcl | first | none | none |
| qwen2.5_32b-instruct-q8_0 | bfcl | last | 7% (last@0.75) | 7% (last@0.75) |
| qwen2.5_32b-instruct-q8_0 | bfcl | llmlingua2 | 7% (llmlingua2@0.75) | 7% (llmlingua2@0.75) |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc | none | none |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text | 17% (vgc_text@0.9) | none |
| qwen2.5_32b-instruct-q8_0 | metatool | first | none | none |
| qwen2.5_32b-instruct-q8_0 | metatool | last | 14% (last@0.75) | none |
| qwen2.5_32b-instruct-q8_0 | metatool | llmlingua2 | 18% (llmlingua2@0.75) | none |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc | 14% (vgc@0.8) | 2% (vgc@0.95) |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text | 14% (vgc_text@0.8) | 2% (vgc_text@0.95) |
| qwen2.5_32b-instruct-q8_0 | rotbench | first | 32% (first@0.25) | 32% (first@0.25) |
| qwen2.5_32b-instruct-q8_0 | rotbench | last | 34% (last@0.25) | 23% (last@0.5) |
| qwen2.5_32b-instruct-q8_0 | rotbench | llmlingua2 | 35% (llmlingua2@0.25) | 35% (llmlingua2@0.25) |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc | 26% (vgc@0.5) | 26% (vgc@0.5) |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text | 24% (vgc_text@0.5) | 24% (vgc_text@0.5) |
| qwen2.5_7b-instruct-q8_0 | bfcl | first | none | none |
| qwen2.5_7b-instruct-q8_0 | bfcl | last | 13% (last@0.5) | 7% (last@0.75) |
| qwen2.5_7b-instruct-q8_0 | bfcl | llmlingua2 | 7% (llmlingua2@0.75) | 7% (llmlingua2@0.75) |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc | none | none |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text | 21% (vgc_text@0.7) | none |
| qwen2.5_7b-instruct-q8_0 | metatool | first | 29% (first@0.5) | 14% (first@0.75) |
| qwen2.5_7b-instruct-q8_0 | metatool | last | 14% (last@0.75) | 14% (last@0.75) |
| qwen2.5_7b-instruct-q8_0 | metatool | llmlingua2 | 32% (llmlingua2@0.5) | 32% (llmlingua2@0.5) |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc | 1% (vgc@0.95) | 1% (vgc@0.95) |
| qwen2.5_7b-instruct-q8_0 | rotbench | first | 32% (first@0.25) | 10% (first@0.75) |
| qwen2.5_7b-instruct-q8_0 | rotbench | last | 23% (last@0.5) | none |
| qwen2.5_7b-instruct-q8_0 | rotbench | llmlingua2 | 23% (llmlingua2@0.5) | none |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc | 10% (vgc@0.8) | none |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text | 23% (vgc_text@0.5) | none |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | first | none | none |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | last | 11% (last@0.75) | none |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | llmlingua2 | 11% (llmlingua2@0.75) | 11% (llmlingua2@0.75) |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc | 9% (vgc@0.7) | 9% (vgc@0.8) |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text | 7% (vgc_text@0.7) | 7% (vgc_text@0.7) |

## RQ1: per-kind ablations (accuracy)

`drop_<kind>` deletes every atom of one kind, with no τ gate. `delta_ci` is the paired 95% bootstrap interval of the change against no compression; a kind is accuracy-redundant when it includes 0. `judge_mean` and `judge_pass@0.8` are that model's fidelity scores for the kind.

| model | dataset | kind | atoms | judge_mean | judge_pass@0.8 | schema_saved | delta | delta_ci | lost | gained | mcnemar_p | accuracy_redundant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | description | 753 | 0.725 | 0.567 | 0.114 | -0.005 | [-0.023, +0.013] | 17 | 14 | 0.720 | yes |
| llama3.1_8b-instruct-q8_0 | bfcl | param_description | 2146 | 0.676 | 0.483 | 0.270 | -0.172 | [-0.205, -0.140] | 112 | 9 | 0.000 | no |
| llama3.1_8b-instruct-q8_0 | bfcl | optional_property | 547 | 0.062 | 0.016 | 0.117 | -0.142 | [-0.173, -0.110] | 96 | 11 | 0.000 | no |
| llama3.1_8b-instruct-q8_0 | bfcl | enum | 124 | 0.137 | 0.137 | 0.024 | -0.027 | [-0.040, -0.015] | 16 | 0 | 0.000 | no |
| llama3.1_8b-instruct-q8_0 | bfcl | default | 107 | 0.458 | 0.458 | 0.007 | -0.008 | [-0.020, +0.002] | 8 | 3 | 0.227 | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | description | 305 | 0.579 | 0.334 | 0.139 | -0.046 | [-0.097, +0.006] | 14 | 6 | 0.115 | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | param_description | 1187 | 0.542 | 0.297 | 0.433 | -0.023 | [-0.074, +0.029] | 13 | 9 | 0.523 | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | optional_property | 868 | 0.041 | 0.024 | 0.281 | -0.017 | [-0.063, +0.023] | 9 | 6 | 0.607 | yes |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.453 | 0.207 | 0.136 | -0.024 | [-0.040, -0.009] | 61 | 31 | 0.002 | no |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.447 | 0.221 | 0.430 | -0.014 | [-0.028, +0.000] | 46 | 29 | 0.064 | yes |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.037 | 0.022 | 0.274 | -0.006 | [-0.016, +0.005] | 24 | 17 | 0.349 | yes |
| qwen2.5_14b-instruct-q8_0 | bfcl | description | 753 | 0.844 | 0.825 | 0.114 | 0.000 | [-0.008, +0.008] | 4 | 4 | 1.000 | yes |
| qwen2.5_14b-instruct-q8_0 | bfcl | param_description | 2146 | 0.739 | 0.580 | 0.271 | -0.122 | [-0.152, -0.093] | 78 | 5 | 0.000 | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | optional_property | 547 | 0.060 | 0.020 | 0.118 | -0.092 | [-0.117, -0.068] | 58 | 3 | 0.000 | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | enum | 124 | 0.210 | 0.210 | 0.024 | -0.033 | [-0.048, -0.020] | 20 | 0 | 0.000 | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | default | 107 | 0.570 | 0.570 | 0.007 | -0.010 | [-0.020, -0.002] | 7 | 1 | 0.070 | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | description | 753 | 0.853 | 0.846 | 0.114 | 0.003 | [-0.003, +0.010] | 1 | 3 | 0.625 | yes |
| qwen2.5_32b-instruct-q8_0 | bfcl | param_description | 2146 | 0.748 | 0.595 | 0.271 | -0.078 | [-0.102, -0.057] | 48 | 1 | 0.000 | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | optional_property | 547 | 0.076 | 0.026 | 0.118 | -0.047 | [-0.063, -0.030] | 28 | 0 | 0.000 | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | enum | 124 | 0.161 | 0.161 | 0.024 | -0.030 | [-0.045, -0.017] | 18 | 0 | 0.000 | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | default | 107 | 0.551 | 0.551 | 0.007 | -0.012 | [-0.022, -0.003] | 7 | 0 | 0.016 | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | description | 753 | 0.821 | 0.776 | 0.114 | 0.000 | [-0.010, +0.010] | 5 | 5 | 1.000 | yes |
| qwen2.5_7b-instruct-q8_0 | bfcl | param_description | 2146 | 0.698 | 0.503 | 0.271 | -0.127 | [-0.157, -0.097] | 86 | 10 | 0.000 | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | optional_property | 547 | 0.064 | 0.026 | 0.118 | -0.092 | [-0.117, -0.068] | 58 | 3 | 0.000 | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | enum | 124 | 0.210 | 0.210 | 0.024 | -0.033 | [-0.050, -0.018] | 22 | 2 | 0.000 | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | default | 107 | 0.505 | 0.505 | 0.007 | -0.010 | [-0.020, -0.002] | 7 | 1 | 0.070 | no |
| qwen2.5_7b-instruct-q8_0 | rotbench | description | 305 | 0.595 | 0.315 | 0.139 | -0.034 | [-0.074, +0.000] | 9 | 3 | 0.146 | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench | param_description | 1187 | 0.563 | 0.310 | 0.436 | -0.040 | [-0.086, +0.006] | 12 | 5 | 0.143 | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench | optional_property | 868 | 0.072 | 0.068 | 0.283 | -0.029 | [-0.069, +0.006] | 8 | 3 | 0.227 | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | description | 5601 | 0.496 | 0.205 | 0.136 | -0.029 | [-0.047, -0.012] | 79 | 43 | 0.001 | no |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | param_description | 20919 | 0.479 | 0.252 | 0.434 | -0.037 | [-0.055, -0.019] | 88 | 43 | 0.000 | no |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | optional_property | 14229 | 0.065 | 0.062 | 0.276 | 0.007 | [-0.008, +0.023] | 41 | 50 | 0.402 | yes |

| model | dataset | kinds | spearman_judge_mean_vs_delta |
|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | 5 | 0.400 |
| llama3.1_8b-instruct-q8_0 | rotbench | 3 | -1.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | 3 | -1.000 |
| qwen2.5_14b-instruct-q8_0 | bfcl | 5 | 0.400 |
| qwen2.5_32b-instruct-q8_0 | bfcl | 5 | 0.400 |
| qwen2.5_7b-instruct-q8_0 | bfcl | 5 | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench | 3 | -0.500 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | 3 | -0.500 |

## RQ2: accuracy at matched savings

Each VGC point against every baseline interpolated at the same schema saving, through no compression, the baseline's ratios and no descriptions (ratio 0). Positive `vgc_minus_*` means VGC is more accurate at that saving.

| model | dataset | condition | saved | accuracy | first_at_same_saving | vgc_minus_first | last_at_same_saving | vgc_minus_last | llmlingua2_at_same_saving | vgc_minus_llmlingua2 |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | metatool | vgc@0.95 | 0.019 | 0.573 | 0.561 | 0.012 | 0.562 | 0.011 | 0.562 | 0.011 |
| llama3.1_8b-instruct-q8_0 | metatool | vgc@0.9 | 0.019 | 0.573 | 0.561 | 0.012 | 0.562 | 0.011 | 0.562 | 0.011 |
| llama3.1_8b-instruct-q8_0 | metatool | vgc@0.8 | 0.050 | 0.563 | 0.557 | 0.006 | 0.559 | 0.004 | 0.559 | 0.004 |
| llama3.1_8b-instruct-q8_0 | metatool | vgc@0.7 | 0.050 | 0.563 | 0.557 | 0.006 | 0.559 | 0.004 | 0.559 | 0.004 |
| llama3.1_8b-instruct-q8_0 | metatool | vgc@0.5 | 0.314 | 0.477 | 0.481 | -0.004 | 0.498 | -0.021 | 0.518 | -0.041 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc@0.95 | 0.147 | 0.873 | 0.768 | 0.106 | 0.862 | 0.011 | 0.807 | 0.066 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc@0.9 | 0.148 | 0.873 | 0.767 | 0.106 | 0.862 | 0.012 | 0.806 | 0.067 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc@0.8 | 0.196 | 0.852 | 0.750 | 0.101 | 0.810 | 0.042 | 0.741 | 0.111 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc@0.7 | 0.196 | 0.852 | 0.750 | 0.101 | 0.810 | 0.042 | 0.741 | 0.111 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc@0.5 | 0.304 | 0.832 | 0.731 | 0.101 | 0.756 | 0.076 | 0.727 | 0.105 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text@0.95 | 0.137 | 0.885 | 0.772 | 0.113 | 0.874 | 0.011 | 0.823 | 0.062 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text@0.9 | 0.138 | 0.885 | 0.772 | 0.113 | 0.873 | 0.012 | 0.822 | 0.063 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text@0.8 | 0.186 | 0.870 | 0.752 | 0.118 | 0.821 | 0.049 | 0.750 | 0.120 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text@0.7 | 0.186 | 0.868 | 0.752 | 0.116 | 0.821 | 0.048 | 0.750 | 0.118 |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text@0.5 | 0.293 | 0.850 | 0.733 | 0.117 | 0.761 | 0.089 | 0.728 | 0.122 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc@0.95 | 0.082 | 0.189 | 0.185 | 0.003 | 0.206 | -0.018 | 0.195 | -0.006 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc@0.9 | 0.082 | 0.189 | 0.185 | 0.003 | 0.206 | -0.018 | 0.195 | -0.006 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc@0.8 | 0.102 | 0.189 | 0.177 | 0.011 | 0.203 | -0.014 | 0.188 | 0.001 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc@0.7 | 0.102 | 0.189 | 0.177 | 0.011 | 0.203 | -0.014 | 0.188 | 0.001 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc@0.5 | 0.212 | 0.189 | 0.177 | 0.012 | 0.180 | 0.008 | 0.178 | 0.011 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text@0.95 | 0.075 | 0.200 | 0.188 | 0.012 | 0.208 | -0.008 | 0.197 | 0.003 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text@0.9 | 0.075 | 0.200 | 0.188 | 0.012 | 0.208 | -0.008 | 0.197 | 0.003 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text@0.8 | 0.095 | 0.200 | 0.179 | 0.021 | 0.204 | -0.004 | 0.190 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text@0.7 | 0.095 | 0.200 | 0.179 | 0.021 | 0.204 | -0.004 | 0.190 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text@0.5 | 0.204 | 0.189 | 0.177 | 0.011 | 0.182 | 0.007 | 0.178 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc@0.95 | 0.066 | 0.148 | 0.125 | 0.023 | 0.131 | 0.016 | 0.138 | 0.010 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc@0.9 | 0.066 | 0.144 | 0.125 | 0.019 | 0.131 | 0.013 | 0.138 | 0.007 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc@0.8 | 0.083 | 0.144 | 0.121 | 0.023 | 0.129 | 0.015 | 0.137 | 0.008 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc@0.7 | 0.083 | 0.144 | 0.121 | 0.023 | 0.129 | 0.015 | 0.137 | 0.008 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc@0.5 | 0.194 | 0.126 | 0.115 | 0.011 | 0.118 | 0.008 | 0.127 | -0.002 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.95 | 0.061 | 0.141 | 0.126 | 0.015 | 0.132 | 0.009 | 0.138 | 0.003 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.9 | 0.061 | 0.141 | 0.126 | 0.015 | 0.132 | 0.009 | 0.138 | 0.003 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.8 | 0.078 | 0.148 | 0.122 | 0.025 | 0.130 | 0.018 | 0.137 | 0.011 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.7 | 0.078 | 0.144 | 0.122 | 0.022 | 0.130 | 0.015 | 0.137 | 0.007 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.5 | 0.188 | 0.121 | 0.115 | 0.006 | 0.118 | 0.002 | 0.128 | -0.007 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc@0.95 | 0.028 | 0.672 | 0.671 | 0.001 | 0.671 | 0.001 | 0.675 | -0.003 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc@0.9 | 0.028 | 0.674 | 0.671 | 0.003 | 0.671 | 0.003 | 0.675 | -0.001 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc@0.8 | 0.079 | 0.659 | 0.664 | -0.005 | 0.665 | -0.006 | 0.675 | -0.016 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc@0.7 | 0.079 | 0.658 | 0.664 | -0.006 | 0.665 | -0.007 | 0.675 | -0.017 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc@0.5 | 0.375 | 0.550 | 0.597 | -0.047 | 0.595 | -0.045 | 0.641 | -0.091 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text@0.95 | 0.028 | 0.668 | 0.671 | -0.003 | 0.671 | -0.003 | 0.675 | -0.007 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text@0.9 | 0.028 | 0.672 | 0.671 | 0.001 | 0.671 | 0.001 | 0.675 | -0.003 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text@0.8 | 0.079 | 0.661 | 0.664 | -0.003 | 0.665 | -0.004 | 0.675 | -0.014 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text@0.7 | 0.079 | 0.660 | 0.664 | -0.004 | 0.665 | -0.005 | 0.675 | -0.015 |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text@0.5 | 0.375 | 0.552 | 0.597 | -0.045 | 0.595 | -0.043 | 0.641 | -0.089 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc@0.95 | 0.166 | 0.913 | 0.850 | 0.063 | 0.907 | 0.006 | 0.878 | 0.036 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc@0.9 | 0.168 | 0.913 | 0.849 | 0.064 | 0.906 | 0.007 | 0.876 | 0.038 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc@0.8 | 0.222 | 0.895 | 0.844 | 0.051 | 0.881 | 0.014 | 0.849 | 0.046 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc@0.7 | 0.222 | 0.895 | 0.844 | 0.051 | 0.881 | 0.014 | 0.849 | 0.046 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc@0.5 | 0.322 | 0.868 | 0.849 | 0.020 | 0.863 | 0.006 | 0.851 | 0.018 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text@0.95 | 0.154 | 0.950 | 0.859 | 0.091 | 0.917 | 0.033 | 0.893 | 0.057 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text@0.9 | 0.156 | 0.945 | 0.858 | 0.087 | 0.915 | 0.030 | 0.890 | 0.055 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text@0.8 | 0.210 | 0.938 | 0.843 | 0.095 | 0.883 | 0.056 | 0.849 | 0.090 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text@0.7 | 0.211 | 0.937 | 0.843 | 0.093 | 0.882 | 0.054 | 0.849 | 0.088 |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text@0.5 | 0.308 | 0.907 | 0.848 | 0.059 | 0.865 | 0.042 | 0.850 | 0.056 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc@0.95 | 0.080 | 0.217 | 0.241 | -0.024 | 0.257 | -0.039 | 0.253 | -0.036 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc@0.9 | 0.080 | 0.211 | 0.241 | -0.029 | 0.257 | -0.045 | 0.253 | -0.041 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc@0.8 | 0.105 | 0.200 | 0.233 | -0.033 | 0.253 | -0.053 | 0.248 | -0.048 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc@0.7 | 0.105 | 0.194 | 0.233 | -0.039 | 0.253 | -0.059 | 0.248 | -0.054 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc@0.5 | 0.249 | 0.223 | 0.207 | 0.016 | 0.247 | -0.024 | 0.226 | -0.004 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text@0.95 | 0.063 | 0.229 | 0.247 | -0.018 | 0.259 | -0.031 | 0.256 | -0.028 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text@0.9 | 0.063 | 0.217 | 0.247 | -0.030 | 0.259 | -0.042 | 0.256 | -0.039 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text@0.8 | 0.087 | 0.211 | 0.239 | -0.027 | 0.255 | -0.044 | 0.251 | -0.040 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text@0.7 | 0.087 | 0.223 | 0.239 | -0.016 | 0.256 | -0.033 | 0.251 | -0.029 |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text@0.5 | 0.232 | 0.217 | 0.209 | 0.008 | 0.255 | -0.038 | 0.233 | -0.016 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc@0.95 | 0.023 | 0.676 | 0.691 | -0.015 | 0.694 | -0.018 | 0.696 | -0.020 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc@0.9 | 0.023 | 0.680 | 0.691 | -0.011 | 0.694 | -0.014 | 0.696 | -0.016 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc@0.8 | 0.107 | 0.675 | 0.664 | 0.011 | 0.678 | -0.003 | 0.688 | -0.013 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc@0.7 | 0.109 | 0.680 | 0.663 | 0.017 | 0.677 | 0.003 | 0.688 | -0.008 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc@0.5 | 0.438 | 0.580 | 0.579 | 0.001 | 0.564 | 0.016 | 0.614 | -0.034 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text@0.95 | 0.023 | 0.686 | 0.691 | -0.005 | 0.694 | -0.008 | 0.696 | -0.010 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text@0.9 | 0.023 | 0.681 | 0.691 | -0.010 | 0.694 | -0.013 | 0.696 | -0.015 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text@0.8 | 0.107 | 0.674 | 0.664 | 0.010 | 0.678 | -0.004 | 0.688 | -0.014 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text@0.7 | 0.109 | 0.681 | 0.663 | 0.018 | 0.677 | 0.004 | 0.688 | -0.007 |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text@0.5 | 0.438 | 0.579 | 0.579 | -0.000 | 0.564 | 0.015 | 0.614 | -0.035 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc@0.95 | 0.175 | 0.890 | 0.849 | 0.041 | 0.911 | -0.021 | 0.871 | 0.019 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc@0.9 | 0.176 | 0.890 | 0.848 | 0.042 | 0.909 | -0.019 | 0.868 | 0.022 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc@0.8 | 0.246 | 0.877 | 0.848 | 0.028 | 0.876 | 0.000 | 0.846 | 0.031 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc@0.7 | 0.246 | 0.878 | 0.848 | 0.030 | 0.876 | 0.002 | 0.846 | 0.033 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc@0.5 | 0.321 | 0.853 | 0.850 | 0.003 | 0.863 | -0.010 | 0.849 | 0.004 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text@0.95 | 0.163 | 0.940 | 0.856 | 0.084 | 0.925 | 0.015 | 0.891 | 0.049 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text@0.9 | 0.164 | 0.943 | 0.855 | 0.088 | 0.923 | 0.020 | 0.888 | 0.055 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text@0.8 | 0.237 | 0.932 | 0.848 | 0.084 | 0.878 | 0.054 | 0.845 | 0.086 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text@0.7 | 0.237 | 0.930 | 0.848 | 0.082 | 0.878 | 0.052 | 0.845 | 0.085 |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text@0.5 | 0.310 | 0.918 | 0.850 | 0.068 | 0.865 | 0.053 | 0.848 | 0.070 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc@0.95 | 0.064 | 0.354 | 0.317 | 0.037 | 0.350 | 0.004 | 0.354 | 0.001 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc@0.9 | 0.064 | 0.360 | 0.317 | 0.043 | 0.350 | 0.010 | 0.354 | 0.006 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc@0.8 | 0.111 | 0.314 | 0.294 | 0.020 | 0.343 | -0.029 | 0.349 | -0.035 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc@0.7 | 0.111 | 0.326 | 0.294 | 0.032 | 0.343 | -0.018 | 0.349 | -0.023 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc@0.5 | 0.257 | 0.320 | 0.325 | -0.005 | 0.323 | -0.003 | 0.311 | 0.009 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text@0.95 | 0.041 | 0.349 | 0.333 | 0.016 | 0.354 | -0.005 | 0.356 | -0.007 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text@0.9 | 0.041 | 0.354 | 0.332 | 0.022 | 0.354 | 0.000 | 0.356 | -0.002 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text@0.8 | 0.088 | 0.354 | 0.301 | 0.054 | 0.347 | 0.008 | 0.351 | 0.003 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text@0.7 | 0.088 | 0.354 | 0.301 | 0.054 | 0.347 | 0.008 | 0.351 | 0.003 |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text@0.5 | 0.234 | 0.309 | 0.322 | -0.013 | 0.325 | -0.017 | 0.309 | -0.000 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc@0.95 | 0.019 | 0.679 | 0.675 | 0.004 | 0.677 | 0.002 | 0.678 | 0.001 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc@0.9 | 0.019 | 0.678 | 0.675 | 0.003 | 0.677 | 0.001 | 0.678 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc@0.8 | 0.139 | 0.662 | 0.649 | 0.013 | 0.661 | 0.001 | 0.671 | -0.009 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc@0.7 | 0.139 | 0.664 | 0.649 | 0.015 | 0.661 | 0.003 | 0.671 | -0.007 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc@0.5 | 0.438 | 0.558 | 0.579 | -0.021 | 0.575 | -0.017 | 0.629 | -0.071 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text@0.95 | 0.019 | 0.678 | 0.675 | 0.003 | 0.677 | 0.001 | 0.678 | 0.000 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text@0.9 | 0.019 | 0.680 | 0.675 | 0.005 | 0.677 | 0.003 | 0.678 | 0.002 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text@0.8 | 0.139 | 0.663 | 0.649 | 0.014 | 0.661 | 0.002 | 0.671 | -0.008 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text@0.7 | 0.139 | 0.662 | 0.649 | 0.013 | 0.661 | 0.001 | 0.671 | -0.009 |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text@0.5 | 0.438 | 0.562 | 0.579 | -0.017 | 0.575 | -0.013 | 0.629 | -0.067 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc@0.95 | 0.178 | 0.910 | 0.896 | 0.014 | 0.936 | -0.026 | 0.902 | 0.008 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc@0.9 | 0.180 | 0.907 | 0.895 | 0.012 | 0.935 | -0.028 | 0.899 | 0.008 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc@0.8 | 0.248 | 0.888 | 0.889 | -0.001 | 0.914 | -0.026 | 0.884 | 0.005 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc@0.7 | 0.248 | 0.890 | 0.889 | 0.001 | 0.914 | -0.024 | 0.884 | 0.006 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc@0.5 | 0.325 | 0.868 | 0.882 | -0.014 | 0.893 | -0.025 | 0.880 | -0.011 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text@0.95 | 0.164 | 0.963 | 0.900 | 0.064 | 0.941 | 0.022 | 0.917 | 0.047 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text@0.9 | 0.167 | 0.963 | 0.899 | 0.065 | 0.940 | 0.023 | 0.914 | 0.050 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text@0.8 | 0.238 | 0.945 | 0.890 | 0.055 | 0.917 | 0.028 | 0.884 | 0.061 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text@0.7 | 0.238 | 0.945 | 0.890 | 0.055 | 0.917 | 0.028 | 0.884 | 0.061 |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text@0.5 | 0.312 | 0.923 | 0.883 | 0.040 | 0.896 | 0.027 | 0.880 | 0.043 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc@0.95 | 0.062 | 0.343 | 0.368 | -0.025 | 0.359 | -0.016 | 0.371 | -0.028 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc@0.9 | 0.062 | 0.349 | 0.368 | -0.020 | 0.359 | -0.010 | 0.371 | -0.022 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc@0.8 | 0.102 | 0.366 | 0.388 | -0.023 | 0.373 | -0.007 | 0.392 | -0.027 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc@0.7 | 0.102 | 0.360 | 0.389 | -0.029 | 0.373 | -0.013 | 0.393 | -0.033 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc@0.5 | 0.261 | 0.349 | 0.372 | -0.024 | 0.407 | -0.058 | 0.383 | -0.034 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text@0.95 | 0.049 | 0.343 | 0.362 | -0.019 | 0.354 | -0.011 | 0.364 | -0.021 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text@0.9 | 0.049 | 0.343 | 0.362 | -0.019 | 0.354 | -0.012 | 0.364 | -0.021 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text@0.8 | 0.089 | 0.360 | 0.382 | -0.022 | 0.368 | -0.008 | 0.386 | -0.026 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text@0.7 | 0.090 | 0.354 | 0.382 | -0.028 | 0.369 | -0.014 | 0.386 | -0.032 |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text@0.5 | 0.243 | 0.354 | 0.374 | -0.020 | 0.403 | -0.049 | 0.386 | -0.032 |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc@0.95 | 0.012 | 0.581 | 0.587 | -0.006 | 0.586 | -0.005 | 0.587 | -0.006 |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc@0.9 | 0.012 | 0.581 | 0.587 | -0.006 | 0.586 | -0.005 | 0.587 | -0.006 |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc@0.8 | 0.081 | 0.554 | 0.589 | -0.035 | 0.582 | -0.028 | 0.587 | -0.033 |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc@0.7 | 0.081 | 0.552 | 0.589 | -0.037 | 0.582 | -0.030 | 0.587 | -0.035 |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc@0.5 | 0.414 | 0.486 | 0.523 | -0.037 | 0.524 | -0.038 | 0.552 | -0.066 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc@0.95 | 0.149 | 0.925 | 0.846 | 0.079 | 0.925 | 0.000 | 0.889 | 0.036 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc@0.9 | 0.151 | 0.925 | 0.844 | 0.081 | 0.923 | 0.002 | 0.886 | 0.039 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc@0.8 | 0.215 | 0.925 | 0.824 | 0.101 | 0.867 | 0.058 | 0.810 | 0.115 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc@0.7 | 0.215 | 0.925 | 0.824 | 0.101 | 0.866 | 0.059 | 0.810 | 0.115 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc@0.5 | 0.311 | 0.893 | 0.829 | 0.064 | 0.848 | 0.046 | 0.823 | 0.070 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text@0.95 | 0.142 | 0.943 | 0.851 | 0.092 | 0.932 | 0.011 | 0.903 | 0.040 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text@0.9 | 0.144 | 0.943 | 0.850 | 0.094 | 0.930 | 0.013 | 0.900 | 0.044 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text@0.8 | 0.209 | 0.942 | 0.823 | 0.118 | 0.868 | 0.074 | 0.809 | 0.133 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text@0.7 | 0.209 | 0.942 | 0.823 | 0.118 | 0.868 | 0.074 | 0.809 | 0.132 |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text@0.5 | 0.305 | 0.910 | 0.829 | 0.081 | 0.849 | 0.061 | 0.822 | 0.088 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc@0.95 | 0.081 | 0.274 | 0.302 | -0.027 | 0.269 | 0.005 | 0.285 | -0.011 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc@0.9 | 0.081 | 0.269 | 0.302 | -0.033 | 0.269 | -0.000 | 0.285 | -0.017 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc@0.8 | 0.103 | 0.274 | 0.303 | -0.028 | 0.261 | 0.013 | 0.282 | -0.008 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc@0.7 | 0.103 | 0.269 | 0.303 | -0.034 | 0.261 | 0.007 | 0.282 | -0.013 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc@0.5 | 0.252 | 0.240 | 0.272 | -0.032 | 0.271 | -0.031 | 0.255 | -0.015 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text@0.95 | 0.062 | 0.274 | 0.301 | -0.026 | 0.276 | -0.001 | 0.288 | -0.014 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text@0.9 | 0.062 | 0.274 | 0.301 | -0.026 | 0.276 | -0.001 | 0.288 | -0.014 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text@0.8 | 0.084 | 0.274 | 0.302 | -0.028 | 0.268 | 0.006 | 0.285 | -0.010 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text@0.7 | 0.084 | 0.280 | 0.302 | -0.022 | 0.268 | 0.012 | 0.285 | -0.005 |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text@0.5 | 0.232 | 0.251 | 0.276 | -0.025 | 0.283 | -0.032 | 0.262 | -0.011 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc@0.95 | 0.066 | 0.208 | 0.196 | 0.013 | 0.204 | 0.004 | 0.207 | 0.001 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc@0.9 | 0.066 | 0.211 | 0.196 | 0.015 | 0.204 | 0.007 | 0.207 | 0.003 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc@0.8 | 0.088 | 0.207 | 0.190 | 0.017 | 0.201 | 0.006 | 0.205 | 0.001 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc@0.7 | 0.089 | 0.202 | 0.190 | 0.012 | 0.201 | 0.001 | 0.205 | -0.004 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc@0.5 | 0.235 | 0.185 | 0.168 | 0.017 | 0.187 | -0.001 | 0.187 | -0.002 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text@0.95 | 0.051 | 0.208 | 0.200 | 0.009 | 0.206 | 0.002 | 0.209 | -0.001 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text@0.9 | 0.051 | 0.211 | 0.200 | 0.011 | 0.206 | 0.005 | 0.209 | 0.002 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text@0.8 | 0.073 | 0.204 | 0.194 | 0.011 | 0.203 | 0.001 | 0.207 | -0.003 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text@0.7 | 0.074 | 0.209 | 0.193 | 0.015 | 0.203 | 0.006 | 0.207 | 0.002 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text@0.5 | 0.220 | 0.190 | 0.169 | 0.021 | 0.189 | 0.001 | 0.189 | 0.001 |

### Pareto frontier (schema saving against main metric, all methods)

| model | dataset | pareto_frontier |
|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | none (0%, 0.895), opaque_none (1%, 0.893), vgc_text_j70b@0.95 (9%, 0.892), vgc_text@0.9 (14%, 0.885), vgc_kind_b (16%, 0.883), vgc_kind_a (20%, 0.880), xfer_vgc_text@0.8 (21%, 0.863), vgc_text_j70b@0.8 (24%, 0.853), vgc_text@0.5 (29%, 0.850), vgc_text_j70b@0.5 (30%, 0.847), xfer_vgc_text@0.5 (31%, 0.842), xfer_vgc@0.5 (31%, 0.838), no_desc (38%, 0.717) |
| llama3.1_8b-instruct-q8_0 | metatool | dense10 (95%, 0.648), dense10_vgc_text@0.8 (95%, 0.636), dense5 (98%, 0.634), dense5_vgc_text@0.8 (98%, 0.621) |
| llama3.1_8b-instruct-q8_0 | rotbench | xfer_vgc@0.8 (10%, 0.234), random@0.5_s0 (21%, 0.211), random@0.5_s1 (21%, 0.200), vgc_j70b@0.5 (22%, 0.189), selective_context@0.25 (30%, 0.177), last@0.25 (34%, 0.160), llmlingua2@0.25 (35%, 0.154), no_desc (57%, 0.149) |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text@0.8 (8%, 0.148), vgc@0.7 (8%, 0.144), llmlingua2@0.75 (11%, 0.136), hist_vgc@0.5 (18%, 0.135), random@0.5_s1 (19%, 0.131), vgc@0.5 (19%, 0.126), xfer_vgc_text@0.5 (22%, 0.125), llmlingua2@0.5 (23%, 0.124), first@0.25 (32%, 0.122), llmlingua2@0.25 (34%, 0.107), no_desc (57%, 0.087) |
| llama3.3_70b-instruct-q4_K_M | bfcl | llmlingua2@0.75 (7%, 0.957), vgc_text@0.95 (15%, 0.950), vgc_text@0.9 (16%, 0.945), vgc_text@0.8 (21%, 0.938), vgc_keepstruct@0.8 (21%, 0.937), vgc_text@0.5 (31%, 0.907), vgc_keepstruct@0.5 (31%, 0.900), vgc@0.5 (32%, 0.868), no_desc (38%, 0.852) |
| llama3.3_70b-instruct-q4_K_M | metatool | inverse@0.95 (3%, 0.677), llmlingua2@0.75 (18%, 0.675), llmlingua2@0.5 (32%, 0.661), llmlingua2@0.25 (45%, 0.614), no_desc (74%, 0.478) |
| llama3.3_70b-instruct-q4_K_M | rotbench | none (0%, 0.269), last@0.5 (23%, 0.257), random@0.5_s1 (25%, 0.234), last@0.25 (34%, 0.206), no_desc (57%, 0.194) |
| qwen2.5_14b-instruct-q8_0 | bfcl | llmlingua2@0.75 (7%, 0.973), last@0.5 (13%, 0.960), vgc_kind_b (21%, 0.945), vgc_text@0.8 (24%, 0.932), vgc_keepstruct@0.8 (24%, 0.930), vgc_keepstruct@0.5 (31%, 0.918), vgc@0.5 (32%, 0.853), no_desc (38%, 0.852) |
| qwen2.5_14b-instruct-q8_0 | metatool | none (0%, 0.698), vgc_text@0.95 (2%, 0.686), llmlingua2@0.75 (18%, 0.681), llmlingua2@0.5 (32%, 0.648), llmlingua2@0.25 (45%, 0.611), no_desc (74%, 0.503) |
| qwen2.5_14b-instruct-q8_0 | rotbench | random@0.95_s2 (6%, 0.377), vgc@0.9 (6%, 0.360), no_desc (58%, 0.354) |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | none (0%, 0.242), first@0.75 (10%, 0.217), first@0.5 (21%, 0.211), first@0.25 (32%, 0.206) |
| qwen2.5_32b-instruct-q8_0 | bfcl | llmlingua2@0.75 (7%, 0.977), vgc_kind_b (21%, 0.963), vgc_keepstruct@0.8 (24%, 0.947), vgc_keepstruct@0.5 (31%, 0.923), no_desc (38%, 0.877) |
| qwen2.5_32b-instruct-q8_0 | metatool | inverse@0.95 (2%, 0.684), random@0.95_s1 (2%, 0.683), vgc_text@0.9 (2%, 0.680), random@0.8_s2 (14%, 0.671), llmlingua2@0.75 (18%, 0.668), llmlingua2@0.5 (32%, 0.650), llmlingua2@0.25 (45%, 0.627), no_desc (74%, 0.495) |
| qwen2.5_32b-instruct-q8_0 | rotbench | last@0.25 (34%, 0.423), no_desc (58%, 0.394) |
| qwen2.5_7b-instruct-q8_0 | bfcl | llmlingua2@0.75 (7%, 0.960), vgc_text_j70b@0.95 (9%, 0.950), vgc_kind_a (21%, 0.945), vgc@0.7 (22%, 0.925), vgc_k3@0.7 (23%, 0.923), vgc_text_j70b@0.8 (27%, 0.920), vgc_text_j70b@0.5 (31%, 0.913), vgc_j70b@0.5 (32%, 0.893), no_desc (38%, 0.833) |
| qwen2.5_7b-instruct-q8_0 | metatool | dense10 (95%, 0.664), dense10_vgc_text@0.8 (95%, 0.658), dense5 (98%, 0.638), dense5_vgc_text@0.8 (98%, 0.631) |
| qwen2.5_7b-instruct-q8_0 | rotbench | inverse@0.8 (10%, 0.314), first@0.75 (10%, 0.303), vgc_k3@0.7 (11%, 0.297), last@0.5 (23%, 0.286), random@0.5_s1 (25%, 0.280), first@0.25 (32%, 0.257), no_desc (58%, 0.240) |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | hist_vgc_text@0.8 (7%, 0.216), inverse@0.8 (9%, 0.210), vgc@0.8 (9%, 0.207), llmlingua2@0.75 (11%, 0.203), hist_vgc_text@0.5 (20%, 0.198), hist_vgc@0.5 (22%, 0.192), vgc_text@0.5 (22%, 0.190), random@0.5_s2 (23%, 0.189), random@0.5_s0 (23%, 0.187), vgc@0.5 (24%, 0.185), last@0.25 (34%, 0.167), llmlingua2@0.25 (34%, 0.166), no_desc (57%, 0.146) |

### Monotonicity

Per method, from no compression in order of saving: the steps where accuracy rose, and whether any condition is significantly above no compression.

| model | dataset | method | points | spearman_saving_vs_accuracy | rises | largest_rise | significant_gain_over_none | monotone |
|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | bfcl | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | bfcl | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc | 6 | -0.971 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | bfcl | vgc_text | 6 | -0.928 | 1 | 0.002 | no | no |
| llama3.1_8b-instruct-q8_0 | metatool | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | metatool | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | metatool | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | metatool | vgc | 6 | -0.818 | 1 | 0.009 | no | no |
| llama3.1_8b-instruct-q8_0 | rotbench | first | 4 | -0.949 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc | 6 | -0.674 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench | vgc_text | 6 | -0.870 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | first | 4 | -0.400 | 1 | 0.007 | no | no |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc | 6 | -0.334 | 1 | 0.007 | no | no |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | vgc_text | 6 | 0.058 | 2 | 0.007 | no | no |
| llama3.3_70b-instruct-q4_K_M | bfcl | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | bfcl | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | bfcl | llmlingua2 | 4 | -0.800 | 1 | 0.005 | no | no |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc | 6 | -0.971 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | bfcl | vgc_text | 6 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | metatool | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | metatool | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | metatool | llmlingua2 | 4 | -0.949 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc | 6 | -0.971 | 1 | 0.002 | no | no |
| llama3.3_70b-instruct-q4_K_M | metatool | vgc_text | 6 | -0.971 | 1 | 0.004 | no | no |
| llama3.3_70b-instruct-q4_K_M | rotbench | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | rotbench | last | 4 | -0.800 | 1 | 0.006 | no | no |
| llama3.3_70b-instruct-q4_K_M | rotbench | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc | 6 | -0.371 | 2 | 0.023 | no | no |
| llama3.3_70b-instruct-q4_K_M | rotbench | vgc_text | 6 | -0.812 | 2 | 0.006 | no | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | bfcl | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | bfcl | llmlingua2 | 4 | -0.800 | 1 | 0.010 | yes | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc | 6 | -0.928 | 1 | 0.002 | no | no |
| qwen2.5_14b-instruct-q8_0 | bfcl | vgc_text | 6 | -0.943 | 1 | 0.003 | no | no |
| qwen2.5_14b-instruct-q8_0 | metatool | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | metatool | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | metatool | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc | 6 | -0.721 | 2 | 0.005 | no | no |
| qwen2.5_14b-instruct-q8_0 | metatool | vgc_text | 6 | -0.868 | 1 | 0.007 | no | no |
| qwen2.5_14b-instruct-q8_0 | rotbench | first | 4 | -0.200 | 2 | 0.029 | no | no |
| qwen2.5_14b-instruct-q8_0 | rotbench | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_14b-instruct-q8_0 | rotbench | llmlingua2 | 4 | -0.800 | 1 | 0.011 | no | no |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc | 6 | -0.794 | 2 | 0.011 | no | no |
| qwen2.5_14b-instruct-q8_0 | rotbench | vgc_text | 6 | -0.585 | 1 | 0.006 | no | no |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | bfcl | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | bfcl | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | bfcl | llmlingua2 | 4 | -0.800 | 1 | 0.003 | no | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc | 6 | -0.943 | 1 | 0.002 | no | no |
| qwen2.5_32b-instruct-q8_0 | bfcl | vgc_text | 6 | -0.971 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | metatool | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | metatool | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | metatool | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc | 6 | -0.940 | 1 | 0.002 | no | no |
| qwen2.5_32b-instruct-q8_0 | metatool | vgc_text | 6 | -0.883 | 1 | 0.002 | no | no |
| qwen2.5_32b-instruct-q8_0 | rotbench | first | 4 | 0.200 | 1 | 0.051 | no | no |
| qwen2.5_32b-instruct-q8_0 | rotbench | last | 4 | 1.000 | 3 | 0.040 | yes | no |
| qwen2.5_32b-instruct-q8_0 | rotbench | llmlingua2 | 4 | 0.200 | 1 | 0.063 | yes | no |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc | 6 | 0.696 | 3 | 0.017 | no | no |
| qwen2.5_32b-instruct-q8_0 | rotbench | vgc_text | 6 | 0.794 | 2 | 0.017 | no | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | bfcl | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | bfcl | llmlingua2 | 4 | -0.800 | 1 | 0.003 | no | no |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc | 6 | -0.845 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | bfcl | vgc_text | 6 | -0.971 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | metatool | first | 4 | -0.800 | 1 | 0.003 | no | no |
| qwen2.5_7b-instruct-q8_0 | metatool | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | metatool | llmlingua2 | 4 | -0.800 | 1 | 0.001 | no | no |
| qwen2.5_7b-instruct-q8_0 | metatool | vgc | 6 | -0.985 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench | first | 4 | -0.800 | 1 | 0.006 | no | no |
| qwen2.5_7b-instruct-q8_0 | rotbench | last | 4 | -0.800 | 1 | 0.029 | no | no |
| qwen2.5_7b-instruct-q8_0 | rotbench | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc | 6 | -0.758 | 1 | 0.006 | no | no |
| qwen2.5_7b-instruct-q8_0 | rotbench | vgc_text | 6 | -0.657 | 1 | 0.006 | no | no |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | first | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | last | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | llmlingua2 | 4 | -1.000 | 0 | 0.000 | no | yes |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc | 6 | -0.943 | 1 | 0.002 | no | no |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | vgc_text | 6 | -0.714 | 2 | 0.005 | no | no |

## llama3.1_8b-instruct-q8_0 · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.564 [0.535, 0.595] | 1000 | 6132.000 | 0.000 | 0.978 | 0.060 | 0.013 | 0 | 4.431 | 11.541 | 4.414 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.545 [0.516, 0.576] | 1000 | 5260.000 | 0.142 | 0.980 | 0.076 | 0.009 | 0 | 4.803 | 12.873 | 4.235 | -0.019 | -0.039 | 0.001 | 43 | 62 | 0.078 |
| first@0.5 | 0.496 [0.465, 0.527] | 1000 | 4370.000 | 0.287 | 0.986 | 0.095 | 0.009 | 0 | 3.574 | 10.565 | 5.048 | -0.068 | -0.092 | -0.044 | 46 | 114 | 0.000 |
| first@0.25 | 0.414 [0.384, 0.445] | 1000 | 3491.000 | 0.431 | 0.973 | 0.175 | 0.014 | 0 | 2.746 | 6.447 | 6.261 | -0.150 | -0.177 | -0.123 | 30 | 180 | 0.000 |
| last@0.75 | 0.550 [0.519, 0.581] | 1000 | 5266.000 | 0.141 | 0.979 | 0.076 | 0.009 | 0 | 3.930 | 12.015 | 4.892 | -0.014 | -0.035 | 0.008 | 53 | 67 | 0.235 |
| last@0.5 | 0.505 [0.473, 0.537] | 1000 | 4361.000 | 0.289 | 0.983 | 0.077 | 0.010 | 0 | 3.476 | 8.839 | 5.335 | -0.059 | -0.085 | -0.033 | 59 | 118 | 0.000 |
| last@0.25 | 0.464 [0.432, 0.494] | 1000 | 3490.000 | 0.431 | 0.978 | 0.113 | 0.013 | 0 | 2.893 | 7.758 | 6.147 | -0.100 | -0.130 | -0.071 | 63 | 163 | 0.000 |
| llmlingua2@0.75 | 0.546 [0.516, 0.577] | 1000 | 5027.000 | 0.180 | 0.977 | 0.062 | 0.009 | 0 | 3.987 | 12.120 | 5.248 | -0.018 | -0.036 | 0.000 | 35 | 53 | 0.069 |
| llmlingua2@0.5 | 0.516 [0.484, 0.545] | 1000 | 4160.000 | 0.322 | 0.966 | 0.064 | 0.019 | 0 | 3.093 | 8.569 | 5.957 | -0.048 | -0.070 | -0.026 | 44 | 92 | 0.000 |
| llmlingua2@0.25 | 0.497 [0.465, 0.528] | 1000 | 3374.000 | 0.450 | 0.963 | 0.100 | 0.014 | 0 | 2.516 | 7.003 | 6.936 | -0.067 | -0.092 | -0.043 | 46 | 113 | 0.000 |
| no_desc | 0.344 [0.313, 0.374] | 1000 | 1621.000 | 0.736 | 0.980 | 0.248 | 0.007 | 0 | 1.474 | 3.364 | 10.595 | -0.220 | -0.251 | -0.189 | 42 | 262 | 0.000 |
| vgc@0.95 | 0.573 [0.544, 0.602] | 1000 | 6015.000 | 0.019 | 0.979 | 0.063 | 0.010 | 0 | 4.472 | 13.439 | 4.285 | 0.009 | -0.004 | 0.022 | 26 | 17 | 0.222 |
| vgc@0.9 | 0.573 [0.544, 0.602] | 1000 | 6015.000 | 0.019 | 0.979 | 0.062 | 0.010 | 0 | 4.464 | 11.797 | 5.058 | 0.009 | -0.004 | 0.022 | 26 | 17 | 0.222 |
| vgc@0.8 | 0.563 [0.533, 0.594] | 1000 | 5823.000 | 0.050 | 0.981 | 0.073 | 0.011 | 0 | 4.245 | 11.234 | 4.367 | -0.001 | -0.019 | 0.017 | 41 | 42 | 1.000 |
| vgc@0.7 | 0.563 [0.533, 0.594] | 1000 | 5823.000 | 0.050 | 0.981 | 0.073 | 0.011 | 0 | 4.629 | 11.426 | 4.651 | -0.001 | -0.019 | 0.017 | 41 | 42 | 1.000 |
| vgc@0.5 | 0.477 [0.446, 0.508] | 1000 | 4205.000 | 0.314 | 0.978 | 0.097 | 0.014 | 0 | 3.464 | 7.636 | 5.500 | -0.087 | -0.113 | -0.061 | 49 | 136 | 0.000 |
| bm25top10 | 0.531 [0.501, 0.563] | 1000 | 313.423 | 0.949 | 0.999 | 0.001 | 0.000 | 0 | 0.516 | 0.693 | 27.119 | -0.033 | -0.067 | 0.001 | 135 | 168 | 0.066 |
| bm25top10_vgc_text@0.8 | 0.525 [0.494, 0.557] | 1000 | 298.366 | 0.951 | 0.998 | 0.002 | 0.000 | 0 | 0.500 | 0.665 | 27.777 | -0.039 | -0.073 | -0.005 | 136 | 175 | 0.031 |
| bm25top5 | 0.492 [0.462, 0.524] | 1000 | 155.727 | 0.975 | 0.997 | 0.001 | 0.000 | 0 | 0.604 | 0.843 | 21.981 | -0.072 | -0.106 | -0.038 | 119 | 191 | 0.000 |
| bm25top5_vgc_text@0.8 | 0.490 [0.460, 0.522] | 1000 | 148.970 | 0.976 | 0.994 | 0.001 | 0.000 | 0 | 0.639 | 0.900 | 20.529 | -0.074 | -0.108 | -0.039 | 122 | 196 | 0.000 |
| dense10 | 0.648 [0.619, 0.677] | 1000 | 303.645 | 0.950 | 0.998 | 0.000 | 0.000 | 0 | 0.690 | 1.000 | 20.068 | 0.084 | 0.052 | 0.116 | 175 | 91 | 0.000 |
| dense10_vgc@0.5 | 0.558 [0.527, 0.589] | 1000 | 216.073 | 0.965 | 0.993 | 0.000 | 0.000 | 0 | 0.438 | 0.599 | 31.375 | -0.006 | -0.040 | 0.028 | 148 | 154 | 0.774 |
| dense10_vgc_text@0.8 | 0.636 [0.606, 0.666] | 1000 | 290.235 | 0.953 | 0.997 | 0.000 | 0.000 | 0 | 0.501 | 0.677 | 28.031 | 0.072 | 0.040 | 0.105 | 173 | 101 | 0.000 |
| dense5 | 0.634 [0.604, 0.664] | 1000 | 151.674 | 0.975 | 0.997 | 0.000 | 0.000 | 0 | 0.578 | 0.812 | 23.607 | 0.070 | 0.038 | 0.102 | 170 | 100 | 0.000 |
| dense5_vgc_text@0.8 | 0.621 [0.591, 0.652] | 1000 | 144.299 | 0.976 | 0.994 | 0.000 | 0.000 | 0 | 0.534 | 0.725 | 25.294 | 0.057 | 0.024 | 0.090 | 167 | 110 | 0.001 |
| easytool | 0.590 [0.561, 0.620] | 1000 | 5386.000 | 0.122 | 0.987 | 0.050 | 0.006 | 0 | 0.932 | 1.539 | 18.719 | 0.026 | 0.004 | 0.048 | 74 | 48 | 0.023 |
| inverse@0.5 | 0.461 [0.430, 0.492] | 1000 | 4205.000 | 0.314 | 0.978 | 0.116 | 0.015 | 0 | 0.751 | 1.282 | 29.836 | -0.103 | -0.130 | -0.077 | 46 | 149 | 0.000 |
| inverse@0.8 | 0.556 [0.527, 0.586] | 1000 | 5825.000 | 0.050 | 0.980 | 0.073 | 0.011 | 0 | 0.742 | 1.220 | 32.890 | -0.008 | -0.026 | 0.010 | 38 | 46 | 0.445 |
| inverse@0.95 | 0.563 [0.534, 0.595] | 1000 | 6021.000 | 0.018 | 0.980 | 0.059 | 0.009 | 0 | 0.802 | 1.374 | 27.618 | -0.001 | -0.015 | 0.012 | 24 | 25 | 1.000 |
| opaque_none | 0.503 [0.474, 0.535] | 1000 | 6103.000 | 0.005 | 0.974 | 0.000 | 0.012 | 0 | 1.040 | 1.259 | 25.463 | -0.061 | -0.087 | -0.035 | 58 | 119 | 0.000 |
| opaque_scrub_none | 0.475 [0.446, 0.507] | 1000 | 6136.000 | -0.001 | 0.975 | 0.000 | 0.011 | 0 | 0.572 | 0.647 | 46.897 | -0.089 | -0.117 | -0.062 | 56 | 145 | 0.000 |
| opaque_scrub_vgc@0.5 | 0.223 [0.197, 0.249] | 1000 | 4190.000 | 0.317 | 0.962 | 0.000 | 0.018 | 0 | 0.406 | 0.489 | 41.880 | -0.341 | -0.375 | -0.307 | 41 | 382 | 0.000 |
| opaque_scrub_vgc@0.8 | 0.440 [0.411, 0.472] | 1000 | 5824.000 | 0.050 | 0.978 | 0.000 | 0.012 | 0 | 1.191 | 1.649 | 21.507 | -0.124 | -0.154 | -0.093 | 62 | 186 | 0.000 |
| opaque_scrub_vgc@0.95 | 0.457 [0.427, 0.487] | 1000 | 6018.000 | 0.019 | 0.973 | 0.000 | 0.010 | 0 | 0.514 | 0.621 | 39.855 | -0.107 | -0.136 | -0.078 | 61 | 168 | 0.000 |
| opaque_vgc@0.5 | 0.242 [0.215, 0.270] | 1000 | 4176.000 | 0.319 | 0.959 | 0.000 | 0.020 | 0 | 0.403 | 0.509 | 40.617 | -0.322 | -0.357 | -0.288 | 48 | 370 | 0.000 |
| opaque_vgc@0.8 | 0.448 [0.419, 0.479] | 1000 | 5794.000 | 0.055 | 0.977 | 0.000 | 0.012 | 0 | 1.044 | 1.237 | 26.275 | -0.116 | -0.145 | -0.087 | 57 | 173 | 0.000 |
| opaque_vgc@0.95 | 0.484 [0.453, 0.516] | 1000 | 5986.000 | 0.024 | 0.977 | 0.000 | 0.011 | 0 | 1.002 | 1.295 | 22.437 | -0.080 | -0.108 | -0.052 | 64 | 144 | 0.000 |
| random@0.5_s0 | 0.468 [0.436, 0.499] | 1000 | 4199.000 | 0.315 | 0.980 | 0.099 | 0.013 | 0 | 0.769 | 1.370 | 25.237 | -0.096 | -0.123 | -0.070 | 48 | 144 | 0.000 |
| random@0.5_s1 | 0.467 [0.437, 0.499] | 1000 | 4200.000 | 0.315 | 0.979 | 0.107 | 0.015 | 0 | 0.706 | 1.271 | 28.821 | -0.097 | -0.123 | -0.071 | 45 | 142 | 0.000 |
| random@0.5_s2 | 0.470 [0.439, 0.501] | 1000 | 4206.000 | 0.314 | 0.977 | 0.105 | 0.013 | 0 | 0.630 | 1.112 | 33.574 | -0.094 | -0.120 | -0.068 | 47 | 141 | 0.000 |
| random@0.8_s0 | 0.562 [0.532, 0.593] | 1000 | 5822.000 | 0.051 | 0.981 | 0.074 | 0.012 | 0 | 0.904 | 1.496 | 23.963 | -0.002 | -0.020 | 0.016 | 42 | 44 | 0.914 |
| random@0.8_s1 | 0.575 [0.545, 0.605] | 1000 | 5822.000 | 0.051 | 0.983 | 0.072 | 0.011 | 0 | 0.805 | 1.278 | 33.322 | 0.011 | -0.007 | 0.029 | 48 | 37 | 0.278 |
| random@0.8_s2 | 0.561 [0.530, 0.592] | 1000 | 5820.000 | 0.051 | 0.980 | 0.067 | 0.012 | 0 | 0.834 | 1.435 | 35.162 | -0.003 | -0.021 | 0.015 | 42 | 45 | 0.830 |
| random@0.95_s0 | 0.578 [0.548, 0.608] | 1000 | 6014.000 | 0.019 | 0.979 | 0.062 | 0.010 | 0 | 0.855 | 1.464 | 29.696 | 0.014 | 0.000 | 0.028 | 32 | 18 | 0.065 |
| random@0.95_s1 | 0.580 [0.550, 0.611] | 1000 | 6011.000 | 0.020 | 0.980 | 0.062 | 0.011 | 0 | 0.847 | 1.415 | 27.998 | 0.016 | 0.003 | 0.029 | 29 | 13 | 0.020 |
| random@0.95_s2 | 0.576 [0.547, 0.607] | 1000 | 6010.000 | 0.020 | 0.979 | 0.063 | 0.011 | 0 | 0.843 | 1.484 | 33.074 | 0.012 | -0.002 | 0.026 | 32 | 20 | 0.126 |
| selective_context@0.25 | 0.442 [0.411, 0.473] | 1000 | 3573.000 | 0.417 | 0.970 | 0.132 | 0.015 | 0 | 0.768 | 1.329 | 20.886 | -0.122 | -0.149 | -0.095 | 46 | 168 | 0.000 |
| selective_context@0.5 | 0.500 [0.470, 0.533] | 1000 | 4407.000 | 0.281 | 0.975 | 0.074 | 0.016 | 0 | 0.891 | 1.419 | 19.275 | -0.064 | -0.086 | -0.041 | 37 | 101 | 0.000 |
| selective_context@0.75 | 0.542 [0.512, 0.572] | 1000 | 5289.000 | 0.137 | 0.971 | 0.060 | 0.014 | 0 | 0.929 | 1.495 | 19.660 | -0.022 | -0.041 | -0.003 | 37 | 59 | 0.032 |
| vgc_contrast@0.5 | 0.536 [0.507, 0.568] | 1000 | 5065.000 | 0.174 | 0.985 | 0.074 | 0.007 | 0 | 0.839 | 1.244 | 19.331 | -0.028 | -0.050 | -0.005 | 52 | 80 | 0.018 |
| vgc_contrast@0.8 | 0.578 [0.548, 0.609] | 1000 | 5967.000 | 0.027 | 0.982 | 0.065 | 0.011 | 0 | 0.874 | 1.386 | 19.490 | 0.014 | 0.000 | 0.028 | 32 | 18 | 0.065 |
| vgc_contrast@0.95 | 0.560 [0.531, 0.591] | 1000 | 6066.000 | 0.011 | 0.980 | 0.062 | 0.009 | 0 | 0.821 | 1.321 | 20.301 | -0.004 | -0.016 | 0.008 | 18 | 22 | 0.636 |
| vgc_j70b@0.5 | 0.472 [0.442, 0.502] | 1000 | 3641.000 | 0.406 | 0.981 | 0.109 | 0.012 | 0 | 0.377 | 0.572 | 37.215 | -0.092 | -0.119 | -0.065 | 53 | 145 | 0.000 |
| vgc_j70b@0.8 | 0.570 [0.539, 0.600] | 1000 | 5046.000 | 0.177 | 0.984 | 0.070 | 0.008 | 0 | 0.781 | 1.289 | 28.947 | 0.006 | -0.015 | 0.027 | 59 | 53 | 0.637 |
| vgc_j70b@0.95 | 0.563 [0.534, 0.594] | 1000 | 6123.000 | 0.001 | 0.980 | 0.062 | 0.012 | 0 | 0.762 | 1.239 | 35.530 | -0.001 | -0.010 | 0.009 | 11 | 12 | 1.000 |
| vgc_k3@0.5 | 0.484 [0.454, 0.516] | 1000 | 4365.000 | 0.288 | 0.987 | 0.084 | 0.008 | 0 | 0.760 | 1.329 | 26.977 | -0.080 | -0.105 | -0.055 | 48 | 128 | 0.000 |
| vgc_k3@0.7 | 0.549 [0.519, 0.581] | 1000 | 5605.000 | 0.086 | 0.983 | 0.084 | 0.009 | 0 | 0.848 | 1.413 | 27.954 | -0.015 | -0.037 | 0.007 | 51 | 66 | 0.195 |
| vgc_k3@0.8 | 0.554 [0.525, 0.586] | 1000 | 5853.000 | 0.045 | 0.982 | 0.063 | 0.009 | 0 | 0.825 | 1.434 | 30.631 | -0.010 | -0.028 | 0.008 | 36 | 46 | 0.320 |
| vgc_k3@0.9 | 0.583 [0.554, 0.615] | 1000 | 5983.000 | 0.024 | 0.982 | 0.056 | 0.009 | 0 | 0.819 | 1.335 | 34.402 | 0.019 | 0.006 | 0.032 | 33 | 14 | 0.008 |
| vgc_k3@0.95 | 0.571 [0.542, 0.601] | 1000 | 6049.000 | 0.014 | 0.978 | 0.065 | 0.011 | 0 | 0.955 | 1.661 | 29.188 | 0.007 | -0.005 | 0.019 | 23 | 16 | 0.337 |
| vgc_kind_a | 0.474 [0.444, 0.506] | 1000 | 4205.000 | 0.314 | 0.979 | 0.103 | 0.013 | 0 | 0.805 | 1.384 | 25.520 | -0.090 | -0.116 | -0.064 | 48 | 138 | 0.000 |
| vgc_kind_b | 0.560 [0.529, 0.591] | 1000 | 5823.000 | 0.050 | 0.982 | 0.071 | 0.010 | 0 | 0.725 | 1.228 | 35.715 | -0.004 | -0.022 | 0.014 | 41 | 45 | 0.747 |
| vgc_text_j70b@0.5 | 0.476 [0.446, 0.507] | 1000 | 3641.000 | 0.406 | 0.982 | 0.111 | 0.012 | 0 | 0.383 | 0.565 | 38.144 | -0.088 | -0.115 | -0.062 | 53 | 141 | 0.000 |
| vgc_text_j70b@0.8 | 0.571 [0.540, 0.601] | 1000 | 5046.000 | 0.177 | 0.983 | 0.074 | 0.008 | 0 | 0.458 | 0.700 | 35.821 | 0.007 | -0.014 | 0.028 | 62 | 55 | 0.579 |
| vgc_text_j70b@0.95 | 0.564 [0.535, 0.595] | 1000 | 6123.000 | 0.001 | 0.981 | 0.064 | 0.011 | 0 | 0.499 | 0.720 | 33.389 | 0.000 | -0.009 | 0.009 | 10 | 10 | 1.000 |
| xfer_vgc@0.5 | 0.449 [0.418, 0.481] | 1000 | 3591.000 | 0.414 | 0.979 | 0.142 | 0.014 | 0 | 0.713 | 1.325 | 29.430 | -0.115 | -0.142 | -0.088 | 43 | 158 | 0.000 |
| xfer_vgc@0.8 | 0.579 [0.550, 0.611] | 1000 | 5636.000 | 0.081 | 0.982 | 0.085 | 0.009 | 0 | 0.897 | 1.453 | 26.754 | 0.015 | -0.005 | 0.036 | 62 | 47 | 0.180 |
| xfer_vgc@0.95 | 0.564 [0.535, 0.595] | 1000 | 6057.000 | 0.012 | 0.980 | 0.067 | 0.010 | 0 | 1.515 | 10.251 | 6.872 | 0.000 | -0.013 | 0.013 | 22 | 22 | 1.000 |

## llama3.1_8b-instruct-q8_0 · bfcl

| condition | selection | arguments | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.993 [0.987, 0.998] | 0.895 [0.870, 0.917] | 600 | 266.408 | 0.000 | 1.000 | 0.000 | 0.000 | 0 | 3.522 | 6.435 | 15.040 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.995 [0.988, 1.000] | 0.825 [0.795, 0.853] | 600 | 253.493 | 0.048 | 1.000 | 0.000 | 0.000 | 0 | 3.982 | 6.696 | 13.914 | -0.070 | -0.095 | -0.045 | 11 | 53 | 0.000 |
| first@0.5 | 0.995 [0.988, 1.000] | 0.783 [0.750, 0.815] | 600 | 236.185 | 0.113 | 1.000 | 0.000 | 0.000 | 0 | 3.734 | 6.236 | 14.699 | -0.112 | -0.142 | -0.082 | 11 | 78 | 0.000 |
| first@0.25 | 0.995 [0.988, 1.000] | 0.753 [0.720, 0.787] | 600 | 218.858 | 0.178 | 1.000 | 0.002 | 0.000 | 0 | 3.583 | 5.985 | 15.438 | -0.142 | -0.175 | -0.108 | 17 | 102 | 0.000 |
| last@0.75 | 0.995 [0.988, 1.000] | 0.888 [0.862, 0.913] | 600 | 248.738 | 0.066 | 1.000 | 0.000 | 0.000 | 0 | 3.725 | 6.126 | 14.920 | -0.007 | -0.022 | 0.008 | 8 | 12 | 0.503 |
| last@0.5 | 0.995 [0.988, 1.000] | 0.878 [0.852, 0.903] | 600 | 230.978 | 0.133 | 1.000 | 0.002 | 0.002 | 0 | 3.563 | 6.206 | 15.355 | -0.017 | -0.037 | 0.003 | 13 | 23 | 0.132 |
| last@0.25 | 0.992 [0.983, 0.998] | 0.808 [0.777, 0.840] | 600 | 213.937 | 0.197 | 1.000 | 0.000 | 0.000 | 0 | 3.526 | 5.759 | 15.867 | -0.087 | -0.112 | -0.062 | 8 | 60 | 0.000 |
| llmlingua2@0.75 | 0.993 [0.987, 0.998] | 0.880 [0.853, 0.905] | 600 | 247.063 | 0.073 | 1.000 | 0.000 | 0.000 | 0 | 3.748 | 6.361 | 14.519 | -0.015 | -0.030 | 0.000 | 6 | 15 | 0.078 |
| llmlingua2@0.5 | 0.997 [0.992, 1.000] | 0.830 [0.800, 0.858] | 600 | 231.127 | 0.132 | 1.000 | 0.000 | 0.000 | 0 | 3.969 | 5.994 | 14.467 | -0.065 | -0.092 | -0.038 | 13 | 52 | 0.000 |
| llmlingua2@0.25 | 0.995 [0.988, 1.000] | 0.742 [0.705, 0.777] | 600 | 215.510 | 0.191 | 1.000 | 0.000 | 0.000 | 0 | 3.704 | 5.854 | 15.211 | -0.153 | -0.185 | -0.122 | 11 | 103 | 0.000 |
| no_desc | 0.990 [0.982, 0.997] | 0.717 [0.682, 0.753] | 600 | 164.243 | 0.383 | 1.000 | 0.002 | 0.000 | 0 | 3.447 | 5.358 | 16.206 | -0.178 | -0.213 | -0.143 | 15 | 122 | 0.000 |
| vgc@0.95 | 0.995 [0.988, 1.000] | 0.873 [0.847, 0.898] | 600 | 227.115 | 0.147 | 1.000 | 0.000 | 0.000 | 0 | 3.433 | 5.402 | 16.029 | -0.022 | -0.040 | -0.003 | 10 | 23 | 0.035 |
| vgc@0.9 | 0.995 [0.988, 1.000] | 0.873 [0.847, 0.898] | 600 | 226.890 | 0.148 | 1.000 | 0.000 | 0.000 | 0 | 3.594 | 5.370 | 15.512 | -0.022 | -0.040 | -0.003 | 10 | 23 | 0.035 |
| vgc@0.8 | 0.995 [0.988, 1.000] | 0.852 [0.823, 0.878] | 600 | 214.277 | 0.196 | 1.000 | 0.000 | 0.000 | 0 | 3.440 | 5.385 | 16.331 | -0.043 | -0.067 | -0.022 | 13 | 39 | 0.000 |
| vgc@0.7 | 0.995 [0.988, 1.000] | 0.852 [0.823, 0.878] | 600 | 214.302 | 0.196 | 1.000 | 0.000 | 0.000 | 0 | 3.435 | 5.224 | 16.290 | -0.043 | -0.067 | -0.022 | 13 | 39 | 0.000 |
| vgc@0.5 | 0.993 [0.987, 0.998] | 0.832 [0.800, 0.860] | 600 | 185.538 | 0.304 | 1.000 | 0.002 | 0.000 | 0 | 3.276 | 4.943 | 16.774 | -0.063 | -0.092 | -0.037 | 16 | 54 | 0.000 |
| vgc_text@0.95 | 0.995 [0.988, 1.000] | 0.885 [0.858, 0.907] | 600 | 229.905 | 0.137 | 1.000 | 0.000 | 0.000 | 0 | 3.414 | 5.255 | 16.180 | -0.010 | -0.027 | 0.007 | 10 | 16 | 0.327 |
| vgc_text@0.9 | 0.995 [0.988, 1.000] | 0.885 [0.858, 0.907] | 600 | 229.680 | 0.138 | 1.000 | 0.000 | 0.000 | 0 | 3.663 | 5.698 | 15.080 | -0.010 | -0.027 | 0.007 | 10 | 16 | 0.327 |
| vgc_text@0.8 | 0.995 [0.988, 1.000] | 0.870 [0.842, 0.893] | 600 | 216.952 | 0.186 | 1.000 | 0.000 | 0.000 | 0 | 3.611 | 5.591 | 15.551 | -0.025 | -0.047 | -0.005 | 13 | 28 | 0.028 |
| vgc_text@0.7 | 0.995 [0.988, 1.000] | 0.868 [0.840, 0.892] | 600 | 216.977 | 0.186 | 1.000 | 0.000 | 0.000 | 0 | 3.586 | 5.460 | 15.672 | -0.027 | -0.048 | -0.007 | 13 | 29 | 0.020 |
| vgc_text@0.5 | 0.993 [0.987, 0.998] | 0.850 [0.820, 0.877] | 600 | 188.285 | 0.293 | 1.000 | 0.002 | 0.000 | 0 | 3.367 | 5.142 | 16.430 | -0.045 | -0.070 | -0.020 | 16 | 43 | 0.001 |
| drop_description | 0.993 [0.987, 0.998] | 0.890 [0.865, 0.915] | 600 | 236.127 | 0.114 | 1.000 | 0.002 | 0.000 | 0 | 3.567 | 5.541 | 15.363 | -0.005 | -0.023 | 0.013 | 14 | 17 | 0.720 |
| drop_param_description | 0.993 [0.987, 0.998] | 0.723 [0.688, 0.758] | 600 | 194.525 | 0.270 | 1.000 | 0.000 | 0.002 | 0 | 3.476 | 5.271 | 16.350 | -0.172 | -0.205 | -0.140 | 9 | 112 | 0.000 |
| drop_optional_property | 0.992 [0.983, 0.998] | 0.753 [0.718, 0.787] | 600 | 235.300 | 0.117 | 0.998 | 0.000 | 0.000 | 0 | 3.581 | 5.841 | 15.598 | -0.142 | -0.173 | -0.110 | 11 | 96 | 0.000 |
| drop_enum | 0.993 [0.987, 0.998] | 0.868 [0.842, 0.895] | 600 | 259.938 | 0.024 | 1.000 | 0.000 | 0.000 | 0 | 3.680 | 5.939 | 15.022 | -0.027 | -0.040 | -0.015 | 0 | 16 | 0.000 |
| drop_default | 0.993 [0.987, 0.998] | 0.887 [0.862, 0.910] | 600 | 264.658 | 0.007 | 1.000 | 0.000 | 0.000 | 0 | 3.728 | 6.058 | 14.884 | -0.008 | -0.020 | 0.002 | 3 | 8 | 0.227 |
| easytool | 0.993 [0.987, 0.998] | 0.858 [0.830, 0.885] | 600 | 262.497 | 0.015 | 1.000 | 0.000 | 0.000 | 0 | 1.864 | 3.021 | 28.449 | -0.037 | -0.058 | -0.015 | 11 | 33 | 0.001 |
| inverse@0.5 | 0.995 [0.988, 1.000] | 0.695 [0.660, 0.732] | 600 | 185.278 | 0.305 | 1.000 | 0.000 | 0.000 | 0 | 1.161 | 1.887 | 46.392 | -0.200 | -0.237 | -0.163 | 17 | 137 | 0.000 |
| inverse@0.8 | 0.992 [0.983, 0.998] | 0.750 [0.717, 0.783] | 600 | 214.292 | 0.196 | 1.000 | 0.000 | 0.000 | 0 | 0.937 | 1.443 | 58.396 | -0.145 | -0.178 | -0.112 | 14 | 101 | 0.000 |
| inverse@0.95 | 0.992 [0.983, 0.998] | 0.767 [0.733, 0.800] | 600 | 227.328 | 0.147 | 1.000 | 0.000 | 0.000 | 0 | 1.041 | 1.698 | 53.203 | -0.128 | -0.158 | -0.098 | 8 | 85 | 0.000 |
| opaque_none | 0.997 [0.992, 1.000] | 0.893 [0.868, 0.918] | 600 | 264.785 | 0.006 | 1.000 | 0.000 | 0.000 | 0 | 1.615 | 2.358 | 31.889 | -0.002 | -0.017 | 0.012 | 9 | 10 | 1.000 |
| opaque_scrub_none | 0.997 [0.992, 1.000] | 0.892 [0.867, 0.915] | 600 | 264.882 | 0.006 | 1.000 | 0.000 | 0.000 | 0 | 1.037 | 1.595 | 49.400 | -0.003 | -0.018 | 0.012 | 9 | 11 | 0.824 |
| opaque_scrub_vgc@0.5 | 0.970 [0.955, 0.983] | 0.747 [0.713, 0.782] | 600 | 183.918 | 0.310 | 1.000 | 0.000 | 0.000 | 0 | 0.975 | 1.504 | 52.331 | -0.148 | -0.182 | -0.115 | 13 | 102 | 0.000 |
| opaque_scrub_vgc@0.8 | 0.983 [0.973, 0.993] | 0.817 [0.787, 0.845] | 600 | 212.675 | 0.202 | 1.000 | 0.000 | 0.000 | 0 | 1.316 | 2.096 | 38.636 | -0.078 | -0.107 | -0.052 | 13 | 60 | 0.000 |
| opaque_scrub_vgc@0.95 | 0.987 [0.977, 0.995] | 0.847 [0.818, 0.873] | 600 | 225.545 | 0.153 | 1.000 | 0.000 | 0.000 | 0 | 1.018 | 1.540 | 50.182 | -0.048 | -0.073 | -0.023 | 16 | 45 | 0.000 |
| opaque_vgc@0.5 | 0.968 [0.953, 0.982] | 0.750 [0.717, 0.783] | 600 | 183.915 | 0.310 | 1.000 | 0.000 | 0.000 | 0 | 0.975 | 1.482 | 52.367 | -0.145 | -0.178 | -0.112 | 15 | 102 | 0.000 |
| opaque_vgc@0.8 | 0.985 [0.975, 0.993] | 0.818 [0.787, 0.847] | 600 | 212.653 | 0.202 | 1.000 | 0.000 | 0.000 | 0 | 1.604 | 2.410 | 31.855 | -0.077 | -0.105 | -0.050 | 14 | 60 | 0.000 |
| opaque_vgc@0.95 | 0.985 [0.975, 0.993] | 0.852 [0.823, 0.877] | 600 | 225.492 | 0.154 | 1.000 | 0.000 | 0.000 | 0 | 1.398 | 2.207 | 35.725 | -0.043 | -0.068 | -0.020 | 15 | 41 | 0.001 |
| random@0.5_s0 | 0.995 [0.988, 1.000] | 0.762 [0.727, 0.795] | 600 | 185.712 | 0.303 | 1.000 | 0.000 | 0.000 | 0 | 1.148 | 1.795 | 46.611 | -0.133 | -0.167 | -0.100 | 18 | 98 | 0.000 |
| random@0.5_s1 | 0.990 [0.980, 0.997] | 0.735 [0.700, 0.768] | 600 | 185.402 | 0.304 | 0.998 | 0.000 | 0.000 | 0 | 1.225 | 1.860 | 44.532 | -0.160 | -0.195 | -0.127 | 15 | 111 | 0.000 |
| random@0.5_s2 | 0.990 [0.982, 0.997] | 0.743 [0.710, 0.775] | 600 | 185.763 | 0.303 | 1.000 | 0.002 | 0.000 | 0 | 0.940 | 1.442 | 58.366 | -0.152 | -0.185 | -0.118 | 14 | 105 | 0.000 |
| random@0.8_s0 | 0.995 [0.988, 1.000] | 0.802 [0.770, 0.833] | 600 | 214.055 | 0.197 | 1.000 | 0.000 | 0.000 | 0 | 1.194 | 1.981 | 45.143 | -0.093 | -0.123 | -0.065 | 14 | 70 | 0.000 |
| random@0.8_s1 | 0.992 [0.983, 0.998] | 0.798 [0.767, 0.830] | 600 | 214.530 | 0.195 | 0.998 | 0.000 | 0.000 | 0 | 1.080 | 1.752 | 49.127 | -0.097 | -0.127 | -0.068 | 13 | 71 | 0.000 |
| random@0.8_s2 | 0.993 [0.987, 0.998] | 0.807 [0.775, 0.837] | 600 | 214.430 | 0.195 | 1.000 | 0.000 | 0.000 | 0 | 1.186 | 1.901 | 45.468 | -0.088 | -0.117 | -0.062 | 14 | 67 | 0.000 |
| random@0.95_s0 | 0.995 [0.988, 1.000] | 0.825 [0.795, 0.855] | 600 | 226.977 | 0.148 | 1.000 | 0.000 | 0.000 | 0 | 1.140 | 1.869 | 46.496 | -0.070 | -0.098 | -0.043 | 15 | 57 | 0.000 |
| random@0.95_s1 | 0.992 [0.983, 0.998] | 0.813 [0.782, 0.843] | 600 | 227.165 | 0.147 | 0.998 | 0.000 | 0.000 | 0 | 1.204 | 1.878 | 45.300 | -0.082 | -0.108 | -0.055 | 10 | 59 | 0.000 |
| random@0.95_s2 | 0.993 [0.987, 0.998] | 0.842 [0.812, 0.868] | 600 | 227.335 | 0.147 | 1.000 | 0.000 | 0.000 | 0 | 1.242 | 2.083 | 43.481 | -0.053 | -0.078 | -0.028 | 15 | 47 | 0.000 |
| selective_context@0.25 | 0.993 [0.987, 0.998] | 0.797 [0.765, 0.828] | 600 | 217.932 | 0.182 | 0.998 | 0.000 | 0.003 | 0 | 1.817 | 2.695 | 29.637 | -0.098 | -0.130 | -0.067 | 18 | 77 | 0.000 |
| selective_context@0.5 | 0.997 [0.992, 1.000] | 0.845 [0.815, 0.872] | 600 | 233.392 | 0.124 | 1.000 | 0.000 | 0.000 | 0 | 1.841 | 2.780 | 28.300 | -0.050 | -0.073 | -0.027 | 11 | 41 | 0.000 |
| selective_context@0.75 | 0.995 [0.988, 1.000] | 0.875 [0.847, 0.900] | 600 | 249.172 | 0.065 | 1.000 | 0.000 | 0.000 | 0 | 1.791 | 2.844 | 29.173 | -0.020 | -0.038 | -0.002 | 10 | 22 | 0.050 |
| vgc_j70b@0.5 | 0.993 [0.987, 0.998] | 0.837 [0.808, 0.865] | 600 | 183.613 | 0.311 | 1.000 | 0.002 | 0.000 | 0 | 1.022 | 1.502 | 52.020 | -0.058 | -0.085 | -0.032 | 17 | 52 | 0.000 |
| vgc_j70b@0.8 | 0.992 [0.983, 0.998] | 0.833 [0.803, 0.862] | 600 | 200.470 | 0.248 | 1.000 | 0.002 | 0.000 | 0 | 0.956 | 1.520 | 57.145 | -0.062 | -0.087 | -0.037 | 12 | 49 | 0.000 |
| vgc_j70b@0.95 | 0.995 [0.988, 1.000] | 0.873 [0.847, 0.897] | 600 | 240.537 | 0.097 | 1.000 | 0.000 | 0.000 | 0 | 0.917 | 1.678 | 56.127 | -0.022 | -0.038 | -0.005 | 6 | 19 | 0.015 |
| vgc_k3@0.5 | 0.992 [0.983, 0.998] | 0.828 [0.798, 0.857] | 600 | 188.988 | 0.291 | 1.000 | 0.002 | 0.000 | 0 | 1.130 | 1.702 | 48.474 | -0.067 | -0.093 | -0.042 | 12 | 52 | 0.000 |
| vgc_k3@0.7 | 0.995 [0.988, 1.000] | 0.857 [0.828, 0.882] | 600 | 211.693 | 0.205 | 1.000 | 0.000 | 0.000 | 0 | 1.246 | 1.899 | 44.421 | -0.038 | -0.062 | -0.017 | 12 | 35 | 0.001 |
| vgc_k3@0.8 | 0.995 [0.988, 1.000] | 0.865 [0.837, 0.890] | 600 | 218.130 | 0.181 | 1.000 | 0.000 | 0.000 | 0 | 1.075 | 1.733 | 50.020 | -0.030 | -0.052 | -0.008 | 13 | 31 | 0.010 |
| vgc_k3@0.9 | 0.995 [0.988, 1.000] | 0.877 [0.850, 0.900] | 600 | 226.863 | 0.148 | 1.000 | 0.000 | 0.000 | 0 | 1.117 | 1.946 | 48.238 | -0.018 | -0.037 | 0.000 | 10 | 21 | 0.071 |
| vgc_k3@0.95 | 0.993 [0.987, 0.998] | 0.880 [0.855, 0.903] | 600 | 230.317 | 0.135 | 1.000 | 0.000 | 0.000 | 0 | 1.280 | 2.001 | 42.352 | -0.015 | -0.033 | 0.003 | 11 | 20 | 0.150 |
| vgc_keepstruct@0.5 | 0.993 [0.987, 0.998] | 0.845 [0.815, 0.872] | 600 | 187.607 | 0.296 | 1.000 | 0.002 | 0.000 | 0 | 1.466 | 2.190 | 35.867 | -0.050 | -0.075 | -0.025 | 14 | 44 | 0.000 |
| vgc_keepstruct@0.8 | 0.995 [0.988, 1.000] | 0.867 [0.838, 0.890] | 600 | 216.808 | 0.186 | 1.000 | 0.000 | 0.000 | 0 | 1.385 | 2.113 | 38.268 | -0.028 | -0.050 | -0.008 | 13 | 30 | 0.014 |
| vgc_kind_a | 0.993 [0.987, 0.998] | 0.880 [0.853, 0.903] | 600 | 211.892 | 0.205 | 1.000 | 0.002 | 0.000 | 0 | 1.282 | 2.010 | 41.750 | -0.015 | -0.035 | 0.005 | 15 | 24 | 0.200 |
| vgc_kind_b | 0.995 [0.988, 1.000] | 0.883 [0.857, 0.907] | 600 | 222.835 | 0.164 | 1.000 | 0.000 | 0.000 | 0 | 1.033 | 1.649 | 52.820 | -0.012 | -0.030 | 0.007 | 14 | 21 | 0.311 |
| vgc_text_j70b@0.5 | 0.993 [0.987, 0.998] | 0.847 [0.817, 0.875] | 600 | 186.348 | 0.301 | 1.000 | 0.002 | 0.000 | 0 | 1.021 | 1.509 | 51.733 | -0.048 | -0.075 | -0.023 | 16 | 45 | 0.000 |
| vgc_text_j70b@0.8 | 0.992 [0.983, 0.998] | 0.853 [0.825, 0.878] | 600 | 202.552 | 0.240 | 1.000 | 0.002 | 0.000 | 0 | 1.034 | 1.574 | 51.136 | -0.042 | -0.065 | -0.020 | 11 | 36 | 0.000 |
| vgc_text_j70b@0.95 | 0.995 [0.988, 1.000] | 0.892 [0.867, 0.913] | 600 | 243.398 | 0.086 | 1.000 | 0.000 | 0.000 | 0 | 1.055 | 1.599 | 49.949 | -0.003 | -0.013 | 0.005 | 3 | 5 | 0.727 |
| xfer_vgc@0.5 | 0.992 [0.983, 0.998] | 0.838 [0.808, 0.867] | 600 | 183.473 | 0.311 | 1.000 | 0.002 | 0.000 | 0 | 1.233 | 2.078 | 43.372 | -0.057 | -0.082 | -0.032 | 14 | 48 | 0.000 |
| xfer_vgc@0.8 | 0.997 [0.992, 1.000] | 0.853 [0.825, 0.880] | 600 | 209.190 | 0.215 | 1.000 | 0.000 | 0.000 | 0 | 1.285 | 2.068 | 42.074 | -0.042 | -0.063 | -0.020 | 11 | 36 | 0.000 |
| xfer_vgc@0.95 | 0.993 [0.987, 0.998] | 0.865 [0.835, 0.892] | 600 | 226.662 | 0.149 | 1.000 | 0.000 | 0.000 | 0 | 1.646 | 3.578 | 27.549 | -0.030 | -0.048 | -0.012 | 8 | 26 | 0.003 |
| xfer_vgc_text@0.5 | 0.992 [0.983, 0.998] | 0.842 [0.812, 0.870] | 600 | 185.058 | 0.305 | 1.000 | 0.002 | 0.000 | 0 | 1.067 | 1.627 | 51.212 | -0.053 | -0.078 | -0.030 | 13 | 45 | 0.000 |
| xfer_vgc_text@0.8 | 0.997 [0.992, 1.000] | 0.863 [0.833, 0.888] | 600 | 210.783 | 0.209 | 1.000 | 0.000 | 0.000 | 0 | 1.085 | 1.682 | 49.547 | -0.032 | -0.052 | -0.012 | 10 | 29 | 0.003 |
| xfer_vgc_text@0.95 | 0.993 [0.987, 0.998] | 0.872 [0.843, 0.897] | 600 | 228.468 | 0.142 | 1.000 | 0.000 | 0.000 | 0 | 1.221 | 1.799 | 44.695 | -0.023 | -0.042 | -0.007 | 7 | 21 | 0.013 |

## llama3.1_8b-instruct-q8_0 · rotbench

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.566 [0.491, 0.640] | 0.269 [0.206, 0.337] | 0.223 [0.160, 0.286] | 175 | 1108.817 | 0.000 | 0.949 | 0.000 | 0.137 | 0 | 10.957 | 33.712 | 15.336 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.491 [0.417, 0.566] | 0.223 [0.160, 0.286] | 0.177 [0.126, 0.234] | 175 | 998.309 | 0.100 | 0.943 | 0.000 | 0.109 | 0 | 11.624 | 32.976 | 15.002 | -0.046 | -0.091 | 0.000 | 4 | 12 | 0.077 |
| first@0.5 | 0.497 [0.423, 0.566] | 0.229 [0.171, 0.291] | 0.177 [0.126, 0.234] | 175 | 875.280 | 0.211 | 0.949 | 0.000 | 0.103 | 0 | 10.780 | 29.335 | 15.750 | -0.046 | -0.097 | 0.006 | 6 | 14 | 0.115 |
| first@0.25 | 0.497 [0.423, 0.566] | 0.211 [0.154, 0.274] | 0.154 [0.103, 0.211] | 175 | 755.320 | 0.319 | 0.937 | 0.000 | 0.109 | 0 | 10.632 | 29.497 | 16.269 | -0.069 | -0.126 | -0.017 | 6 | 18 | 0.023 |
| last@0.75 | 0.537 [0.463, 0.611] | 0.234 [0.171, 0.303] | 0.200 [0.143, 0.263] | 175 | 981.857 | 0.115 | 0.937 | 0.000 | 0.120 | 0 | 11.613 | 32.191 | 15.188 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| last@0.5 | 0.526 [0.451, 0.600] | 0.211 [0.154, 0.274] | 0.177 [0.120, 0.234] | 175 | 857.211 | 0.227 | 0.937 | 0.000 | 0.131 | 0 | 11.136 | 31.241 | 16.327 | -0.046 | -0.091 | 0.000 | 5 | 13 | 0.096 |
| last@0.25 | 0.486 [0.417, 0.560] | 0.200 [0.143, 0.263] | 0.160 [0.109, 0.217] | 175 | 735.074 | 0.337 | 0.943 | 0.000 | 0.086 | 0 | 8.724 | 29.853 | 16.506 | -0.063 | -0.120 | -0.006 | 7 | 18 | 0.043 |
| llmlingua2@0.75 | 0.537 [0.463, 0.611] | 0.223 [0.160, 0.286] | 0.183 [0.126, 0.246] | 175 | 980.303 | 0.116 | 0.954 | 0.000 | 0.160 | 0 | 10.864 | 34.934 | 16.012 | -0.040 | -0.086 | 0.006 | 4 | 11 | 0.118 |
| llmlingua2@0.5 | 0.520 [0.446, 0.589] | 0.206 [0.149, 0.269] | 0.177 [0.120, 0.234] | 175 | 854.154 | 0.230 | 0.960 | 0.000 | 0.114 | 0 | 10.353 | 31.189 | 16.168 | -0.046 | -0.097 | 0.006 | 7 | 15 | 0.134 |
| llmlingua2@0.25 | 0.491 [0.417, 0.566] | 0.206 [0.149, 0.269] | 0.154 [0.103, 0.211] | 175 | 726.080 | 0.345 | 0.954 | 0.000 | 0.091 | 0 | 9.393 | 28.086 | 16.516 | -0.069 | -0.120 | -0.017 | 5 | 17 | 0.017 |
| no_desc | 0.474 [0.400, 0.549] | 0.183 [0.131, 0.246] | 0.149 [0.097, 0.200] | 175 | 472.349 | 0.574 | 0.971 | 0.017 | 0.080 | 0 | 8.733 | 26.663 | 17.587 | -0.074 | -0.131 | -0.023 | 6 | 19 | 0.015 |
| vgc@0.95 | 0.531 [0.457, 0.606] | 0.234 [0.171, 0.303] | 0.189 [0.131, 0.251] | 175 | 1017.766 | 0.082 | 0.943 | 0.000 | 0.149 | 0 | 10.083 | 29.276 | 17.091 | -0.034 | -0.069 | 0.000 | 2 | 8 | 0.109 |
| vgc@0.9 | 0.531 [0.457, 0.606] | 0.234 [0.171, 0.303] | 0.189 [0.131, 0.251] | 175 | 1017.766 | 0.082 | 0.943 | 0.000 | 0.143 | 0 | 10.444 | 30.380 | 16.783 | -0.034 | -0.069 | 0.000 | 2 | 8 | 0.109 |
| vgc@0.8 | 0.531 [0.457, 0.606] | 0.229 [0.166, 0.297] | 0.189 [0.131, 0.251] | 175 | 995.777 | 0.102 | 0.937 | 0.000 | 0.131 | 0 | 9.765 | 29.990 | 16.438 | -0.034 | -0.069 | 0.000 | 2 | 8 | 0.109 |
| vgc@0.7 | 0.531 [0.457, 0.606] | 0.229 [0.166, 0.297] | 0.189 [0.131, 0.251] | 175 | 995.777 | 0.102 | 0.937 | 0.000 | 0.137 | 0 | 11.251 | 35.883 | 14.954 | -0.034 | -0.069 | 0.000 | 2 | 8 | 0.109 |
| vgc@0.5 | 0.537 [0.463, 0.611] | 0.251 [0.189, 0.314] | 0.189 [0.131, 0.246] | 175 | 874.177 | 0.212 | 0.960 | 0.000 | 0.109 | 0 | 11.077 | 34.108 | 14.997 | -0.034 | -0.086 | 0.017 | 7 | 13 | 0.263 |
| vgc_text@0.95 | 0.543 [0.469, 0.617] | 0.246 [0.183, 0.314] | 0.200 [0.143, 0.263] | 175 | 1025.440 | 0.075 | 0.949 | 0.000 | 0.143 | 0 | 10.058 | 33.908 | 15.881 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| vgc_text@0.9 | 0.543 [0.469, 0.617] | 0.246 [0.183, 0.314] | 0.200 [0.143, 0.263] | 175 | 1025.440 | 0.075 | 0.949 | 0.000 | 0.143 | 0 | 10.336 | 32.708 | 15.851 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| vgc_text@0.8 | 0.543 [0.469, 0.617] | 0.240 [0.177, 0.309] | 0.200 [0.143, 0.263] | 175 | 1003.451 | 0.095 | 0.937 | 0.000 | 0.160 | 0 | 10.155 | 32.826 | 15.477 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| vgc_text@0.7 | 0.543 [0.469, 0.617] | 0.240 [0.177, 0.309] | 0.200 [0.143, 0.263] | 175 | 1003.451 | 0.095 | 0.937 | 0.000 | 0.160 | 0 | 10.218 | 33.840 | 15.748 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| vgc_text@0.5 | 0.531 [0.457, 0.600] | 0.246 [0.189, 0.314] | 0.189 [0.131, 0.246] | 175 | 882.983 | 0.204 | 0.960 | 0.000 | 0.120 | 0 | 10.692 | 32.045 | 16.074 | -0.034 | -0.086 | 0.017 | 7 | 13 | 0.263 |
| drop_description | 0.509 [0.434, 0.583] | 0.229 [0.166, 0.291] | 0.177 [0.126, 0.240] | 175 | 954.594 | 0.139 | 0.931 | 0.000 | 0.131 | 0 | 10.123 | 33.344 | 16.077 | -0.046 | -0.097 | 0.006 | 6 | 14 | 0.115 |
| drop_param_description | 0.531 [0.457, 0.606] | 0.240 [0.177, 0.303] | 0.200 [0.143, 0.263] | 175 | 628.514 | 0.433 | 0.960 | 0.000 | 0.137 | 0 | 8.975 | 27.426 | 17.851 | -0.023 | -0.074 | 0.029 | 9 | 13 | 0.523 |
| drop_optional_property | 0.531 [0.457, 0.600] | 0.246 [0.183, 0.309] | 0.206 [0.149, 0.263] | 175 | 797.686 | 0.281 | 0.966 | 0.006 | 0.120 | 0 | 10.321 | 28.142 | 16.745 | -0.017 | -0.063 | 0.023 | 6 | 9 | 0.607 |
| easytool | 0.509 [0.434, 0.583] | 0.223 [0.166, 0.286] | 0.194 [0.137, 0.251] | 175 | 979.354 | 0.117 | 0.943 | 0.000 | 0.114 | 0 | 4.322 | 15.956 | 30.365 | -0.029 | -0.074 | 0.017 | 6 | 11 | 0.332 |
| hist_vgc@0.5 | 0.520 [0.446, 0.594] | 0.234 [0.171, 0.297] | 0.189 [0.131, 0.246] | 175 | 893.977 | 0.194 | 0.949 | 0.000 | 0.109 | 0 | 4.453 | 17.044 | 29.907 | -0.034 | -0.080 | 0.011 | 5 | 11 | 0.210 |
| hist_vgc@0.8 | 0.560 [0.486, 0.634] | 0.263 [0.200, 0.331] | 0.217 [0.154, 0.280] | 175 | 1004.994 | 0.094 | 0.937 | 0.006 | 0.131 | 0 | 4.859 | 18.584 | 29.560 | -0.006 | -0.046 | 0.034 | 5 | 6 | 1.000 |
| hist_vgc@0.95 | 0.543 [0.469, 0.617] | 0.246 [0.183, 0.314] | 0.194 [0.137, 0.251] | 175 | 1024.600 | 0.076 | 0.954 | 0.000 | 0.137 | 0 | 4.537 | 18.297 | 27.773 | -0.029 | -0.069 | 0.006 | 3 | 8 | 0.227 |
| hist_vgc_text@0.5 | 0.514 [0.440, 0.589] | 0.246 [0.183, 0.314] | 0.194 [0.137, 0.257] | 175 | 901.977 | 0.187 | 0.954 | 0.000 | 0.131 | 0 | 4.537 | 16.752 | 30.655 | -0.029 | -0.074 | 0.017 | 6 | 11 | 0.332 |
| hist_vgc_text@0.8 | 0.571 [0.497, 0.646] | 0.269 [0.206, 0.337] | 0.229 [0.166, 0.291] | 175 | 1011.863 | 0.087 | 0.949 | 0.000 | 0.131 | 0 | 4.178 | 14.474 | 37.508 | 0.006 | -0.034 | 0.046 | 7 | 6 | 1.000 |
| hist_vgc_text@0.95 | 0.566 [0.491, 0.640] | 0.263 [0.200, 0.331] | 0.206 [0.149, 0.269] | 175 | 1031.469 | 0.070 | 0.949 | 0.006 | 0.120 | 0 | 4.774 | 17.052 | 29.599 | -0.017 | -0.057 | 0.023 | 4 | 7 | 0.549 |
| inverse@0.5 | 0.497 [0.423, 0.571] | 0.211 [0.154, 0.274] | 0.166 [0.114, 0.223] | 175 | 874.663 | 0.211 | 0.949 | 0.000 | 0.114 | 1 | 3.201 | 11.687 | 44.110 | -0.057 | -0.109 | -0.006 | 5 | 15 | 0.041 |
| inverse@0.8 | 0.526 [0.451, 0.600] | 0.257 [0.194, 0.326] | 0.211 [0.154, 0.274] | 175 | 996.703 | 0.101 | 0.954 | 0.000 | 0.091 | 0 | 2.520 | 8.715 | 56.653 | -0.011 | -0.046 | 0.023 | 4 | 6 | 0.754 |
| inverse@0.95 | 0.554 [0.480, 0.629] | 0.257 [0.194, 0.326] | 0.211 [0.154, 0.274] | 175 | 1018.674 | 0.081 | 0.949 | 0.011 | 0.109 | 0 | 2.597 | 9.883 | 50.515 | -0.011 | -0.046 | 0.023 | 4 | 6 | 0.754 |
| random@0.5_s0 | 0.560 [0.486, 0.634] | 0.246 [0.183, 0.309] | 0.211 [0.154, 0.269] | 175 | 875.194 | 0.211 | 0.954 | 0.000 | 0.137 | 0 | 3.365 | 11.580 | 45.581 | -0.011 | -0.063 | 0.040 | 10 | 12 | 0.832 |
| random@0.5_s1 | 0.560 [0.486, 0.634] | 0.251 [0.189, 0.320] | 0.200 [0.143, 0.263] | 175 | 874.109 | 0.212 | 0.949 | 0.006 | 0.160 | 0 | 3.278 | 11.326 | 46.292 | -0.023 | -0.074 | 0.029 | 9 | 13 | 0.523 |
| random@0.5_s2 | 0.543 [0.469, 0.617] | 0.240 [0.183, 0.303] | 0.194 [0.137, 0.257] | 175 | 875.263 | 0.211 | 0.966 | 0.006 | 0.149 | 0 | 2.486 | 9.245 | 54.796 | -0.029 | -0.080 | 0.029 | 9 | 14 | 0.405 |
| random@0.8_s0 | 0.566 [0.491, 0.640] | 0.257 [0.189, 0.326] | 0.206 [0.143, 0.269] | 175 | 996.697 | 0.101 | 0.943 | 0.000 | 0.149 | 0 | 3.375 | 12.077 | 44.647 | -0.017 | -0.057 | 0.023 | 5 | 8 | 0.581 |
| random@0.8_s1 | 0.537 [0.463, 0.611] | 0.240 [0.177, 0.303] | 0.194 [0.137, 0.251] | 175 | 996.663 | 0.101 | 0.954 | 0.000 | 0.126 | 0 | 3.061 | 10.968 | 47.748 | -0.029 | -0.069 | 0.006 | 3 | 8 | 0.227 |
| random@0.8_s2 | 0.537 [0.463, 0.611] | 0.234 [0.171, 0.297] | 0.200 [0.143, 0.263] | 175 | 996.406 | 0.101 | 0.937 | 0.000 | 0.126 | 0 | 2.974 | 11.747 | 44.508 | -0.023 | -0.069 | 0.017 | 5 | 9 | 0.424 |
| random@0.95_s0 | 0.571 [0.497, 0.646] | 0.274 [0.211, 0.343] | 0.229 [0.166, 0.291] | 175 | 1018.291 | 0.082 | 0.954 | 0.006 | 0.120 | 0 | 3.181 | 10.955 | 46.865 | 0.006 | -0.029 | 0.040 | 6 | 5 | 1.000 |
| random@0.95_s1 | 0.526 [0.446, 0.600] | 0.246 [0.183, 0.314] | 0.200 [0.143, 0.263] | 175 | 1018.783 | 0.081 | 0.943 | 0.006 | 0.131 | 0 | 2.960 | 11.596 | 44.840 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| random@0.95_s2 | 0.549 [0.474, 0.623] | 0.257 [0.194, 0.326] | 0.211 [0.149, 0.274] | 175 | 1016.914 | 0.083 | 0.949 | 0.006 | 0.120 | 0 | 3.444 | 13.306 | 41.105 | -0.011 | -0.057 | 0.029 | 6 | 8 | 0.791 |
| selective_context@0.25 | 0.543 [0.463, 0.611] | 0.229 [0.166, 0.291] | 0.177 [0.120, 0.240] | 175 | 774.851 | 0.301 | 0.954 | 0.006 | 0.114 | 0 | 4.734 | 16.518 | 31.882 | -0.046 | -0.097 | 0.006 | 6 | 14 | 0.115 |
| selective_context@0.5 | 0.497 [0.423, 0.577] | 0.171 [0.120, 0.229] | 0.137 [0.086, 0.189] | 175 | 875.234 | 0.211 | 0.971 | 0.000 | 0.160 | 0 | 5.074 | 16.036 | 31.267 | -0.086 | -0.137 | -0.034 | 3 | 18 | 0.001 |
| selective_context@0.75 | 0.531 [0.457, 0.600] | 0.234 [0.171, 0.297] | 0.183 [0.126, 0.240] | 175 | 986.863 | 0.110 | 0.943 | 0.000 | 0.131 | 0 | 5.107 | 19.280 | 27.190 | -0.040 | -0.086 | 0.000 | 4 | 11 | 0.118 |
| vgc_j70b@0.5 | 0.531 [0.457, 0.606] | 0.240 [0.177, 0.303] | 0.189 [0.131, 0.251] | 175 | 868.834 | 0.216 | 0.943 | 0.000 | 0.109 | 0 | 2.785 | 10.384 | 49.335 | -0.034 | -0.086 | 0.017 | 8 | 14 | 0.286 |
| vgc_j70b@0.8 | 0.526 [0.451, 0.600] | 0.223 [0.166, 0.286] | 0.171 [0.120, 0.229] | 175 | 928.663 | 0.162 | 0.960 | 0.000 | 0.120 | 0 | 2.585 | 9.232 | 54.234 | -0.051 | -0.103 | -0.006 | 5 | 14 | 0.064 |
| vgc_j70b@0.95 | 0.583 [0.514, 0.657] | 0.274 [0.211, 0.343] | 0.229 [0.166, 0.291] | 175 | 1054.457 | 0.049 | 0.954 | 0.006 | 0.126 | 0 | 2.677 | 10.071 | 51.444 | 0.006 | -0.034 | 0.046 | 6 | 5 | 1.000 |
| vgc_k3@0.5 | 0.531 [0.463, 0.606] | 0.234 [0.177, 0.303] | 0.189 [0.131, 0.251] | 175 | 885.594 | 0.201 | 0.971 | 0.000 | 0.171 | 0 | 3.091 | 10.667 | 49.232 | -0.034 | -0.086 | 0.017 | 8 | 14 | 0.286 |
| vgc_k3@0.7 | 0.554 [0.480, 0.629] | 0.257 [0.194, 0.326] | 0.200 [0.143, 0.257] | 175 | 995.166 | 0.102 | 0.949 | 0.000 | 0.103 | 0 | 3.383 | 12.162 | 42.550 | -0.023 | -0.063 | 0.011 | 3 | 7 | 0.344 |
| vgc_k3@0.8 | 0.543 [0.469, 0.617] | 0.246 [0.183, 0.314] | 0.200 [0.143, 0.263] | 175 | 1016.297 | 0.083 | 0.937 | 0.006 | 0.120 | 0 | 3.132 | 10.639 | 47.463 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| vgc_k3@0.9 | 0.526 [0.451, 0.600] | 0.251 [0.189, 0.320] | 0.211 [0.154, 0.274] | 175 | 1057.097 | 0.047 | 0.943 | 0.000 | 0.126 | 0 | 3.005 | 11.938 | 44.781 | -0.011 | -0.040 | 0.017 | 2 | 4 | 0.688 |
| vgc_k3@0.95 | 0.554 [0.480, 0.629] | 0.269 [0.206, 0.331] | 0.223 [0.166, 0.286] | 175 | 1062.537 | 0.042 | 0.943 | 0.006 | 0.137 | 0 | 3.419 | 12.971 | 41.723 | 0.000 | -0.034 | 0.034 | 5 | 5 | 1.000 |
| vgc_kind_a | 0.531 [0.457, 0.606] | 0.240 [0.177, 0.303] | 0.177 [0.126, 0.234] | 175 | 955.349 | 0.138 | 0.954 | 0.000 | 0.097 | 0 | 3.036 | 11.548 | 42.814 | -0.046 | -0.091 | 0.000 | 5 | 13 | 0.096 |
| vgc_kind_b | 0.577 [0.497, 0.651] | 0.274 [0.211, 0.343] | 0.223 [0.160, 0.286] | 175 | 1009.651 | 0.089 | 0.937 | 0.000 | 0.154 | 0 | 3.113 | 10.840 | 48.652 | 0.000 | -0.040 | 0.040 | 7 | 7 | 1.000 |
| vgc_text_j70b@0.5 | 0.537 [0.463, 0.611] | 0.257 [0.194, 0.326] | 0.200 [0.143, 0.263] | 175 | 877.640 | 0.208 | 0.943 | 0.006 | 0.091 | 0 | 2.912 | 10.129 | 48.979 | -0.023 | -0.074 | 0.029 | 8 | 12 | 0.503 |
| vgc_text_j70b@0.8 | 0.531 [0.457, 0.606] | 0.223 [0.166, 0.286] | 0.166 [0.114, 0.223] | 175 | 936.337 | 0.156 | 0.960 | 0.000 | 0.166 | 0 | 3.028 | 10.664 | 49.251 | -0.057 | -0.103 | -0.011 | 4 | 14 | 0.031 |
| vgc_text_j70b@0.95 | 0.577 [0.503, 0.646] | 0.269 [0.206, 0.337] | 0.223 [0.166, 0.286] | 175 | 1062.131 | 0.042 | 0.960 | 0.006 | 0.109 | 0 | 3.007 | 10.755 | 47.244 | 0.000 | -0.034 | 0.034 | 5 | 5 | 1.000 |
| xfer_vgc@0.5 | 0.514 [0.440, 0.589] | 0.217 [0.154, 0.280] | 0.171 [0.114, 0.229] | 175 | 831.920 | 0.250 | 0.960 | 0.000 | 0.097 | 0 | 3.187 | 12.835 | 41.378 | -0.051 | -0.103 | 0.000 | 7 | 16 | 0.093 |
| xfer_vgc@0.8 | 0.577 [0.503, 0.651] | 0.286 [0.223, 0.354] | 0.234 [0.177, 0.297] | 175 | 996.514 | 0.101 | 0.954 | 0.006 | 0.143 | 0 | 3.392 | 11.162 | 45.762 | 0.011 | -0.029 | 0.051 | 8 | 6 | 0.791 |
| xfer_vgc@0.95 | 0.566 [0.491, 0.640] | 0.269 [0.206, 0.337] | 0.211 [0.154, 0.274] | 175 | 1020.983 | 0.079 | 0.954 | 0.000 | 0.154 | 0 | 6.442 | 36.550 | 21.162 | -0.011 | -0.051 | 0.029 | 5 | 7 | 0.774 |
| xfer_vgc_text@0.5 | 0.503 [0.429, 0.577] | 0.194 [0.137, 0.257] | 0.160 [0.103, 0.217] | 175 | 852.349 | 0.231 | 0.954 | 0.006 | 0.120 | 0 | 2.830 | 10.989 | 47.550 | -0.063 | -0.120 | -0.006 | 7 | 18 | 0.043 |
| xfer_vgc_text@0.8 | 0.577 [0.503, 0.651] | 0.274 [0.211, 0.343] | 0.217 [0.160, 0.280] | 175 | 1015.571 | 0.084 | 0.960 | 0.000 | 0.177 | 0 | 3.126 | 10.339 | 50.650 | -0.006 | -0.051 | 0.040 | 7 | 8 | 1.000 |
| xfer_vgc_text@0.95 | 0.571 [0.497, 0.646] | 0.280 [0.211, 0.349] | 0.223 [0.166, 0.286] | 175 | 1040.040 | 0.062 | 0.954 | 0.000 | 0.143 | 0 | 3.358 | 11.997 | 44.698 | 0.000 | -0.040 | 0.040 | 6 | 6 | 1.000 |

## llama3.1_8b-instruct-q8_0 · rotbench_noisy

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.478 [0.450, 0.507] | 0.208 [0.184, 0.230] | 0.140 [0.121, 0.160] | 1225 | 1135.073 | 0.000 | 0.960 | 0.031 | 0.129 | 0 | 3.095 | 11.149 | 45.836 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.443 [0.416, 0.470] | 0.185 [0.163, 0.207] | 0.118 [0.099, 0.136] | 1225 | 1022.726 | 0.099 | 0.959 | 0.031 | 0.116 | 0 | 3.212 | 11.527 | 44.440 | -0.023 | -0.038 | -0.008 | 28 | 56 | 0.003 |
| first@0.5 | 0.429 [0.401, 0.456] | 0.176 [0.154, 0.196] | 0.114 [0.096, 0.132] | 1225 | 897.984 | 0.209 | 0.962 | 0.029 | 0.112 | 0 | 2.967 | 10.676 | 46.548 | -0.026 | -0.042 | -0.011 | 32 | 64 | 0.001 |
| first@0.25 | 0.439 [0.411, 0.464] | 0.181 [0.159, 0.202] | 0.122 [0.104, 0.140] | 1225 | 776.926 | 0.316 | 0.963 | 0.026 | 0.116 | 0 | 3.149 | 11.132 | 44.573 | -0.019 | -0.036 | -0.002 | 44 | 67 | 0.036 |
| last@0.75 | 0.438 [0.411, 0.466] | 0.178 [0.155, 0.199] | 0.125 [0.106, 0.143] | 1225 | 1006.617 | 0.113 | 0.959 | 0.040 | 0.134 | 1 | 2.910 | 10.796 | 47.434 | -0.016 | -0.029 | -0.002 | 24 | 43 | 0.027 |
| last@0.5 | 0.429 [0.402, 0.457] | 0.169 [0.148, 0.190] | 0.115 [0.098, 0.133] | 1225 | 880.457 | 0.224 | 0.952 | 0.036 | 0.137 | 0 | 4.759 | 16.237 | 32.658 | -0.025 | -0.039 | -0.011 | 24 | 55 | 0.001 |
| last@0.25 | 0.403 [0.377, 0.431] | 0.162 [0.140, 0.182] | 0.104 [0.088, 0.122] | 1225 | 756.599 | 0.333 | 0.967 | 0.034 | 0.113 | 0 | 2.734 | 10.037 | 48.762 | -0.036 | -0.053 | -0.019 | 34 | 78 | 0.000 |
| llmlingua2@0.75 | 0.470 [0.442, 0.496] | 0.194 [0.171, 0.217] | 0.136 [0.115, 0.155] | 1225 | 1005.254 | 0.114 | 0.953 | 0.034 | 0.137 | 1 | 3.263 | 10.782 | 47.140 | -0.005 | -0.017 | 0.007 | 25 | 31 | 0.504 |
| llmlingua2@0.5 | 0.436 [0.408, 0.464] | 0.170 [0.149, 0.191] | 0.124 [0.106, 0.143] | 1225 | 877.211 | 0.227 | 0.967 | 0.026 | 0.139 | 2 | 3.345 | 11.473 | 44.000 | -0.016 | -0.029 | -0.003 | 25 | 45 | 0.022 |
| llmlingua2@0.25 | 0.428 [0.402, 0.455] | 0.168 [0.148, 0.190] | 0.107 [0.090, 0.124] | 1225 | 747.092 | 0.342 | 0.976 | 0.029 | 0.132 | 0 | 2.893 | 10.312 | 49.359 | -0.033 | -0.049 | -0.018 | 27 | 68 | 0.000 |
| no_desc | 0.364 [0.337, 0.390] | 0.144 [0.124, 0.163] | 0.087 [0.073, 0.104] | 1225 | 490.273 | 0.568 | 0.976 | 0.032 | 0.092 | 1 | 2.624 | 10.590 | 46.583 | -0.053 | -0.070 | -0.036 | 25 | 90 | 0.000 |
| vgc@0.95 | 0.482 [0.454, 0.511] | 0.215 [0.190, 0.238] | 0.148 [0.127, 0.167] | 1225 | 1060.141 | 0.066 | 0.964 | 0.033 | 0.120 | 0 | 3.366 | 11.711 | 42.746 | 0.007 | -0.004 | 0.020 | 33 | 24 | 0.289 |
| vgc@0.9 | 0.478 [0.448, 0.506] | 0.214 [0.189, 0.236] | 0.144 [0.123, 0.164] | 1225 | 1059.817 | 0.066 | 0.959 | 0.035 | 0.127 | 1 | 3.182 | 11.414 | 44.883 | 0.004 | -0.008 | 0.016 | 31 | 26 | 0.597 |
| vgc@0.8 | 0.479 [0.451, 0.508] | 0.212 [0.188, 0.236] | 0.144 [0.124, 0.163] | 1225 | 1041.134 | 0.083 | 0.960 | 0.033 | 0.144 | 0 | 3.308 | 11.668 | 44.215 | 0.004 | -0.009 | 0.017 | 36 | 31 | 0.625 |
| vgc@0.7 | 0.476 [0.447, 0.504] | 0.213 [0.189, 0.236] | 0.144 [0.124, 0.164] | 1225 | 1041.087 | 0.083 | 0.962 | 0.035 | 0.143 | 0 | 3.335 | 11.903 | 43.046 | 0.004 | -0.009 | 0.017 | 36 | 31 | 0.625 |
| vgc@0.5 | 0.439 [0.411, 0.467] | 0.199 [0.177, 0.221] | 0.126 [0.107, 0.144] | 1225 | 915.211 | 0.194 | 0.965 | 0.033 | 0.113 | 1 | 3.048 | 11.695 | 42.932 | -0.015 | -0.029 | 0.000 | 34 | 52 | 0.066 |
| vgc_text@0.95 | 0.478 [0.449, 0.506] | 0.211 [0.188, 0.234] | 0.141 [0.122, 0.161] | 1225 | 1065.925 | 0.061 | 0.959 | 0.034 | 0.122 | 0 | 3.252 | 11.607 | 44.230 | 0.001 | -0.011 | 0.013 | 31 | 30 | 1.000 |
| vgc_text@0.9 | 0.481 [0.452, 0.509] | 0.211 [0.188, 0.233] | 0.141 [0.122, 0.161] | 1225 | 1065.601 | 0.061 | 0.958 | 0.030 | 0.136 | 0 | 3.254 | 11.430 | 44.657 | 0.001 | -0.011 | 0.013 | 28 | 27 | 1.000 |
| vgc_text@0.8 | 0.478 [0.448, 0.505] | 0.219 [0.193, 0.241] | 0.148 [0.127, 0.167] | 1225 | 1046.931 | 0.078 | 0.961 | 0.033 | 0.129 | 0 | 3.274 | 11.376 | 44.062 | 0.007 | -0.006 | 0.021 | 40 | 31 | 0.342 |
| vgc_text@0.7 | 0.481 [0.452, 0.509] | 0.217 [0.193, 0.239] | 0.144 [0.123, 0.163] | 1225 | 1046.884 | 0.078 | 0.961 | 0.032 | 0.131 | 0 | 3.203 | 11.668 | 44.066 | 0.004 | -0.009 | 0.017 | 35 | 30 | 0.620 |
| vgc_text@0.5 | 0.438 [0.411, 0.465] | 0.196 [0.173, 0.218] | 0.121 [0.103, 0.139] | 1225 | 922.181 | 0.188 | 0.965 | 0.033 | 0.131 | 0 | 2.853 | 11.150 | 46.338 | -0.020 | -0.034 | -0.005 | 30 | 54 | 0.012 |
| drop_description | 0.403 [0.376, 0.430] | 0.176 [0.154, 0.198] | 0.116 [0.099, 0.134] | 1225 | 980.850 | 0.136 | 0.958 | 0.033 | 0.148 | 0 | 2.809 | 11.552 | 44.962 | -0.024 | -0.040 | -0.009 | 31 | 61 | 0.002 |
| drop_param_description | 0.469 [0.438, 0.496] | 0.197 [0.174, 0.220] | 0.127 [0.107, 0.144] | 1225 | 646.438 | 0.430 | 0.971 | 0.023 | 0.111 | 0 | 3.140 | 10.916 | 45.827 | -0.014 | -0.028 | 0.000 | 29 | 46 | 0.064 |
| drop_optional_property | 0.479 [0.450, 0.507] | 0.202 [0.179, 0.224] | 0.135 [0.115, 0.153] | 1225 | 823.720 | 0.274 | 0.971 | 0.028 | 0.107 | 0 | 3.029 | 10.881 | 45.269 | -0.006 | -0.016 | 0.005 | 17 | 24 | 0.349 |
| hist_vgc@0.5 | 0.439 [0.412, 0.465] | 0.201 [0.178, 0.223] | 0.135 [0.117, 0.153] | 1225 | 933.920 | 0.177 | 0.963 | 0.036 | 0.114 | 0 | 4.470 | 16.414 | 30.129 | -0.006 | -0.020 | 0.009 | 37 | 44 | 0.505 |
| hist_vgc@0.8 | 0.477 [0.447, 0.504] | 0.216 [0.192, 0.238] | 0.144 [0.124, 0.162] | 1225 | 1049.300 | 0.076 | 0.962 | 0.031 | 0.141 | 0 | 4.589 | 16.292 | 31.550 | 0.003 | -0.009 | 0.016 | 34 | 30 | 0.708 |
| hist_vgc@0.95 | 0.479 [0.450, 0.509] | 0.214 [0.189, 0.237] | 0.141 [0.121, 0.161] | 1225 | 1066.161 | 0.061 | 0.962 | 0.033 | 0.113 | 0 | 4.699 | 16.041 | 31.248 | 0.001 | -0.011 | 0.013 | 28 | 27 | 1.000 |
| hist_vgc_text@0.5 | 0.438 [0.411, 0.464] | 0.193 [0.171, 0.216] | 0.128 [0.110, 0.147] | 1225 | 940.343 | 0.172 | 0.961 | 0.034 | 0.121 | 1 | 4.069 | 15.201 | 32.882 | -0.012 | -0.027 | 0.002 | 35 | 50 | 0.128 |
| hist_vgc_text@0.8 | 0.472 [0.443, 0.500] | 0.206 [0.182, 0.228] | 0.140 [0.120, 0.158] | 1225 | 1054.564 | 0.071 | 0.955 | 0.030 | 0.134 | 0 | 4.558 | 16.742 | 30.653 | -0.001 | -0.014 | 0.012 | 32 | 33 | 1.000 |
| hist_vgc_text@0.95 | 0.482 [0.454, 0.510] | 0.213 [0.189, 0.235] | 0.144 [0.123, 0.162] | 1225 | 1071.411 | 0.056 | 0.957 | 0.032 | 0.127 | 2 | 4.783 | 16.629 | 30.512 | 0.003 | -0.009 | 0.016 | 32 | 28 | 0.699 |
| inverse@0.5 | 0.436 [0.408, 0.464] | 0.170 [0.149, 0.190] | 0.107 [0.090, 0.124] | 1225 | 916.355 | 0.193 | 0.966 | 0.028 | 0.126 | 0 | 2.392 | 9.026 | 56.348 | -0.033 | -0.048 | -0.019 | 22 | 63 | 0.000 |
| inverse@0.8 | 0.470 [0.441, 0.497] | 0.199 [0.176, 0.221] | 0.131 [0.112, 0.150] | 1225 | 1042.273 | 0.082 | 0.958 | 0.031 | 0.118 | 0 | 2.876 | 10.436 | 48.065 | -0.009 | -0.023 | 0.004 | 30 | 41 | 0.235 |
| inverse@0.95 | 0.471 [0.442, 0.500] | 0.192 [0.169, 0.214] | 0.129 [0.110, 0.148] | 1225 | 1061.291 | 0.065 | 0.963 | 0.031 | 0.116 | 1 | 2.533 | 9.531 | 53.760 | -0.011 | -0.024 | 0.002 | 26 | 40 | 0.109 |
| random@0.5_s0 | 0.458 [0.430, 0.486] | 0.188 [0.165, 0.209] | 0.120 [0.101, 0.137] | 1225 | 916.346 | 0.193 | 0.964 | 0.026 | 0.127 | 0 | 2.877 | 10.342 | 48.635 | -0.020 | -0.035 | -0.007 | 26 | 51 | 0.006 |
| random@0.5_s1 | 0.465 [0.438, 0.492] | 0.195 [0.173, 0.217] | 0.131 [0.112, 0.149] | 1225 | 916.350 | 0.193 | 0.967 | 0.029 | 0.126 | 0 | 2.400 | 9.372 | 54.941 | -0.010 | -0.024 | 0.005 | 37 | 49 | 0.235 |
| random@0.5_s2 | 0.460 [0.431, 0.488] | 0.192 [0.169, 0.214] | 0.130 [0.111, 0.148] | 1225 | 916.358 | 0.193 | 0.967 | 0.031 | 0.116 | 0 | 2.582 | 9.508 | 53.761 | -0.011 | -0.025 | 0.004 | 34 | 47 | 0.182 |
| random@0.8_s0 | 0.466 [0.437, 0.495] | 0.205 [0.182, 0.226] | 0.134 [0.114, 0.153] | 1225 | 1042.279 | 0.082 | 0.961 | 0.029 | 0.125 | 1 | 2.624 | 9.792 | 52.267 | -0.007 | -0.019 | 0.006 | 26 | 34 | 0.366 |
| random@0.8_s1 | 0.479 [0.451, 0.507] | 0.207 [0.183, 0.229] | 0.136 [0.117, 0.156] | 1225 | 1042.094 | 0.082 | 0.961 | 0.032 | 0.132 | 1 | 2.658 | 9.527 | 53.048 | -0.004 | -0.018 | 0.009 | 33 | 38 | 0.635 |
| random@0.8_s2 | 0.473 [0.445, 0.502] | 0.203 [0.180, 0.224] | 0.136 [0.117, 0.155] | 1225 | 1042.269 | 0.082 | 0.963 | 0.029 | 0.131 | 0 | 2.643 | 9.620 | 53.099 | -0.004 | -0.016 | 0.008 | 26 | 31 | 0.597 |
| random@0.95_s0 | 0.477 [0.447, 0.505] | 0.211 [0.189, 0.233] | 0.140 [0.119, 0.158] | 1225 | 1060.087 | 0.066 | 0.958 | 0.028 | 0.138 | 2 | 3.318 | 11.463 | 43.941 | -0.001 | -0.013 | 0.011 | 27 | 28 | 1.000 |
| random@0.95_s1 | 0.479 [0.450, 0.506] | 0.203 [0.180, 0.225] | 0.132 [0.113, 0.151] | 1225 | 1061.285 | 0.065 | 0.962 | 0.030 | 0.127 | 0 | 3.072 | 11.061 | 45.387 | -0.008 | -0.020 | 0.003 | 21 | 31 | 0.212 |
| random@0.95_s2 | 0.464 [0.435, 0.491] | 0.202 [0.178, 0.224] | 0.137 [0.118, 0.155] | 1225 | 1061.284 | 0.065 | 0.962 | 0.035 | 0.125 | 0 | 2.807 | 9.696 | 52.259 | -0.003 | -0.015 | 0.008 | 25 | 29 | 0.683 |
| vgc_kind_a | 0.456 [0.427, 0.482] | 0.200 [0.176, 0.222] | 0.135 [0.114, 0.153] | 1225 | 997.291 | 0.121 | 0.960 | 0.035 | 0.130 | 1 | 2.816 | 10.568 | 47.847 | -0.006 | -0.020 | 0.008 | 35 | 42 | 0.494 |
| vgc_kind_b | 0.473 [0.444, 0.501] | 0.216 [0.192, 0.239] | 0.144 [0.124, 0.164] | 1225 | 1053.840 | 0.072 | 0.958 | 0.031 | 0.129 | 0 | 2.507 | 8.948 | 56.295 | 0.004 | -0.008 | 0.017 | 35 | 30 | 0.620 |
| xfer_vgc@0.5 | 0.421 [0.393, 0.448] | 0.185 [0.163, 0.207] | 0.120 [0.101, 0.138] | 1225 | 869.679 | 0.234 | 0.963 | 0.032 | 0.134 | 1 | 2.658 | 10.432 | 49.194 | -0.020 | -0.035 | -0.006 | 32 | 57 | 0.011 |
| xfer_vgc@0.8 | 0.480 [0.451, 0.507] | 0.201 [0.177, 0.222] | 0.136 [0.115, 0.154] | 1225 | 1035.896 | 0.087 | 0.965 | 0.029 | 0.138 | 2 | 2.570 | 9.936 | 53.161 | -0.005 | -0.016 | 0.007 | 24 | 30 | 0.497 |
| xfer_vgc@0.95 | 0.484 [0.456, 0.512] | 0.210 [0.186, 0.233] | 0.143 [0.122, 0.162] | 1225 | 1061.375 | 0.065 | 0.958 | 0.035 | 0.129 | 2 | 2.633 | 9.271 | 55.012 | 0.002 | -0.010 | 0.015 | 30 | 27 | 0.791 |
| xfer_vgc_text@0.5 | 0.422 [0.393, 0.450] | 0.187 [0.165, 0.209] | 0.125 [0.105, 0.144] | 1225 | 885.926 | 0.219 | 0.962 | 0.035 | 0.119 | 2 | 2.380 | 9.338 | 54.794 | -0.016 | -0.031 | 0.000 | 35 | 54 | 0.056 |
| xfer_vgc_text@0.8 | 0.471 [0.442, 0.499] | 0.202 [0.179, 0.223] | 0.140 [0.120, 0.159] | 1225 | 1051.620 | 0.074 | 0.962 | 0.034 | 0.142 | 1 | 2.662 | 9.575 | 54.159 | 0.000 | -0.011 | 0.012 | 27 | 27 | 1.000 |
| xfer_vgc_text@0.95 | 0.475 [0.447, 0.504] | 0.210 [0.186, 0.232] | 0.140 [0.121, 0.160] | 1225 | 1077.099 | 0.051 | 0.957 | 0.035 | 0.138 | 1 | 2.596 | 9.225 | 55.816 | 0.000 | -0.011 | 0.012 | 27 | 27 | 1.000 |

## llama3.3_70b-instruct-q4_K_M · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.675 [0.646, 0.705] | 1000 | 6132.000 | 0.000 | 0.998 | 0.015 | 0.002 | 0 | 1.444 | 2.232 | 10.837 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.655 [0.624, 0.684] | 1000 | 5260.000 | 0.142 | 0.999 | 0.026 | 0.001 | 0 | 1.364 | 2.137 | 11.610 | -0.020 | -0.039 | -0.001 | 36 | 56 | 0.047 |
| first@0.5 | 0.626 [0.598, 0.657] | 1000 | 4370.000 | 0.287 | 0.999 | 0.037 | 0.001 | 0 | 1.264 | 1.943 | 11.299 | -0.049 | -0.070 | -0.028 | 34 | 83 | 0.000 |
| first@0.25 | 0.579 [0.549, 0.609] | 1000 | 3491.000 | 0.431 | 0.997 | 0.042 | 0.002 | 0 | 1.437 | 2.254 | 11.235 | -0.096 | -0.122 | -0.071 | 39 | 135 | 0.000 |
| last@0.75 | 0.657 [0.627, 0.686] | 1000 | 5266.000 | 0.141 | 0.999 | 0.024 | 0.001 | 0 | 1.497 | 2.045 | 10.671 | -0.018 | -0.036 | 0.001 | 35 | 53 | 0.069 |
| last@0.5 | 0.624 [0.595, 0.655] | 1000 | 4361.000 | 0.289 | 0.999 | 0.027 | 0.001 | 0 | 1.346 | 2.046 | 11.485 | -0.051 | -0.075 | -0.028 | 46 | 97 | 0.000 |
| last@0.25 | 0.576 [0.547, 0.607] | 1000 | 3490.000 | 0.431 | 0.997 | 0.043 | 0.003 | 0 | 1.174 | 1.780 | 12.398 | -0.099 | -0.127 | -0.072 | 51 | 150 | 0.000 |
| llmlingua2@0.75 | 0.675 [0.646, 0.704] | 1000 | 5027.000 | 0.180 | 0.997 | 0.023 | 0.003 | 0 | 1.462 | 2.158 | 11.098 | 0.000 | -0.016 | 0.016 | 35 | 35 | 1.000 |
| llmlingua2@0.5 | 0.661 [0.632, 0.691] | 1000 | 4160.000 | 0.322 | 0.998 | 0.020 | 0.002 | 0 | 1.221 | 1.858 | 11.991 | -0.014 | -0.034 | 0.006 | 45 | 59 | 0.202 |
| llmlingua2@0.25 | 0.614 [0.584, 0.645] | 1000 | 3374.000 | 0.450 | 0.998 | 0.030 | 0.002 | 0 | 1.230 | 1.776 | 12.003 | -0.061 | -0.085 | -0.037 | 47 | 108 | 0.000 |
| no_desc | 0.478 [0.447, 0.510] | 1000 | 1621.000 | 0.736 | 0.998 | 0.121 | 0.001 | 0 | 0.977 | 1.500 | 13.744 | -0.197 | -0.228 | -0.166 | 44 | 241 | 0.000 |
| vgc@0.95 | 0.672 [0.643, 0.700] | 1000 | 5958.000 | 0.028 | 0.998 | 0.010 | 0.002 | 0 | 1.425 | 2.187 | 11.360 | -0.003 | -0.017 | 0.011 | 25 | 28 | 0.784 |
| vgc@0.9 | 0.674 [0.645, 0.703] | 1000 | 5958.000 | 0.028 | 0.998 | 0.008 | 0.002 | 0 | 1.464 | 2.205 | 11.321 | -0.001 | -0.015 | 0.013 | 25 | 26 | 1.000 |
| vgc@0.8 | 0.659 [0.631, 0.688] | 1000 | 5647.000 | 0.079 | 0.998 | 0.019 | 0.002 | 0 | 1.443 | 2.240 | 11.599 | -0.016 | -0.035 | 0.003 | 38 | 54 | 0.117 |
| vgc@0.7 | 0.658 [0.629, 0.687] | 1000 | 5647.000 | 0.079 | 0.998 | 0.021 | 0.002 | 0 | 1.459 | 2.168 | 11.332 | -0.017 | -0.036 | 0.002 | 38 | 55 | 0.097 |
| vgc@0.5 | 0.550 [0.520, 0.582] | 1000 | 3832.000 | 0.375 | 0.999 | 0.025 | 0.001 | 0 | 1.293 | 2.002 | 11.679 | -0.125 | -0.152 | -0.098 | 38 | 163 | 0.000 |
| vgc_text@0.95 | 0.668 [0.639, 0.697] | 1000 | 5958.000 | 0.028 | 0.998 | 0.010 | 0.002 | 0 | 1.593 | 2.421 | 10.489 | -0.007 | -0.022 | 0.008 | 24 | 31 | 0.419 |
| vgc_text@0.9 | 0.672 [0.644, 0.701] | 1000 | 5958.000 | 0.028 | 0.998 | 0.012 | 0.002 | 0 | 1.582 | 2.383 | 10.655 | -0.003 | -0.017 | 0.011 | 23 | 26 | 0.775 |
| vgc_text@0.8 | 0.661 [0.632, 0.689] | 1000 | 5647.000 | 0.079 | 0.998 | 0.020 | 0.002 | 0 | 1.468 | 2.357 | 10.688 | -0.014 | -0.033 | 0.005 | 39 | 53 | 0.175 |
| vgc_text@0.7 | 0.660 [0.631, 0.689] | 1000 | 5647.000 | 0.079 | 0.999 | 0.016 | 0.001 | 0 | 1.500 | 2.186 | 10.729 | -0.015 | -0.034 | 0.004 | 40 | 55 | 0.151 |
| vgc_text@0.5 | 0.552 [0.522, 0.583] | 1000 | 3832.000 | 0.375 | 0.998 | 0.026 | 0.002 | 0 | 1.256 | 1.839 | 11.702 | -0.123 | -0.150 | -0.096 | 38 | 161 | 0.000 |
| inverse@0.95 | 0.677 [0.648, 0.706] | 1000 | 5963.000 | 0.028 | 0.998 | 0.010 | 0.002 | 0 | 1.940 | 2.951 | 6.951 | 0.002 | -0.013 | 0.017 | 30 | 28 | 0.896 |
| random@0.5_s0 | 0.558 [0.527, 0.589] | 1000 | 3838.000 | 0.374 | 0.998 | 0.022 | 0.002 | 0 | 1.789 | 2.572 | 7.571 | -0.117 | -0.144 | -0.090 | 44 | 161 | 0.000 |
| random@0.5_s1 | 0.542 [0.511, 0.573] | 1000 | 3828.000 | 0.376 | 0.997 | 0.032 | 0.002 | 0 | 1.738 | 2.469 | 7.622 | -0.133 | -0.160 | -0.106 | 37 | 170 | 0.000 |
| random@0.5_s2 | 0.543 [0.512, 0.574] | 1000 | 3836.000 | 0.374 | 0.998 | 0.024 | 0.002 | 0 | 1.777 | 2.495 | 7.680 | -0.132 | -0.160 | -0.105 | 38 | 170 | 0.000 |
| random@0.8_s0 | 0.668 [0.639, 0.697] | 1000 | 5644.000 | 0.080 | 0.998 | 0.015 | 0.001 | 0 | 1.993 | 2.954 | 6.960 | -0.007 | -0.025 | 0.011 | 40 | 47 | 0.520 |
| random@0.8_s1 | 0.664 [0.636, 0.693] | 1000 | 5647.000 | 0.079 | 0.998 | 0.012 | 0.001 | 0 | 2.057 | 3.102 | 6.966 | -0.011 | -0.031 | 0.009 | 44 | 55 | 0.315 |
| random@0.8_s2 | 0.651 [0.623, 0.680] | 1000 | 5648.000 | 0.079 | 0.998 | 0.015 | 0.002 | 0 | 1.955 | 2.867 | 7.352 | -0.024 | -0.044 | -0.004 | 39 | 63 | 0.022 |
| random@0.95_s0 | 0.667 [0.637, 0.696] | 1000 | 5954.000 | 0.029 | 0.998 | 0.012 | 0.002 | 0 | 2.026 | 3.256 | 6.980 | -0.008 | -0.022 | 0.006 | 21 | 29 | 0.322 |
| random@0.95_s1 | 0.669 [0.640, 0.699] | 1000 | 5954.000 | 0.029 | 0.998 | 0.012 | 0.002 | 0 | 1.988 | 3.250 | 7.048 | -0.006 | -0.020 | 0.007 | 21 | 27 | 0.471 |
| random@0.95_s2 | 0.668 [0.638, 0.698] | 1000 | 5954.000 | 0.029 | 0.998 | 0.010 | 0.002 | 0 | 1.988 | 3.260 | 7.120 | -0.007 | -0.021 | 0.007 | 23 | 30 | 0.410 |

## llama3.3_70b-instruct-q4_K_M · bfcl

| condition | selection | arguments | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.998 [0.995, 1.000] | 0.952 [0.933, 0.968] | 600 | 266.408 | 0.000 | 1.000 | 0.000 | 0.000 | 0 | 3.058 | 5.156 | 13.409 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.995 [0.988, 1.000] | 0.902 [0.877, 0.925] | 600 | 253.493 | 0.048 | 0.998 | 0.000 | 0.000 | 0 | 3.029 | 4.808 | 13.882 | -0.050 | -0.072 | -0.030 | 5 | 35 | 0.000 |
| first@0.5 | 0.992 [0.983, 0.998] | 0.888 [0.863, 0.913] | 600 | 236.185 | 0.113 | 0.997 | 0.000 | 0.000 | 0 | 2.976 | 4.472 | 14.114 | -0.063 | -0.087 | -0.042 | 7 | 45 | 0.000 |
| first@0.25 | 0.990 [0.982, 0.997] | 0.842 [0.812, 0.872] | 600 | 218.858 | 0.178 | 0.995 | 0.000 | 0.000 | 0 | 2.993 | 4.722 | 14.159 | -0.110 | -0.140 | -0.082 | 9 | 75 | 0.000 |
| last@0.75 | 0.998 [0.995, 1.000] | 0.937 [0.917, 0.957] | 600 | 248.738 | 0.066 | 1.000 | 0.000 | 0.000 | 0 | 3.009 | 4.660 | 14.010 | -0.015 | -0.030 | -0.002 | 5 | 14 | 0.064 |
| last@0.5 | 0.997 [0.992, 1.000] | 0.932 [0.912, 0.950] | 600 | 230.978 | 0.133 | 1.000 | 0.000 | 0.000 | 0 | 3.073 | 4.792 | 13.945 | -0.020 | -0.035 | -0.005 | 5 | 17 | 0.017 |
| last@0.25 | 0.992 [0.983, 0.998] | 0.885 [0.858, 0.910] | 600 | 213.937 | 0.197 | 0.997 | 0.000 | 0.000 | 0 | 2.938 | 4.451 | 14.676 | -0.067 | -0.092 | -0.043 | 8 | 48 | 0.000 |
| llmlingua2@0.75 | 0.997 [0.992, 1.000] | 0.957 [0.940, 0.972] | 600 | 247.063 | 0.073 | 0.998 | 0.000 | 0.000 | 0 | 2.985 | 4.600 | 13.887 | 0.005 | -0.005 | 0.017 | 7 | 4 | 0.549 |
| llmlingua2@0.5 | 0.997 [0.992, 1.000] | 0.918 [0.897, 0.940] | 600 | 231.127 | 0.132 | 1.000 | 0.000 | 0.000 | 0 | 2.983 | 4.571 | 14.212 | -0.033 | -0.052 | -0.015 | 6 | 26 | 0.001 |
| llmlingua2@0.25 | 0.992 [0.983, 0.998] | 0.848 [0.820, 0.877] | 600 | 215.510 | 0.191 | 0.997 | 0.000 | 0.002 | 0 | 2.938 | 4.473 | 14.526 | -0.103 | -0.130 | -0.077 | 5 | 67 | 0.000 |
| no_desc | 0.992 [0.983, 0.998] | 0.852 [0.822, 0.880] | 600 | 164.243 | 0.383 | 0.997 | 0.000 | 0.000 | 0 | 2.771 | 4.136 | 15.362 | -0.100 | -0.128 | -0.072 | 12 | 72 | 0.000 |
| vgc@0.95 | 0.997 [0.992, 1.000] | 0.913 [0.888, 0.935] | 600 | 222.055 | 0.166 | 0.998 | 0.000 | 0.000 | 0 | 2.941 | 4.468 | 14.553 | -0.038 | -0.062 | -0.017 | 12 | 35 | 0.001 |
| vgc@0.9 | 0.997 [0.992, 1.000] | 0.913 [0.888, 0.935] | 600 | 221.603 | 0.168 | 0.998 | 0.000 | 0.000 | 0 | 2.944 | 4.509 | 14.366 | -0.038 | -0.062 | -0.017 | 12 | 35 | 0.001 |
| vgc@0.8 | 0.995 [0.988, 1.000] | 0.895 [0.870, 0.918] | 600 | 207.387 | 0.222 | 0.997 | 0.000 | 0.000 | 0 | 2.874 | 4.527 | 14.549 | -0.057 | -0.082 | -0.032 | 13 | 47 | 0.000 |
| vgc@0.7 | 0.997 [0.992, 1.000] | 0.895 [0.870, 0.918] | 600 | 207.233 | 0.222 | 0.998 | 0.000 | 0.000 | 0 | 2.911 | 4.456 | 14.478 | -0.057 | -0.082 | -0.032 | 14 | 48 | 0.000 |
| vgc@0.5 | 0.992 [0.983, 0.998] | 0.868 [0.840, 0.895] | 600 | 180.682 | 0.322 | 0.995 | 0.000 | 0.000 | 0 | 2.813 | 4.276 | 14.945 | -0.083 | -0.112 | -0.057 | 14 | 64 | 0.000 |
| vgc_text@0.95 | 0.998 [0.995, 1.000] | 0.950 [0.932, 0.967] | 600 | 225.467 | 0.154 | 1.000 | 0.000 | 0.000 | 0 | 2.934 | 4.890 | 14.059 | -0.002 | -0.018 | 0.015 | 13 | 14 | 1.000 |
| vgc_text@0.9 | 0.995 [0.988, 1.000] | 0.945 [0.925, 0.963] | 600 | 224.905 | 0.156 | 0.997 | 0.000 | 0.000 | 0 | 2.935 | 4.617 | 14.284 | -0.007 | -0.025 | 0.012 | 13 | 17 | 0.585 |
| vgc_text@0.8 | 0.998 [0.995, 1.000] | 0.938 [0.918, 0.957] | 600 | 210.352 | 0.210 | 1.000 | 0.000 | 0.000 | 0 | 2.910 | 4.541 | 14.416 | -0.013 | -0.033 | 0.007 | 15 | 23 | 0.256 |
| vgc_text@0.7 | 0.995 [0.988, 1.000] | 0.937 [0.917, 0.955] | 600 | 210.198 | 0.211 | 0.997 | 0.000 | 0.000 | 0 | 2.949 | 4.509 | 14.247 | -0.015 | -0.035 | 0.005 | 14 | 23 | 0.188 |
| vgc_text@0.5 | 0.993 [0.987, 0.998] | 0.907 [0.883, 0.930] | 600 | 184.342 | 0.308 | 0.997 | 0.000 | 0.000 | 0 | 2.752 | 4.215 | 15.063 | -0.045 | -0.070 | -0.022 | 15 | 42 | 0.000 |
| random@0.5_s0 | 0.995 [0.988, 1.000] | 0.828 [0.797, 0.858] | 600 | 180.925 | 0.321 | 0.998 | 0.000 | 0.000 | 0 | 4.799 | 7.583 | 8.739 | -0.123 | -0.153 | -0.093 | 10 | 84 | 0.000 |
| random@0.5_s1 | 0.997 [0.992, 1.000] | 0.812 [0.782, 0.845] | 600 | 180.497 | 0.322 | 1.000 | 0.000 | 0.000 | 0 | 4.810 | 7.774 | 8.667 | -0.140 | -0.172 | -0.108 | 10 | 94 | 0.000 |
| random@0.5_s2 | 0.993 [0.985, 0.998] | 0.820 [0.790, 0.852] | 600 | 180.945 | 0.321 | 0.997 | 0.000 | 0.000 | 0 | 4.744 | 7.710 | 8.761 | -0.132 | -0.163 | -0.102 | 10 | 89 | 0.000 |
| random@0.8_s0 | 0.998 [0.995, 1.000] | 0.848 [0.818, 0.875] | 600 | 207.493 | 0.221 | 1.000 | 0.000 | 0.000 | 0 | 5.014 | 8.424 | 8.292 | -0.103 | -0.133 | -0.075 | 11 | 73 | 0.000 |
| random@0.8_s1 | 0.997 [0.992, 1.000] | 0.850 [0.822, 0.878] | 600 | 207.632 | 0.221 | 0.998 | 0.000 | 0.000 | 0 | 4.991 | 8.335 | 8.365 | -0.102 | -0.130 | -0.075 | 9 | 70 | 0.000 |
| random@0.8_s2 | 0.995 [0.988, 1.000] | 0.865 [0.837, 0.892] | 600 | 207.638 | 0.221 | 0.997 | 0.000 | 0.000 | 0 | 4.898 | 8.053 | 8.485 | -0.087 | -0.115 | -0.060 | 10 | 62 | 0.000 |
| random@0.95_s0 | 0.995 [0.988, 1.000] | 0.875 [0.848, 0.902] | 600 | 221.875 | 0.167 | 0.997 | 0.000 | 0.000 | 0 | 5.097 | 8.477 | 8.073 | -0.077 | -0.102 | -0.052 | 9 | 55 | 0.000 |
| random@0.95_s1 | 0.997 [0.992, 1.000] | 0.877 [0.848, 0.902] | 600 | 222.140 | 0.166 | 0.998 | 0.000 | 0.000 | 0 | 5.002 | 8.313 | 8.217 | -0.075 | -0.100 | -0.050 | 9 | 54 | 0.000 |
| random@0.95_s2 | 0.997 [0.992, 1.000] | 0.890 [0.863, 0.915] | 600 | 222.260 | 0.166 | 0.998 | 0.000 | 0.000 | 0 | 5.006 | 8.537 | 8.191 | -0.062 | -0.087 | -0.038 | 10 | 47 | 0.000 |
| vgc_keepstruct@0.5 | 0.992 [0.983, 0.998] | 0.900 [0.875, 0.923] | 600 | 183.068 | 0.313 | 0.995 | 0.000 | 0.000 | 0 | 2.746 | 4.087 | 15.225 | -0.052 | -0.077 | -0.028 | 14 | 45 | 0.000 |
| vgc_keepstruct@0.8 | 0.997 [0.992, 1.000] | 0.937 [0.917, 0.955] | 600 | 209.952 | 0.212 | 0.998 | 0.000 | 0.000 | 0 | 2.870 | 4.393 | 14.804 | -0.015 | -0.035 | 0.005 | 14 | 23 | 0.188 |

## llama3.3_70b-instruct-q4_K_M · rotbench

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.526 [0.451, 0.600] | 0.297 [0.234, 0.366] | 0.269 [0.206, 0.331] | 175 | 1108.817 | 0.000 | 0.806 | 0.000 | 0.006 | 0 | 7.205 | 18.409 | 11.573 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.480 [0.406, 0.554] | 0.269 [0.206, 0.331] | 0.234 [0.171, 0.297] | 175 | 998.309 | 0.100 | 0.789 | 0.000 | 0.006 | 0 | 7.562 | 16.331 | 11.962 | -0.034 | -0.080 | 0.011 | 5 | 11 | 0.210 |
| first@0.5 | 0.434 [0.360, 0.509] | 0.246 [0.183, 0.309] | 0.211 [0.154, 0.269] | 175 | 875.280 | 0.211 | 0.777 | 0.000 | 0.000 | 0 | 6.788 | 20.690 | 12.154 | -0.057 | -0.109 | -0.011 | 5 | 15 | 0.041 |
| first@0.25 | 0.400 [0.326, 0.474] | 0.240 [0.177, 0.309] | 0.200 [0.143, 0.263] | 175 | 755.320 | 0.319 | 0.754 | 0.000 | 0.000 | 0 | 6.611 | 17.085 | 12.810 | -0.069 | -0.126 | -0.017 | 6 | 18 | 0.023 |
| last@0.75 | 0.486 [0.411, 0.554] | 0.274 [0.211, 0.337] | 0.251 [0.189, 0.314] | 175 | 981.857 | 0.115 | 0.783 | 0.000 | 0.011 | 0 | 6.739 | 19.268 | 12.297 | -0.017 | -0.057 | 0.023 | 5 | 8 | 0.581 |
| last@0.5 | 0.446 [0.371, 0.514] | 0.291 [0.223, 0.354] | 0.257 [0.194, 0.320] | 175 | 857.211 | 0.227 | 0.743 | 0.000 | 0.006 | 0 | 6.425 | 16.296 | 12.356 | -0.011 | -0.063 | 0.040 | 9 | 11 | 0.824 |
| last@0.25 | 0.406 [0.331, 0.480] | 0.240 [0.177, 0.303] | 0.206 [0.149, 0.269] | 175 | 735.074 | 0.337 | 0.720 | 0.000 | 0.000 | 0 | 6.455 | 17.304 | 12.675 | -0.063 | -0.114 | -0.011 | 6 | 17 | 0.035 |
| llmlingua2@0.75 | 0.474 [0.400, 0.554] | 0.286 [0.217, 0.354] | 0.246 [0.183, 0.314] | 175 | 980.303 | 0.116 | 0.731 | 0.000 | 0.000 | 0 | 6.950 | 16.456 | 12.117 | -0.023 | -0.057 | 0.011 | 3 | 7 | 0.344 |
| llmlingua2@0.5 | 0.423 [0.349, 0.503] | 0.274 [0.211, 0.343] | 0.234 [0.171, 0.297] | 175 | 854.154 | 0.230 | 0.783 | 0.000 | 0.000 | 0 | 6.842 | 15.870 | 12.256 | -0.034 | -0.086 | 0.017 | 8 | 14 | 0.286 |
| llmlingua2@0.25 | 0.371 [0.297, 0.440] | 0.229 [0.166, 0.291] | 0.189 [0.131, 0.246] | 175 | 726.080 | 0.345 | 0.720 | 0.000 | 0.006 | 0 | 6.547 | 15.118 | 13.182 | -0.080 | -0.131 | -0.029 | 4 | 18 | 0.004 |
| no_desc | 0.394 [0.326, 0.463] | 0.240 [0.177, 0.303] | 0.194 [0.137, 0.251] | 175 | 472.349 | 0.574 | 0.794 | 0.000 | 0.000 | 0 | 5.629 | 13.035 | 14.474 | -0.074 | -0.131 | -0.017 | 6 | 19 | 0.015 |
| vgc@0.95 | 0.463 [0.389, 0.537] | 0.251 [0.189, 0.314] | 0.217 [0.154, 0.280] | 175 | 1019.749 | 0.080 | 0.789 | 0.000 | 0.000 | 0 | 7.034 | 16.635 | 12.225 | -0.051 | -0.097 | -0.011 | 3 | 12 | 0.035 |
| vgc@0.9 | 0.463 [0.389, 0.531] | 0.246 [0.183, 0.309] | 0.211 [0.149, 0.274] | 175 | 1019.657 | 0.080 | 0.794 | 0.000 | 0.006 | 0 | 7.191 | 17.783 | 11.941 | -0.057 | -0.103 | -0.017 | 3 | 13 | 0.021 |
| vgc@0.8 | 0.451 [0.377, 0.526] | 0.234 [0.171, 0.297] | 0.200 [0.143, 0.257] | 175 | 992.320 | 0.105 | 0.766 | 0.000 | 0.006 | 0 | 7.152 | 17.887 | 12.116 | -0.069 | -0.120 | -0.023 | 4 | 16 | 0.012 |
| vgc@0.7 | 0.446 [0.371, 0.514] | 0.229 [0.166, 0.291] | 0.194 [0.137, 0.257] | 175 | 992.851 | 0.105 | 0.777 | 0.000 | 0.011 | 0 | 6.996 | 16.506 | 12.064 | -0.074 | -0.126 | -0.029 | 3 | 16 | 0.004 |
| vgc@0.5 | 0.400 [0.326, 0.474] | 0.263 [0.200, 0.326] | 0.223 [0.166, 0.280] | 175 | 832.217 | 0.249 | 0.737 | 0.000 | 0.006 | 0 | 6.582 | 16.526 | 12.558 | -0.046 | -0.103 | 0.006 | 7 | 15 | 0.134 |
| vgc_text@0.95 | 0.497 [0.417, 0.571] | 0.263 [0.200, 0.326] | 0.229 [0.166, 0.291] | 175 | 1039.429 | 0.063 | 0.811 | 0.000 | 0.006 | 0 | 7.029 | 19.861 | 11.685 | -0.040 | -0.080 | -0.006 | 2 | 9 | 0.065 |
| vgc_text@0.9 | 0.480 [0.411, 0.554] | 0.257 [0.194, 0.326] | 0.217 [0.154, 0.280] | 175 | 1039.189 | 0.063 | 0.806 | 0.000 | 0.006 | 0 | 6.867 | 19.071 | 11.733 | -0.051 | -0.097 | -0.006 | 4 | 13 | 0.049 |
| vgc_text@0.8 | 0.440 [0.366, 0.514] | 0.246 [0.183, 0.309] | 0.211 [0.149, 0.274] | 175 | 1012.000 | 0.087 | 0.749 | 0.000 | 0.011 | 0 | 6.503 | 20.177 | 12.441 | -0.057 | -0.103 | -0.017 | 3 | 13 | 0.021 |
| vgc_text@0.7 | 0.440 [0.371, 0.514] | 0.263 [0.200, 0.326] | 0.223 [0.160, 0.286] | 175 | 1012.531 | 0.087 | 0.766 | 0.000 | 0.011 | 0 | 6.764 | 18.120 | 12.331 | -0.046 | -0.091 | 0.000 | 5 | 13 | 0.096 |
| vgc_text@0.5 | 0.394 [0.320, 0.469] | 0.257 [0.194, 0.320] | 0.217 [0.160, 0.274] | 175 | 851.897 | 0.232 | 0.737 | 0.000 | 0.006 | 0 | 6.273 | 15.921 | 12.779 | -0.051 | -0.103 | 0.000 | 6 | 15 | 0.078 |
| random@0.5_s0 | 0.383 [0.314, 0.457] | 0.234 [0.171, 0.297] | 0.189 [0.131, 0.246] | 175 | 831.629 | 0.250 | 0.749 | 0.000 | 0.011 | 0 | 11.939 | 29.039 | 6.879 | -0.080 | -0.137 | -0.029 | 5 | 19 | 0.007 |
| random@0.5_s1 | 0.400 [0.331, 0.474] | 0.269 [0.200, 0.337] | 0.234 [0.171, 0.297] | 175 | 832.074 | 0.250 | 0.743 | 0.000 | 0.006 | 0 | 12.075 | 31.560 | 6.805 | -0.034 | -0.086 | 0.017 | 7 | 13 | 0.263 |
| random@0.5_s2 | 0.434 [0.354, 0.509] | 0.274 [0.211, 0.337] | 0.229 [0.166, 0.291] | 175 | 833.189 | 0.249 | 0.783 | 0.000 | 0.011 | 0 | 11.553 | 36.187 | 6.960 | -0.040 | -0.086 | 0.006 | 5 | 12 | 0.143 |
| random@0.8_s0 | 0.417 [0.343, 0.491] | 0.229 [0.166, 0.291] | 0.189 [0.131, 0.246] | 175 | 993.137 | 0.104 | 0.760 | 0.000 | 0.011 | 0 | 12.224 | 31.060 | 6.583 | -0.080 | -0.126 | -0.034 | 2 | 16 | 0.001 |
| random@0.8_s1 | 0.457 [0.383, 0.531] | 0.246 [0.189, 0.314] | 0.206 [0.149, 0.263] | 175 | 993.429 | 0.104 | 0.794 | 0.000 | 0.006 | 0 | 12.598 | 35.301 | 6.437 | -0.063 | -0.103 | -0.029 | 1 | 12 | 0.003 |
| random@0.8_s2 | 0.457 [0.383, 0.531] | 0.274 [0.211, 0.343] | 0.229 [0.171, 0.291] | 175 | 992.874 | 0.105 | 0.811 | 0.000 | 0.006 | 0 | 12.308 | 29.255 | 6.458 | -0.040 | -0.080 | 0.000 | 3 | 10 | 0.092 |
| random@0.95_s0 | 0.457 [0.383, 0.531] | 0.257 [0.194, 0.320] | 0.217 [0.154, 0.280] | 175 | 1020.846 | 0.079 | 0.789 | 0.000 | 0.006 | 0 | 12.900 | 40.042 | 6.556 | -0.051 | -0.097 | -0.011 | 3 | 12 | 0.035 |
| random@0.95_s1 | 0.480 [0.406, 0.554] | 0.269 [0.206, 0.337] | 0.229 [0.171, 0.291] | 175 | 1020.720 | 0.079 | 0.811 | 0.000 | 0.011 | 0 | 12.373 | 37.035 | 6.566 | -0.040 | -0.086 | 0.006 | 5 | 12 | 0.143 |
| random@0.95_s2 | 0.491 [0.423, 0.566] | 0.269 [0.206, 0.331] | 0.234 [0.171, 0.297] | 175 | 1020.749 | 0.079 | 0.823 | 0.000 | 0.006 | 0 | 12.793 | 34.320 | 6.438 | -0.034 | -0.080 | 0.011 | 5 | 11 | 0.210 |

## qwen2.5_14b-instruct-q8_0 · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.698 [0.670, 0.726] | 1000 | 6144.000 | 0.000 | 1.000 | 0.013 | 0.000 | 0 | 1.266 | 1.757 | 30.698 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.653 [0.624, 0.682] | 1000 | 5268.000 | 0.143 | 1.000 | 0.012 | 0.000 | 0 | 1.008 | 1.514 | 28.395 | -0.045 | -0.066 | -0.024 | 38 | 83 | 0.000 |
| first@0.5 | 0.620 [0.591, 0.650] | 1000 | 4373.000 | 0.288 | 1.000 | 0.012 | 0.000 | 0 | 0.918 | 1.414 | 24.521 | -0.078 | -0.104 | -0.053 | 45 | 123 | 0.000 |
| first@0.25 | 0.581 [0.551, 0.613] | 1000 | 3491.000 | 0.432 | 1.000 | 0.011 | 0.000 | 0 | 0.901 | 1.423 | 22.895 | -0.117 | -0.143 | -0.091 | 40 | 157 | 0.000 |
| last@0.75 | 0.671 [0.641, 0.701] | 1000 | 5277.000 | 0.141 | 1.000 | 0.006 | 0.000 | 0 | 1.095 | 1.673 | 26.137 | -0.027 | -0.046 | -0.008 | 35 | 62 | 0.008 |
| last@0.5 | 0.627 [0.597, 0.657] | 1000 | 4370.000 | 0.289 | 1.000 | 0.008 | 0.000 | 0 | 1.022 | 1.537 | 25.532 | -0.071 | -0.096 | -0.047 | 41 | 112 | 0.000 |
| last@0.25 | 0.565 [0.534, 0.596] | 1000 | 3494.000 | 0.431 | 1.000 | 0.007 | 0.000 | 0 | 0.927 | 1.392 | 21.079 | -0.133 | -0.161 | -0.105 | 41 | 174 | 0.000 |
| llmlingua2@0.75 | 0.681 [0.653, 0.709] | 1000 | 5039.000 | 0.180 | 1.000 | 0.014 | 0.000 | 0 | 1.070 | 1.553 | 30.324 | -0.017 | -0.034 | 0.000 | 29 | 46 | 0.064 |
| llmlingua2@0.5 | 0.648 [0.619, 0.677] | 1000 | 4167.000 | 0.322 | 1.000 | 0.013 | 0.000 | 0 | 0.854 | 1.276 | 31.513 | -0.050 | -0.070 | -0.030 | 27 | 77 | 0.000 |
| llmlingua2@0.25 | 0.611 [0.580, 0.642] | 1000 | 3381.000 | 0.450 | 1.000 | 0.006 | 0.000 | 0 | 0.744 | 1.219 | 26.366 | -0.087 | -0.112 | -0.062 | 41 | 128 | 0.000 |
| no_desc | 0.503 [0.473, 0.536] | 1000 | 1621.000 | 0.736 | 1.000 | 0.026 | 0.000 | 0 | 0.594 | 1.043 | 25.680 | -0.195 | -0.227 | -0.163 | 54 | 249 | 0.000 |
| vgc@0.95 | 0.676 [0.647, 0.704] | 1000 | 6005.000 | 0.023 | 1.000 | 0.014 | 0.000 | 0 | 1.494 | 2.209 | 12.426 | -0.022 | -0.037 | -0.007 | 18 | 40 | 0.005 |
| vgc@0.9 | 0.680 [0.650, 0.708] | 1000 | 6005.000 | 0.023 | 1.000 | 0.016 | 0.000 | 0 | 1.443 | 1.911 | 13.515 | -0.018 | -0.033 | -0.004 | 19 | 37 | 0.022 |
| vgc@0.8 | 0.675 [0.645, 0.703] | 1000 | 5486.000 | 0.107 | 1.000 | 0.006 | 0.000 | 0 | 1.223 | 1.754 | 13.498 | -0.023 | -0.044 | -0.003 | 42 | 65 | 0.033 |
| vgc@0.7 | 0.680 [0.651, 0.708] | 1000 | 5472.000 | 0.109 | 1.000 | 0.008 | 0.000 | 0 | 1.250 | 1.725 | 13.210 | -0.018 | -0.039 | 0.002 | 45 | 63 | 0.101 |
| vgc@0.5 | 0.580 [0.551, 0.611] | 1000 | 3454.000 | 0.438 | 1.000 | 0.009 | 0.000 | 0 | 0.947 | 1.339 | 15.696 | -0.118 | -0.146 | -0.090 | 47 | 165 | 0.000 |
| vgc_text@0.95 | 0.686 [0.657, 0.713] | 1000 | 6005.000 | 0.023 | 1.000 | 0.016 | 0.000 | 0 | 1.358 | 1.857 | 13.501 | -0.012 | -0.027 | 0.002 | 22 | 34 | 0.141 |
| vgc_text@0.9 | 0.681 [0.652, 0.709] | 1000 | 6005.000 | 0.023 | 1.000 | 0.017 | 0.000 | 0 | 1.403 | 1.873 | 13.633 | -0.017 | -0.032 | -0.002 | 23 | 40 | 0.043 |
| vgc_text@0.8 | 0.674 [0.644, 0.702] | 1000 | 5486.000 | 0.107 | 1.000 | 0.007 | 0.000 | 0 | 1.326 | 1.835 | 13.872 | -0.024 | -0.045 | -0.003 | 43 | 67 | 0.028 |
| vgc_text@0.7 | 0.681 [0.652, 0.709] | 1000 | 5472.000 | 0.109 | 1.000 | 0.007 | 0.000 | 0 | 1.247 | 1.712 | 12.908 | -0.017 | -0.038 | 0.003 | 46 | 63 | 0.125 |
| vgc_text@0.5 | 0.579 [0.550, 0.609] | 1000 | 3454.000 | 0.438 | 1.000 | 0.010 | 0.000 | 0 | 1.009 | 1.437 | 15.708 | -0.119 | -0.147 | -0.091 | 46 | 165 | 0.000 |
| inverse@0.5 | 0.583 [0.553, 0.614] | 1000 | 3456.000 | 0.438 | 1.000 | 0.018 | 0.000 | 0 | 0.955 | 1.297 | 15.268 | -0.115 | -0.143 | -0.088 | 46 | 161 | 0.000 |
| inverse@0.8 | 0.672 [0.642, 0.700] | 1000 | 5487.000 | 0.107 | 1.000 | 0.007 | 0.000 | 0 | 0.794 | 1.131 | 20.583 | -0.026 | -0.046 | -0.006 | 40 | 66 | 0.015 |
| inverse@0.95 | 0.684 [0.655, 0.712] | 1000 | 6006.000 | 0.022 | 1.000 | 0.015 | 0.000 | 0 | 0.820 | 1.154 | 19.529 | -0.014 | -0.029 | 0.001 | 21 | 35 | 0.081 |
| random@0.5_s0 | 0.586 [0.557, 0.616] | 1000 | 3456.000 | 0.438 | 1.000 | 0.015 | 0.000 | 0 | 0.628 | 0.870 | 22.169 | -0.112 | -0.140 | -0.084 | 50 | 162 | 0.000 |
| random@0.5_s1 | 0.580 [0.551, 0.611] | 1000 | 3460.000 | 0.437 | 1.000 | 0.012 | 0.000 | 0 | 0.917 | 1.249 | 20.569 | -0.118 | -0.146 | -0.091 | 47 | 165 | 0.000 |
| random@0.5_s2 | 0.576 [0.547, 0.607] | 1000 | 3460.000 | 0.437 | 1.000 | 0.013 | 0.000 | 0 | 0.821 | 1.200 | 21.412 | -0.122 | -0.149 | -0.094 | 44 | 166 | 0.000 |
| random@0.8_s0 | 0.678 [0.649, 0.706] | 1000 | 5487.000 | 0.107 | 1.000 | 0.006 | 0.000 | 0 | 1.263 | 1.623 | 22.343 | -0.020 | -0.041 | 0.000 | 44 | 64 | 0.067 |
| random@0.8_s1 | 0.668 [0.639, 0.696] | 1000 | 5492.000 | 0.106 | 1.000 | 0.008 | 0.000 | 0 | 1.272 | 1.823 | 13.790 | -0.030 | -0.051 | -0.009 | 41 | 71 | 0.006 |
| random@0.8_s2 | 0.668 [0.638, 0.697] | 1000 | 5487.000 | 0.107 | 1.000 | 0.009 | 0.000 | 0 | 1.255 | 1.797 | 13.126 | -0.030 | -0.051 | -0.009 | 44 | 74 | 0.007 |
| random@0.95_s0 | 0.680 [0.651, 0.708] | 1000 | 6005.000 | 0.023 | 1.000 | 0.015 | 0.000 | 0 | 1.355 | 1.950 | 12.902 | -0.018 | -0.033 | -0.004 | 19 | 37 | 0.022 |
| random@0.95_s1 | 0.682 [0.653, 0.710] | 1000 | 6005.000 | 0.023 | 1.000 | 0.014 | 0.000 | 0 | 1.334 | 1.907 | 13.151 | -0.016 | -0.031 | -0.001 | 22 | 38 | 0.052 |
| random@0.95_s2 | 0.683 [0.654, 0.711] | 1000 | 6007.000 | 0.022 | 1.000 | 0.015 | 0.000 | 0 | 1.353 | 1.898 | 12.730 | -0.015 | -0.029 | -0.001 | 20 | 35 | 0.058 |

## qwen2.5_14b-instruct-q8_0 · bfcl

| condition | selection | arguments | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.997 [0.992, 1.000] | 0.963 [0.948, 0.977] | 600 | 266.803 | 0.000 | 1.000 | 0.000 | 0.000 | 0 | 1.558 | 2.452 | 27.708 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.995 [0.988, 1.000] | 0.917 [0.895, 0.938] | 600 | 253.672 | 0.049 | 1.000 | 0.002 | 0.000 | 0 | 1.299 | 2.009 | 33.581 | -0.047 | -0.068 | -0.027 | 7 | 35 | 0.000 |
| first@0.5 | 0.993 [0.985, 0.998] | 0.883 [0.857, 0.908] | 600 | 236.263 | 0.114 | 1.000 | 0.002 | 0.000 | 0 | 1.289 | 1.935 | 34.049 | -0.080 | -0.105 | -0.057 | 5 | 53 | 0.000 |
| first@0.25 | 0.995 [0.988, 1.000] | 0.847 [0.817, 0.875] | 600 | 218.912 | 0.180 | 1.000 | 0.000 | 0.000 | 0 | 1.531 | 2.467 | 28.997 | -0.117 | -0.145 | -0.090 | 5 | 75 | 0.000 |
| last@0.75 | 0.997 [0.992, 1.000] | 0.962 [0.945, 0.977] | 600 | 249.133 | 0.066 | 1.000 | 0.000 | 0.000 | 0 | 1.452 | 2.523 | 29.373 | -0.002 | -0.015 | 0.012 | 7 | 8 | 1.000 |
| last@0.5 | 0.995 [0.988, 1.000] | 0.960 [0.943, 0.975] | 600 | 231.348 | 0.133 | 0.998 | 0.000 | 0.002 | 0 | 1.506 | 2.446 | 28.767 | -0.003 | -0.018 | 0.012 | 9 | 11 | 0.824 |
| last@0.25 | 0.990 [0.982, 0.997] | 0.885 [0.858, 0.908] | 600 | 214.180 | 0.197 | 0.995 | 0.000 | 0.002 | 0 | 1.453 | 2.222 | 30.555 | -0.078 | -0.103 | -0.055 | 6 | 53 | 0.000 |
| llmlingua2@0.75 | 0.997 [0.992, 1.000] | 0.973 [0.960, 0.985] | 600 | 247.462 | 0.072 | 1.000 | 0.000 | 0.000 | 0 | 1.464 | 2.261 | 29.520 | 0.010 | 0.003 | 0.018 | 6 | 0 | 0.031 |
| llmlingua2@0.5 | 0.993 [0.987, 0.998] | 0.942 [0.923, 0.958] | 600 | 231.520 | 0.132 | 0.997 | 0.000 | 0.003 | 0 | 1.218 | 1.886 | 36.161 | -0.022 | -0.040 | -0.003 | 9 | 22 | 0.029 |
| llmlingua2@0.25 | 0.995 [0.988, 1.000] | 0.843 [0.813, 0.872] | 600 | 215.825 | 0.191 | 1.000 | 0.000 | 0.000 | 0 | 1.227 | 1.908 | 35.691 | -0.120 | -0.150 | -0.090 | 9 | 81 | 0.000 |
| no_desc | 0.992 [0.983, 0.998] | 0.852 [0.825, 0.878] | 600 | 164.297 | 0.384 | 0.998 | 0.002 | 0.000 | 0 | 1.233 | 1.944 | 35.896 | -0.112 | -0.140 | -0.085 | 7 | 74 | 0.000 |
| vgc@0.95 | 0.993 [0.987, 0.998] | 0.890 [0.863, 0.913] | 600 | 220.172 | 0.175 | 0.998 | 0.000 | 0.000 | 0 | 2.072 | 3.192 | 20.551 | -0.073 | -0.095 | -0.052 | 2 | 46 | 0.000 |
| vgc@0.9 | 0.993 [0.987, 0.998] | 0.890 [0.863, 0.913] | 600 | 219.773 | 0.176 | 0.998 | 0.000 | 0.000 | 0 | 2.070 | 3.138 | 20.539 | -0.073 | -0.095 | -0.052 | 2 | 46 | 0.000 |
| vgc@0.8 | 0.992 [0.983, 0.998] | 0.877 [0.850, 0.903] | 600 | 201.177 | 0.246 | 0.997 | 0.002 | 0.000 | 0 | 1.937 | 3.022 | 21.974 | -0.087 | -0.112 | -0.063 | 3 | 55 | 0.000 |
| vgc@0.7 | 0.992 [0.983, 0.998] | 0.878 [0.850, 0.903] | 600 | 201.037 | 0.246 | 0.997 | 0.002 | 0.000 | 0 | 2.068 | 3.144 | 20.595 | -0.085 | -0.110 | -0.062 | 3 | 54 | 0.000 |
| vgc@0.5 | 0.988 [0.978, 0.997] | 0.853 [0.823, 0.880] | 600 | 181.270 | 0.321 | 0.993 | 0.002 | 0.000 | 0 | 1.992 | 3.058 | 21.154 | -0.110 | -0.138 | -0.083 | 6 | 72 | 0.000 |
| vgc_text@0.95 | 0.995 [0.988, 1.000] | 0.940 [0.920, 0.958] | 600 | 223.410 | 0.163 | 1.000 | 0.000 | 0.000 | 0 | 2.054 | 3.209 | 20.564 | -0.023 | -0.038 | -0.010 | 2 | 16 | 0.001 |
| vgc_text@0.9 | 0.995 [0.988, 1.000] | 0.943 [0.925, 0.962] | 600 | 222.938 | 0.164 | 1.000 | 0.000 | 0.000 | 0 | 2.046 | 3.170 | 20.854 | -0.020 | -0.035 | -0.007 | 3 | 15 | 0.008 |
| vgc_text@0.8 | 0.995 [0.988, 1.000] | 0.932 [0.910, 0.950] | 600 | 203.638 | 0.237 | 1.000 | 0.002 | 0.000 | 0 | 2.052 | 3.155 | 20.645 | -0.032 | -0.048 | -0.017 | 3 | 22 | 0.000 |
| vgc_text@0.7 | 0.995 [0.988, 1.000] | 0.930 [0.908, 0.950] | 600 | 203.498 | 0.237 | 1.000 | 0.002 | 0.000 | 0 | 2.008 | 3.131 | 21.310 | -0.033 | -0.050 | -0.018 | 3 | 23 | 0.000 |
| vgc_text@0.5 | 0.993 [0.985, 0.998] | 0.918 [0.897, 0.938] | 600 | 184.105 | 0.310 | 1.000 | 0.002 | 0.000 | 0 | 1.943 | 2.964 | 21.777 | -0.045 | -0.065 | -0.025 | 6 | 33 | 0.000 |
| drop_description | 0.998 [0.995, 1.000] | 0.963 [0.947, 0.977] | 600 | 236.518 | 0.114 | 1.000 | 0.000 | 0.000 | 0 | 2.146 | 3.457 | 19.802 | 0.000 | -0.008 | 0.008 | 4 | 4 | 1.000 |
| drop_param_description | 0.992 [0.983, 0.998] | 0.842 [0.813, 0.868] | 600 | 194.582 | 0.271 | 0.998 | 0.000 | 0.000 | 0 | 2.206 | 3.356 | 19.627 | -0.122 | -0.152 | -0.093 | 5 | 78 | 0.000 |
| drop_optional_property | 0.993 [0.987, 0.998] | 0.872 [0.843, 0.898] | 600 | 235.412 | 0.118 | 0.998 | 0.000 | 0.000 | 0 | 2.208 | 3.378 | 19.356 | -0.092 | -0.117 | -0.068 | 3 | 58 | 0.000 |
| drop_enum | 0.997 [0.992, 1.000] | 0.930 [0.908, 0.950] | 600 | 260.327 | 0.024 | 1.000 | 0.000 | 0.000 | 0 | 2.137 | 3.338 | 19.775 | -0.033 | -0.048 | -0.020 | 0 | 20 | 0.000 |
| drop_default | 0.997 [0.992, 1.000] | 0.953 [0.937, 0.970] | 600 | 265.022 | 0.007 | 1.000 | 0.000 | 0.000 | 0 | 2.170 | 3.303 | 19.692 | -0.010 | -0.020 | -0.002 | 1 | 7 | 0.070 |
| inverse@0.8 | 0.992 [0.983, 0.998] | 0.837 [0.807, 0.865] | 600 | 200.977 | 0.247 | 0.998 | 0.002 | 0.000 | 0 | 1.575 | 2.430 | 27.266 | -0.127 | -0.157 | -0.098 | 5 | 81 | 0.000 |
| inverse@0.95 | 0.993 [0.987, 0.998] | 0.863 [0.835, 0.890] | 600 | 220.395 | 0.174 | 0.998 | 0.000 | 0.000 | 0 | 1.588 | 2.505 | 26.761 | -0.100 | -0.127 | -0.075 | 6 | 66 | 0.000 |
| random@0.5_s0 | 0.990 [0.982, 0.997] | 0.818 [0.787, 0.848] | 600 | 181.420 | 0.320 | 0.997 | 0.002 | 0.000 | 0 | 1.535 | 2.428 | 27.944 | -0.145 | -0.175 | -0.117 | 4 | 91 | 0.000 |
| random@0.5_s1 | 0.992 [0.983, 0.998] | 0.807 [0.775, 0.837] | 600 | 181.280 | 0.321 | 0.997 | 0.002 | 0.000 | 0 | 1.644 | 2.503 | 27.005 | -0.157 | -0.188 | -0.127 | 5 | 99 | 0.000 |
| random@0.5_s2 | 0.990 [0.982, 0.997] | 0.818 [0.787, 0.848] | 600 | 181.517 | 0.320 | 0.997 | 0.002 | 0.000 | 0 | 1.598 | 2.360 | 27.738 | -0.145 | -0.177 | -0.115 | 6 | 93 | 0.000 |
| random@0.8_s0 | 0.993 [0.987, 0.998] | 0.860 [0.830, 0.887] | 600 | 201.427 | 0.245 | 0.998 | 0.002 | 0.000 | 0 | 1.659 | 2.602 | 26.465 | -0.103 | -0.130 | -0.078 | 4 | 66 | 0.000 |
| random@0.8_s1 | 0.998 [0.995, 1.000] | 0.852 [0.823, 0.878] | 600 | 201.413 | 0.245 | 1.000 | 0.000 | 0.000 | 0 | 2.072 | 3.302 | 20.453 | -0.112 | -0.138 | -0.085 | 4 | 71 | 0.000 |
| random@0.8_s2 | 0.993 [0.987, 0.998] | 0.842 [0.812, 0.870] | 600 | 201.437 | 0.245 | 0.998 | 0.002 | 0.000 | 0 | 2.053 | 3.337 | 20.424 | -0.122 | -0.150 | -0.095 | 3 | 76 | 0.000 |
| random@0.95_s0 | 0.995 [0.988, 1.000] | 0.887 [0.860, 0.912] | 600 | 220.438 | 0.174 | 0.998 | 0.000 | 0.000 | 0 | 2.103 | 3.306 | 20.202 | -0.077 | -0.102 | -0.053 | 5 | 51 | 0.000 |
| random@0.95_s1 | 0.998 [0.995, 1.000] | 0.875 [0.848, 0.900] | 600 | 220.113 | 0.175 | 1.000 | 0.000 | 0.000 | 0 | 2.109 | 3.418 | 20.305 | -0.088 | -0.113 | -0.065 | 4 | 57 | 0.000 |
| random@0.95_s2 | 0.995 [0.988, 1.000] | 0.892 [0.865, 0.915] | 600 | 220.430 | 0.174 | 0.998 | 0.000 | 0.000 | 0 | 2.097 | 3.337 | 20.238 | -0.072 | -0.095 | -0.050 | 4 | 47 | 0.000 |
| vgc_keepstruct@0.5 | 0.995 [0.988, 1.000] | 0.918 [0.897, 0.938] | 600 | 183.367 | 0.313 | 1.000 | 0.002 | 0.000 | 0 | 2.085 | 3.193 | 20.522 | -0.045 | -0.065 | -0.025 | 6 | 33 | 0.000 |
| vgc_keepstruct@0.8 | 0.995 [0.988, 1.000] | 0.930 [0.908, 0.950] | 600 | 203.387 | 0.238 | 1.000 | 0.002 | 0.000 | 0 | 2.068 | 3.132 | 20.722 | -0.033 | -0.050 | -0.018 | 3 | 23 | 0.000 |
| vgc_kind_b | 0.997 [0.992, 1.000] | 0.945 [0.927, 0.962] | 600 | 211.318 | 0.208 | 1.000 | 0.000 | 0.000 | 0 | 2.051 | 3.222 | 20.523 | -0.018 | -0.033 | -0.003 | 5 | 16 | 0.027 |

## qwen2.5_14b-instruct-q8_0 · rotbench

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.680 [0.611, 0.749] | 0.440 [0.371, 0.514] | 0.360 [0.291, 0.434] | 175 | 1117.240 | 0.000 | 0.994 | 0.011 | 0.006 | 0 | 3.021 | 9.940 | 23.527 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.640 [0.571, 0.714] | 0.371 [0.303, 0.446] | 0.291 [0.223, 0.360] | 175 | 1003.177 | 0.102 | 0.989 | 0.006 | 0.006 | 0 | 2.814 | 8.214 | 26.219 | -0.069 | -0.131 | -0.011 | 9 | 21 | 0.043 |
| first@0.5 | 0.640 [0.571, 0.714] | 0.389 [0.320, 0.457] | 0.320 [0.251, 0.389] | 175 | 877.994 | 0.214 | 0.989 | 0.000 | 0.011 | 0 | 2.682 | 8.837 | 28.025 | -0.040 | -0.097 | 0.017 | 10 | 17 | 0.248 |
| first@0.25 | 0.600 [0.526, 0.674] | 0.400 [0.326, 0.474] | 0.331 [0.263, 0.400] | 175 | 756.434 | 0.323 | 0.989 | 0.000 | 0.011 | 0 | 2.731 | 10.003 | 26.118 | -0.029 | -0.091 | 0.034 | 13 | 18 | 0.473 |
| last@0.75 | 0.680 [0.611, 0.749] | 0.434 [0.366, 0.509] | 0.343 [0.274, 0.411] | 175 | 989.320 | 0.114 | 0.989 | 0.006 | 0.011 | 0 | 2.806 | 9.634 | 25.471 | -0.017 | -0.074 | 0.040 | 11 | 14 | 0.690 |
| last@0.5 | 0.640 [0.571, 0.714] | 0.411 [0.343, 0.486] | 0.326 [0.263, 0.394] | 175 | 862.989 | 0.228 | 0.977 | 0.006 | 0.023 | 0 | 2.612 | 9.948 | 26.660 | -0.034 | -0.103 | 0.034 | 15 | 21 | 0.405 |
| last@0.25 | 0.640 [0.571, 0.714] | 0.406 [0.331, 0.480] | 0.314 [0.246, 0.389] | 175 | 738.629 | 0.339 | 0.983 | 0.011 | 0.011 | 0 | 2.623 | 9.187 | 26.568 | -0.046 | -0.114 | 0.017 | 13 | 21 | 0.229 |
| llmlingua2@0.75 | 0.657 [0.589, 0.726] | 0.417 [0.349, 0.491] | 0.349 [0.280, 0.423] | 175 | 988.389 | 0.115 | 0.983 | 0.006 | 0.017 | 0 | 2.803 | 9.912 | 26.311 | -0.011 | -0.063 | 0.040 | 10 | 12 | 0.832 |
| llmlingua2@0.5 | 0.651 [0.583, 0.726] | 0.377 [0.309, 0.446] | 0.309 [0.246, 0.377] | 175 | 860.914 | 0.229 | 0.971 | 0.000 | 0.029 | 0 | 2.291 | 7.835 | 31.323 | -0.051 | -0.103 | 0.000 | 7 | 16 | 0.093 |
| llmlingua2@0.25 | 0.634 [0.566, 0.709] | 0.383 [0.314, 0.457] | 0.320 [0.251, 0.389] | 175 | 729.400 | 0.347 | 0.989 | 0.000 | 0.006 | 0 | 2.218 | 7.155 | 32.779 | -0.040 | -0.103 | 0.017 | 11 | 18 | 0.265 |
| no_desc | 0.623 [0.549, 0.691] | 0.451 [0.377, 0.526] | 0.354 [0.280, 0.429] | 175 | 472.531 | 0.577 | 0.989 | 0.000 | 0.006 | 0 | 2.288 | 8.086 | 29.946 | -0.006 | -0.080 | 0.063 | 20 | 21 | 1.000 |
| vgc@0.95 | 0.669 [0.600, 0.737] | 0.440 [0.371, 0.514] | 0.354 [0.286, 0.423] | 175 | 1046.069 | 0.064 | 0.983 | 0.006 | 0.011 | 0 | 4.148 | 15.255 | 15.872 | -0.006 | -0.051 | 0.040 | 7 | 8 | 1.000 |
| vgc@0.9 | 0.674 [0.606, 0.743] | 0.440 [0.371, 0.514] | 0.360 [0.291, 0.434] | 175 | 1045.680 | 0.064 | 1.000 | 0.006 | 0.000 | 0 | 4.145 | 13.062 | 16.469 | 0.000 | -0.046 | 0.046 | 8 | 8 | 1.000 |
| vgc@0.8 | 0.663 [0.594, 0.737] | 0.389 [0.320, 0.463] | 0.314 [0.246, 0.389] | 175 | 992.709 | 0.111 | 0.989 | 0.006 | 0.006 | 0 | 3.903 | 14.338 | 17.497 | -0.046 | -0.097 | 0.006 | 7 | 15 | 0.134 |
| vgc@0.7 | 0.663 [0.594, 0.737] | 0.394 [0.331, 0.469] | 0.326 [0.257, 0.400] | 175 | 992.709 | 0.111 | 0.977 | 0.006 | 0.017 | 0 | 4.234 | 16.030 | 16.315 | -0.034 | -0.091 | 0.023 | 10 | 16 | 0.327 |
| vgc@0.5 | 0.651 [0.583, 0.720] | 0.389 [0.320, 0.463] | 0.320 [0.251, 0.389] | 175 | 829.800 | 0.257 | 0.977 | 0.000 | 0.017 | 0 | 3.663 | 15.337 | 18.239 | -0.040 | -0.097 | 0.017 | 9 | 16 | 0.230 |
| vgc_text@0.95 | 0.674 [0.611, 0.743] | 0.423 [0.354, 0.497] | 0.349 [0.286, 0.423] | 175 | 1071.766 | 0.041 | 0.994 | 0.011 | 0.000 | 0 | 4.382 | 14.533 | 15.468 | -0.011 | -0.051 | 0.029 | 6 | 8 | 0.791 |
| vgc_text@0.9 | 0.674 [0.606, 0.743] | 0.440 [0.371, 0.514] | 0.354 [0.291, 0.423] | 175 | 1071.377 | 0.041 | 0.994 | 0.011 | 0.006 | 0 | 3.993 | 13.165 | 16.476 | -0.006 | -0.051 | 0.040 | 7 | 8 | 1.000 |
| vgc_text@0.8 | 0.680 [0.611, 0.749] | 0.429 [0.360, 0.503] | 0.354 [0.286, 0.429] | 175 | 1018.406 | 0.088 | 0.994 | 0.006 | 0.000 | 0 | 4.338 | 14.600 | 15.535 | -0.006 | -0.051 | 0.040 | 9 | 10 | 1.000 |
| vgc_text@0.7 | 0.697 [0.629, 0.766] | 0.434 [0.366, 0.509] | 0.354 [0.286, 0.423] | 175 | 1018.406 | 0.088 | 0.983 | 0.006 | 0.011 | 0 | 3.997 | 12.835 | 17.142 | -0.006 | -0.057 | 0.051 | 11 | 12 | 1.000 |
| vgc_text@0.5 | 0.640 [0.566, 0.709] | 0.377 [0.309, 0.451] | 0.309 [0.240, 0.377] | 175 | 856.297 | 0.234 | 0.977 | 0.000 | 0.017 | 0 | 3.780 | 14.750 | 18.278 | -0.051 | -0.103 | 0.000 | 7 | 16 | 0.093 |
| inverse@0.8 | 0.657 [0.589, 0.726] | 0.440 [0.371, 0.514] | 0.337 [0.269, 0.406] | 175 | 993.697 | 0.111 | 0.989 | 0.006 | 0.006 | 0 | 3.295 | 9.451 | 20.493 | -0.023 | -0.069 | 0.023 | 6 | 10 | 0.454 |
| inverse@0.95 | 0.646 [0.571, 0.714] | 0.429 [0.360, 0.503] | 0.331 [0.263, 0.400] | 175 | 1047.103 | 0.063 | 0.983 | 0.011 | 0.011 | 0 | 3.300 | 9.948 | 20.756 | -0.029 | -0.069 | 0.011 | 4 | 9 | 0.267 |
| random@0.5_s0 | 0.651 [0.577, 0.720] | 0.423 [0.354, 0.497] | 0.337 [0.269, 0.406] | 175 | 829.857 | 0.257 | 0.989 | 0.000 | 0.006 | 0 | 3.068 | 11.094 | 22.373 | -0.023 | -0.074 | 0.029 | 9 | 13 | 0.523 |
| random@0.5_s1 | 0.617 [0.549, 0.691] | 0.406 [0.337, 0.480] | 0.309 [0.240, 0.377] | 175 | 829.657 | 0.257 | 0.977 | 0.006 | 0.017 | 0 | 3.096 | 12.662 | 21.182 | -0.051 | -0.114 | 0.006 | 10 | 19 | 0.136 |
| random@0.5_s2 | 0.611 [0.543, 0.686] | 0.383 [0.314, 0.457] | 0.314 [0.246, 0.383] | 175 | 830.463 | 0.257 | 0.971 | 0.006 | 0.023 | 0 | 3.072 | 11.278 | 22.276 | -0.046 | -0.109 | 0.011 | 10 | 18 | 0.185 |
| random@0.8_s0 | 0.657 [0.589, 0.726] | 0.429 [0.360, 0.503] | 0.314 [0.251, 0.383] | 175 | 993.651 | 0.111 | 0.989 | 0.006 | 0.011 | 0 | 3.326 | 13.139 | 20.658 | -0.046 | -0.109 | 0.017 | 11 | 19 | 0.200 |
| random@0.8_s1 | 0.674 [0.606, 0.743] | 0.446 [0.371, 0.526] | 0.354 [0.291, 0.429] | 175 | 993.354 | 0.111 | 0.994 | 0.006 | 0.000 | 0 | 4.358 | 16.301 | 15.195 | -0.006 | -0.057 | 0.046 | 9 | 10 | 1.000 |
| random@0.8_s2 | 0.651 [0.583, 0.726] | 0.429 [0.360, 0.503] | 0.349 [0.286, 0.423] | 175 | 993.623 | 0.111 | 0.989 | 0.006 | 0.011 | 0 | 4.284 | 12.816 | 16.505 | -0.011 | -0.063 | 0.040 | 9 | 11 | 0.824 |
| random@0.95_s0 | 0.674 [0.606, 0.743] | 0.423 [0.354, 0.497] | 0.337 [0.274, 0.411] | 175 | 1046.669 | 0.063 | 0.983 | 0.006 | 0.011 | 0 | 4.273 | 15.624 | 15.503 | -0.023 | -0.069 | 0.023 | 6 | 10 | 0.454 |
| random@0.95_s1 | 0.674 [0.606, 0.743] | 0.446 [0.377, 0.520] | 0.354 [0.286, 0.423] | 175 | 1046.891 | 0.063 | 0.989 | 0.006 | 0.006 | 0 | 4.241 | 12.851 | 15.759 | -0.006 | -0.051 | 0.040 | 8 | 9 | 1.000 |
| random@0.95_s2 | 0.680 [0.611, 0.749] | 0.463 [0.394, 0.537] | 0.377 [0.309, 0.451] | 175 | 1047.131 | 0.063 | 0.989 | 0.011 | 0.011 | 0 | 4.317 | 16.865 | 15.637 | 0.017 | -0.034 | 0.069 | 13 | 10 | 0.678 |

## qwen2.5_14b-instruct-q8_0 · rotbench_noisy

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.598 [0.571, 0.627] | 0.361 [0.333, 0.388] | 0.242 [0.218, 0.266] | 1225 | 1143.566 | 0.000 | 0.985 | 0.015 | 0.009 | 1 | 3.151 | 8.839 | 24.702 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.580 [0.553, 0.607] | 0.339 [0.313, 0.365] | 0.217 [0.195, 0.240] | 1225 | 1027.666 | 0.101 | 0.980 | 0.016 | 0.011 | 1 | 3.009 | 8.717 | 25.898 | -0.024 | -0.043 | -0.006 | 55 | 85 | 0.014 |
| first@0.5 | 0.574 [0.546, 0.601] | 0.342 [0.316, 0.369] | 0.211 [0.189, 0.235] | 1225 | 900.770 | 0.212 | 0.987 | 0.015 | 0.008 | 0 | 2.957 | 8.738 | 25.767 | -0.030 | -0.050 | -0.011 | 56 | 93 | 0.003 |
| first@0.25 | 0.527 [0.499, 0.553] | 0.327 [0.301, 0.353] | 0.206 [0.184, 0.229] | 1225 | 778.114 | 0.320 | 0.984 | 0.015 | 0.007 | 0 | 2.791 | 8.310 | 26.790 | -0.036 | -0.058 | -0.016 | 64 | 108 | 0.001 |

## qwen2.5_32b-instruct-q8_0 · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.679 [0.651, 0.710] | 1000 | 6144.000 | 0.000 | 1.000 | 0.006 | 0.000 | 0 | 2.188 | 3.269 | 6.752 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.648 [0.619, 0.679] | 1000 | 5268.000 | 0.143 | 1.000 | 0.008 | 0.000 | 0 | 1.866 | 2.628 | 7.624 | -0.031 | -0.050 | -0.012 | 32 | 63 | 0.002 |
| first@0.5 | 0.618 [0.589, 0.649] | 1000 | 4373.000 | 0.288 | 1.000 | 0.007 | 0.000 | 0 | 1.763 | 2.418 | 7.796 | -0.061 | -0.083 | -0.038 | 38 | 99 | 0.000 |
| first@0.25 | 0.581 [0.549, 0.613] | 1000 | 3491.000 | 0.432 | 1.000 | 0.014 | 0.001 | 0 | 1.639 | 3.447 | 7.470 | -0.098 | -0.123 | -0.073 | 38 | 136 | 0.000 |
| last@0.75 | 0.661 [0.632, 0.692] | 1000 | 5277.000 | 0.141 | 1.000 | 0.008 | 0.000 | 0 | 1.827 | 2.563 | 7.608 | -0.018 | -0.036 | 0.001 | 35 | 53 | 0.069 |
| last@0.5 | 0.636 [0.607, 0.666] | 1000 | 4370.000 | 0.289 | 1.000 | 0.004 | 0.000 | 0 | 1.768 | 2.414 | 7.805 | -0.043 | -0.066 | -0.021 | 45 | 88 | 0.000 |
| last@0.25 | 0.577 [0.546, 0.608] | 1000 | 3494.000 | 0.431 | 1.000 | 0.005 | 0.000 | 0 | 1.622 | 2.327 | 8.371 | -0.102 | -0.129 | -0.075 | 48 | 150 | 0.000 |
| llmlingua2@0.75 | 0.668 [0.639, 0.698] | 1000 | 5039.000 | 0.180 | 1.000 | 0.007 | 0.000 | 0 | 1.841 | 2.555 | 7.541 | -0.011 | -0.027 | 0.005 | 27 | 38 | 0.215 |
| llmlingua2@0.5 | 0.650 [0.621, 0.680] | 1000 | 4167.000 | 0.322 | 1.000 | 0.009 | 0.000 | 0 | 1.742 | 2.432 | 8.290 | -0.029 | -0.049 | -0.009 | 37 | 66 | 0.006 |
| llmlingua2@0.25 | 0.627 [0.598, 0.658] | 1000 | 3381.000 | 0.450 | 1.000 | 0.004 | 0.000 | 0 | 1.598 | 2.212 | 8.385 | -0.052 | -0.076 | -0.028 | 50 | 102 | 0.000 |
| no_desc | 0.495 [0.463, 0.528] | 1000 | 1621.000 | 0.736 | 1.000 | 0.021 | 0.000 | 0 | 1.375 | 1.853 | 9.338 | -0.184 | -0.215 | -0.154 | 43 | 227 | 0.000 |
| vgc@0.95 | 0.679 [0.649, 0.710] | 1000 | 6028.000 | 0.019 | 1.000 | 0.008 | 0.000 | 0 | 1.405 | 1.996 | 17.786 | 0.000 | -0.011 | 0.011 | 17 | 17 | 1.000 |
| vgc@0.9 | 0.678 [0.648, 0.709] | 1000 | 6028.000 | 0.019 | 1.000 | 0.006 | 0.000 | 0 | 1.937 | 2.916 | 7.380 | -0.001 | -0.013 | 0.011 | 18 | 19 | 1.000 |
| vgc@0.8 | 0.662 [0.632, 0.692] | 1000 | 5293.000 | 0.139 | 1.000 | 0.008 | 0.000 | 0 | 2.000 | 2.818 | 7.246 | -0.017 | -0.039 | 0.005 | 53 | 70 | 0.149 |
| vgc@0.7 | 0.664 [0.634, 0.694] | 1000 | 5293.000 | 0.139 | 1.000 | 0.007 | 0.000 | 0 | 1.281 | 1.962 | 17.203 | -0.015 | -0.037 | 0.007 | 54 | 69 | 0.207 |
| vgc@0.5 | 0.558 [0.529, 0.588] | 1000 | 3453.000 | 0.438 | 1.000 | 0.011 | 0.000 | 0 | 0.941 | 1.473 | 17.513 | -0.121 | -0.148 | -0.095 | 40 | 161 | 0.000 |
| vgc_text@0.95 | 0.678 [0.648, 0.709] | 1000 | 6028.000 | 0.019 | 1.000 | 0.007 | 0.000 | 0 | 1.391 | 2.033 | 17.632 | -0.001 | -0.013 | 0.011 | 19 | 20 | 1.000 |
| vgc_text@0.9 | 0.680 [0.651, 0.711] | 1000 | 6028.000 | 0.019 | 1.000 | 0.008 | 0.000 | 0 | 1.995 | 2.832 | 7.447 | 0.001 | -0.011 | 0.013 | 19 | 18 | 1.000 |
| vgc_text@0.8 | 0.663 [0.633, 0.693] | 1000 | 5293.000 | 0.139 | 1.000 | 0.008 | 0.000 | 0 | 1.224 | 1.803 | 17.647 | -0.016 | -0.038 | 0.006 | 54 | 70 | 0.178 |
| vgc_text@0.7 | 0.662 [0.631, 0.692] | 1000 | 5293.000 | 0.139 | 1.000 | 0.006 | 0.000 | 0 | 2.077 | 2.974 | 7.459 | -0.017 | -0.039 | 0.005 | 53 | 70 | 0.149 |
| vgc_text@0.5 | 0.562 [0.533, 0.593] | 1000 | 3453.000 | 0.438 | 1.000 | 0.011 | 0.000 | 0 | 0.939 | 1.405 | 18.989 | -0.117 | -0.144 | -0.090 | 41 | 158 | 0.000 |
| inverse@0.8 | 0.645 [0.615, 0.674] | 1000 | 5299.000 | 0.138 | 1.000 | 0.009 | 0.000 | 0 | 1.280 | 1.851 | 10.354 | -0.034 | -0.056 | -0.012 | 47 | 81 | 0.003 |
| inverse@0.95 | 0.684 [0.655, 0.714] | 1000 | 6032.000 | 0.018 | 1.000 | 0.007 | 0.000 | 0 | 1.738 | 2.433 | 11.451 | 0.005 | -0.006 | 0.016 | 18 | 13 | 0.473 |
| random@0.5_s0 | 0.565 [0.535, 0.595] | 1000 | 3459.000 | 0.437 | 1.000 | 0.011 | 0.001 | 0 | 1.663 | 2.216 | 8.108 | -0.114 | -0.140 | -0.088 | 39 | 153 | 0.000 |
| random@0.5_s1 | 0.569 [0.540, 0.600] | 1000 | 3458.000 | 0.437 | 1.000 | 0.012 | 0.000 | 0 | 1.167 | 1.536 | 10.780 | -0.110 | -0.136 | -0.084 | 42 | 152 | 0.000 |
| random@0.5_s2 | 0.565 [0.535, 0.596] | 1000 | 3454.000 | 0.438 | 1.000 | 0.013 | 0.001 | 0 | 1.619 | 2.181 | 8.359 | -0.114 | -0.140 | -0.088 | 41 | 155 | 0.000 |
| random@0.8_s0 | 0.659 [0.629, 0.689] | 1000 | 5289.000 | 0.139 | 1.000 | 0.009 | 0.000 | 0 | 1.522 | 2.206 | 11.515 | -0.020 | -0.041 | 0.001 | 48 | 68 | 0.077 |
| random@0.8_s1 | 0.649 [0.620, 0.680] | 1000 | 5292.000 | 0.139 | 1.000 | 0.006 | 0.000 | 0 | 1.492 | 2.225 | 11.404 | -0.030 | -0.053 | -0.008 | 49 | 79 | 0.010 |
| random@0.8_s2 | 0.671 [0.642, 0.701] | 1000 | 5295.000 | 0.138 | 1.000 | 0.009 | 0.000 | 0 | 1.556 | 2.428 | 11.155 | -0.008 | -0.030 | 0.014 | 58 | 66 | 0.530 |
| random@0.95_s0 | 0.677 [0.647, 0.708] | 1000 | 6031.000 | 0.018 | 1.000 | 0.008 | 0.000 | 0 | 1.974 | 2.747 | 7.165 | -0.002 | -0.014 | 0.009 | 16 | 18 | 0.864 |
| random@0.95_s1 | 0.683 [0.654, 0.714] | 1000 | 6031.000 | 0.018 | 1.000 | 0.008 | 0.000 | 0 | 1.962 | 2.825 | 7.340 | 0.004 | -0.008 | 0.016 | 20 | 16 | 0.618 |
| random@0.95_s2 | 0.679 [0.650, 0.710] | 1000 | 6028.000 | 0.019 | 1.000 | 0.008 | 0.000 | 0 | 2.007 | 2.790 | 7.391 | 0.000 | -0.012 | 0.012 | 18 | 18 | 1.000 |

## qwen2.5_32b-instruct-q8_0 · bfcl

| condition | selection | arguments | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.998 [0.995, 1.000] | 0.973 [0.960, 0.985] | 600 | 266.803 | 0.000 | 1.000 | 0.000 | 0.000 | 0 | 4.226 | 6.786 | 9.935 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.997 [0.992, 1.000] | 0.935 [0.915, 0.955] | 600 | 253.672 | 0.049 | 1.000 | 0.000 | 0.000 | 0 | 4.164 | 6.451 | 10.069 | -0.038 | -0.057 | -0.022 | 3 | 26 | 0.000 |
| first@0.5 | 0.995 [0.988, 1.000] | 0.915 [0.892, 0.937] | 600 | 236.263 | 0.114 | 1.000 | 0.000 | 0.000 | 0 | 4.062 | 6.175 | 10.326 | -0.058 | -0.078 | -0.040 | 1 | 36 | 0.000 |
| first@0.25 | 0.995 [0.988, 1.000] | 0.895 [0.870, 0.920] | 600 | 218.912 | 0.180 | 1.000 | 0.000 | 0.000 | 0 | 4.040 | 6.171 | 10.430 | -0.078 | -0.102 | -0.057 | 1 | 48 | 0.000 |
| last@0.75 | 0.998 [0.995, 1.000] | 0.967 [0.952, 0.980] | 600 | 249.133 | 0.066 | 1.000 | 0.000 | 0.000 | 0 | 4.122 | 6.329 | 10.208 | -0.007 | -0.018 | 0.005 | 4 | 8 | 0.388 |
| last@0.5 | 0.998 [0.995, 1.000] | 0.953 [0.935, 0.970] | 600 | 231.348 | 0.133 | 1.000 | 0.000 | 0.000 | 0 | 4.056 | 6.402 | 10.280 | -0.020 | -0.033 | -0.007 | 3 | 15 | 0.008 |
| last@0.25 | 0.995 [0.988, 1.000] | 0.928 [0.907, 0.948] | 600 | 214.180 | 0.197 | 0.998 | 0.000 | 0.002 | 0 | 3.978 | 6.070 | 10.641 | -0.045 | -0.065 | -0.025 | 6 | 33 | 0.000 |
| llmlingua2@0.75 | 0.998 [0.995, 1.000] | 0.977 [0.965, 0.988] | 600 | 247.462 | 0.072 | 1.000 | 0.000 | 0.000 | 0 | 4.111 | 6.345 | 10.241 | 0.003 | -0.005 | 0.012 | 4 | 2 | 0.688 |
| llmlingua2@0.5 | 0.998 [0.995, 1.000] | 0.953 [0.935, 0.970] | 600 | 231.520 | 0.132 | 1.000 | 0.000 | 0.000 | 0 | 4.038 | 6.319 | 10.313 | -0.020 | -0.035 | -0.005 | 5 | 17 | 0.017 |
| llmlingua2@0.25 | 0.993 [0.985, 0.998] | 0.887 [0.862, 0.912] | 600 | 215.825 | 0.191 | 0.998 | 0.000 | 0.002 | 0 | 3.930 | 6.077 | 10.644 | -0.087 | -0.112 | -0.063 | 2 | 54 | 0.000 |
| no_desc | 0.995 [0.988, 1.000] | 0.877 [0.850, 0.903] | 600 | 164.297 | 0.384 | 1.000 | 0.000 | 0.000 | 0 | 3.915 | 5.976 | 10.841 | -0.097 | -0.122 | -0.073 | 0 | 58 | 0.000 |
| vgc@0.95 | 0.998 [0.995, 1.000] | 0.910 [0.885, 0.932] | 600 | 219.400 | 0.178 | 1.000 | 0.000 | 0.000 | 0 | 1.831 | 3.026 | 23.206 | -0.063 | -0.085 | -0.042 | 4 | 42 | 0.000 |
| vgc@0.9 | 0.998 [0.995, 1.000] | 0.907 [0.882, 0.928] | 600 | 218.732 | 0.180 | 1.000 | 0.000 | 0.000 | 0 | 4.027 | 6.219 | 10.439 | -0.067 | -0.088 | -0.045 | 4 | 44 | 0.000 |
| vgc@0.8 | 0.995 [0.988, 1.000] | 0.888 [0.860, 0.912] | 600 | 200.673 | 0.248 | 1.000 | 0.000 | 0.000 | 0 | 4.002 | 6.251 | 10.485 | -0.085 | -0.108 | -0.062 | 2 | 53 | 0.000 |
| vgc@0.7 | 0.995 [0.988, 1.000] | 0.890 [0.863, 0.913] | 600 | 200.593 | 0.248 | 1.000 | 0.000 | 0.000 | 0 | 1.825 | 2.916 | 23.585 | -0.083 | -0.107 | -0.062 | 2 | 52 | 0.000 |
| vgc@0.5 | 0.995 [0.988, 1.000] | 0.868 [0.840, 0.895] | 600 | 179.993 | 0.325 | 0.998 | 0.000 | 0.000 | 0 | 1.775 | 2.832 | 24.315 | -0.105 | -0.132 | -0.080 | 1 | 64 | 0.000 |
| vgc_text@0.95 | 0.998 [0.995, 1.000] | 0.963 [0.948, 0.977] | 600 | 222.918 | 0.164 | 1.000 | 0.000 | 0.000 | 0 | 1.864 | 2.940 | 23.607 | -0.010 | -0.023 | 0.002 | 4 | 10 | 0.180 |
| vgc_text@0.9 | 0.998 [0.995, 1.000] | 0.963 [0.948, 0.977] | 600 | 222.177 | 0.167 | 1.000 | 0.000 | 0.000 | 0 | 4.161 | 6.371 | 10.096 | -0.010 | -0.023 | 0.002 | 4 | 10 | 0.180 |
| vgc_text@0.8 | 0.995 [0.988, 1.000] | 0.945 [0.927, 0.962] | 600 | 203.377 | 0.238 | 1.000 | 0.000 | 0.000 | 0 | 1.722 | 2.677 | 24.974 | -0.028 | -0.043 | -0.013 | 2 | 19 | 0.000 |
| vgc_text@0.7 | 0.995 [0.988, 1.000] | 0.945 [0.927, 0.962] | 600 | 203.297 | 0.238 | 1.000 | 0.000 | 0.000 | 0 | 4.201 | 6.459 | 9.927 | -0.028 | -0.043 | -0.013 | 2 | 19 | 0.000 |
| vgc_text@0.5 | 0.997 [0.992, 1.000] | 0.923 [0.902, 0.943] | 600 | 183.443 | 0.312 | 1.000 | 0.000 | 0.000 | 0 | 1.717 | 2.772 | 24.406 | -0.050 | -0.068 | -0.032 | 1 | 31 | 0.000 |
| drop_description | 0.998 [0.995, 1.000] | 0.977 [0.963, 0.988] | 600 | 236.518 | 0.114 | 1.000 | 0.000 | 0.000 | 0 | 4.193 | 6.674 | 10.068 | 0.003 | -0.003 | 0.010 | 3 | 1 | 0.625 |
| drop_param_description | 0.997 [0.992, 1.000] | 0.895 [0.870, 0.918] | 600 | 194.582 | 0.271 | 1.000 | 0.000 | 0.000 | 0 | 4.109 | 6.181 | 10.302 | -0.078 | -0.102 | -0.057 | 1 | 48 | 0.000 |
| drop_optional_property | 0.998 [0.995, 1.000] | 0.927 [0.905, 0.947] | 600 | 235.412 | 0.118 | 1.000 | 0.002 | 0.000 | 0 | 4.158 | 6.472 | 10.119 | -0.047 | -0.063 | -0.030 | 0 | 28 | 0.000 |
| drop_enum | 0.998 [0.995, 1.000] | 0.943 [0.923, 0.962] | 600 | 260.327 | 0.024 | 1.000 | 0.000 | 0.000 | 0 | 4.223 | 6.586 | 9.953 | -0.030 | -0.045 | -0.017 | 0 | 18 | 0.000 |
| drop_default | 0.998 [0.995, 1.000] | 0.962 [0.945, 0.977] | 600 | 265.022 | 0.007 | 1.000 | 0.000 | 0.000 | 0 | 4.212 | 6.784 | 9.891 | -0.012 | -0.022 | -0.003 | 0 | 7 | 0.016 |
| inverse@0.95 | 0.997 [0.992, 1.000] | 0.910 [0.885, 0.932] | 600 | 219.440 | 0.178 | 1.000 | 0.000 | 0.000 | 0 | 2.933 | 4.642 | 14.770 | -0.063 | -0.085 | -0.043 | 2 | 40 | 0.000 |
| random@0.5_s0 | 0.997 [0.992, 1.000] | 0.860 [0.830, 0.887] | 600 | 180.195 | 0.325 | 1.000 | 0.000 | 0.000 | 0 | 3.995 | 5.979 | 10.573 | -0.113 | -0.140 | -0.088 | 1 | 69 | 0.000 |
| random@0.5_s1 | 0.995 [0.988, 1.000] | 0.860 [0.832, 0.888] | 600 | 179.777 | 0.326 | 0.998 | 0.000 | 0.000 | 0 | 3.178 | 4.996 | 13.129 | -0.113 | -0.140 | -0.088 | 2 | 70 | 0.000 |
| random@0.5_s2 | 0.995 [0.988, 1.000] | 0.855 [0.825, 0.885] | 600 | 180.232 | 0.324 | 1.000 | 0.000 | 0.000 | 0 | 3.959 | 6.179 | 10.527 | -0.118 | -0.147 | -0.093 | 1 | 72 | 0.000 |
| random@0.8_s0 | 0.995 [0.988, 1.000] | 0.883 [0.857, 0.908] | 600 | 200.923 | 0.247 | 1.000 | 0.000 | 0.000 | 0 | 2.835 | 4.514 | 15.261 | -0.090 | -0.115 | -0.067 | 2 | 56 | 0.000 |
| random@0.8_s1 | 0.995 [0.988, 1.000] | 0.887 [0.860, 0.913] | 600 | 200.937 | 0.247 | 0.998 | 0.000 | 0.000 | 0 | 2.774 | 4.306 | 15.674 | -0.087 | -0.112 | -0.063 | 2 | 54 | 0.000 |
| random@0.8_s2 | 0.997 [0.992, 1.000] | 0.872 [0.843, 0.898] | 600 | 200.932 | 0.247 | 1.000 | 0.000 | 0.000 | 0 | 2.829 | 4.614 | 15.260 | -0.102 | -0.127 | -0.078 | 1 | 62 | 0.000 |
| random@0.95_s0 | 0.998 [0.995, 1.000] | 0.917 [0.893, 0.937] | 600 | 219.338 | 0.178 | 1.000 | 0.000 | 0.000 | 0 | 4.070 | 6.461 | 10.327 | -0.057 | -0.077 | -0.038 | 2 | 36 | 0.000 |
| random@0.95_s1 | 0.998 [0.995, 1.000] | 0.907 [0.882, 0.928] | 600 | 219.662 | 0.177 | 1.000 | 0.000 | 0.000 | 0 | 4.056 | 6.428 | 10.300 | -0.067 | -0.088 | -0.047 | 2 | 42 | 0.000 |
| random@0.95_s2 | 0.998 [0.995, 1.000] | 0.910 [0.885, 0.932] | 600 | 219.658 | 0.177 | 1.000 | 0.000 | 0.000 | 0 | 4.037 | 6.421 | 10.346 | -0.063 | -0.085 | -0.043 | 1 | 39 | 0.000 |
| vgc_keepstruct@0.5 | 0.997 [0.992, 1.000] | 0.923 [0.902, 0.943] | 600 | 182.828 | 0.315 | 1.000 | 0.000 | 0.000 | 0 | 3.951 | 5.976 | 10.516 | -0.050 | -0.068 | -0.032 | 1 | 31 | 0.000 |
| vgc_keepstruct@0.8 | 0.995 [0.988, 1.000] | 0.947 [0.928, 0.963] | 600 | 203.237 | 0.238 | 1.000 | 0.000 | 0.000 | 0 | 4.084 | 6.301 | 10.339 | -0.027 | -0.042 | -0.013 | 2 | 18 | 0.000 |
| vgc_kind_b | 0.998 [0.995, 1.000] | 0.963 [0.947, 0.977] | 600 | 211.015 | 0.209 | 1.000 | 0.000 | 0.000 | 0 | 4.083 | 6.150 | 10.270 | -0.010 | -0.023 | 0.002 | 4 | 10 | 0.180 |

## qwen2.5_32b-instruct-q8_0 · rotbench

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.714 [0.651, 0.777] | 0.411 [0.343, 0.486] | 0.337 [0.269, 0.411] | 175 | 1117.240 | 0.000 | 0.983 | 0.006 | 0.006 | 0 | 8.820 | 35.907 | 8.376 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.720 [0.651, 0.783] | 0.480 [0.406, 0.554] | 0.389 [0.314, 0.463] | 175 | 1003.177 | 0.102 | 0.989 | 0.006 | 0.006 | 0 | 8.537 | 32.290 | 8.589 | 0.051 | -0.006 | 0.109 | 19 | 10 | 0.136 |
| first@0.5 | 0.686 [0.617, 0.754] | 0.486 [0.411, 0.560] | 0.377 [0.303, 0.451] | 175 | 877.994 | 0.214 | 0.977 | 0.006 | 0.006 | 0 | 8.268 | 30.362 | 8.784 | 0.040 | -0.017 | 0.097 | 16 | 9 | 0.230 |
| first@0.25 | 0.663 [0.594, 0.737] | 0.463 [0.389, 0.537] | 0.366 [0.297, 0.440] | 175 | 756.434 | 0.323 | 0.989 | 0.000 | 0.006 | 0 | 7.545 | 29.313 | 9.361 | 0.029 | -0.029 | 0.086 | 16 | 11 | 0.442 |
| last@0.75 | 0.737 [0.669, 0.800] | 0.469 [0.394, 0.543] | 0.377 [0.309, 0.451] | 175 | 989.320 | 0.114 | 1.000 | 0.006 | 0.000 | 0 | 8.487 | 29.827 | 8.508 | 0.040 | -0.011 | 0.091 | 14 | 7 | 0.189 |
| last@0.5 | 0.714 [0.651, 0.777] | 0.491 [0.417, 0.566] | 0.400 [0.331, 0.474] | 175 | 862.989 | 0.228 | 0.989 | 0.006 | 0.000 | 0 | 7.970 | 29.794 | 8.894 | 0.063 | -0.006 | 0.131 | 24 | 13 | 0.099 |
| last@0.25 | 0.743 [0.674, 0.806] | 0.514 [0.440, 0.589] | 0.423 [0.349, 0.497] | 175 | 738.629 | 0.339 | 0.994 | 0.006 | 0.000 | 0 | 7.425 | 29.618 | 9.101 | 0.086 | 0.017 | 0.154 | 27 | 12 | 0.024 |
| llmlingua2@0.75 | 0.749 [0.680, 0.811] | 0.503 [0.429, 0.583] | 0.400 [0.326, 0.480] | 175 | 988.389 | 0.115 | 0.994 | 0.006 | 0.006 | 0 | 8.232 | 31.427 | 8.523 | 0.063 | 0.006 | 0.120 | 18 | 7 | 0.043 |
| llmlingua2@0.5 | 0.714 [0.646, 0.777] | 0.457 [0.383, 0.531] | 0.389 [0.314, 0.463] | 175 | 860.914 | 0.229 | 0.989 | 0.006 | 0.000 | 0 | 8.274 | 29.210 | 9.208 | 0.051 | -0.006 | 0.109 | 17 | 8 | 0.108 |
| llmlingua2@0.25 | 0.709 [0.646, 0.777] | 0.474 [0.400, 0.549] | 0.366 [0.297, 0.440] | 175 | 729.400 | 0.347 | 0.994 | 0.006 | 0.000 | 0 | 7.394 | 29.007 | 8.987 | 0.029 | -0.034 | 0.086 | 17 | 12 | 0.458 |
| no_desc | 0.669 [0.594, 0.737] | 0.509 [0.434, 0.583] | 0.394 [0.320, 0.469] | 175 | 472.531 | 0.577 | 0.983 | 0.006 | 0.000 | 0 | 7.040 | 25.130 | 9.990 | 0.057 | -0.011 | 0.120 | 23 | 13 | 0.132 |
| vgc@0.95 | 0.731 [0.663, 0.794] | 0.423 [0.349, 0.497] | 0.343 [0.274, 0.417] | 175 | 1048.103 | 0.062 | 0.977 | 0.006 | 0.006 | 0 | 4.178 | 14.743 | 18.768 | 0.006 | -0.029 | 0.046 | 6 | 5 | 1.000 |
| vgc@0.9 | 0.737 [0.669, 0.800] | 0.429 [0.354, 0.503] | 0.349 [0.280, 0.423] | 175 | 1047.897 | 0.062 | 0.989 | 0.006 | 0.006 | 0 | 8.550 | 37.976 | 8.649 | 0.011 | -0.029 | 0.051 | 8 | 6 | 0.791 |
| vgc@0.8 | 0.737 [0.669, 0.800] | 0.469 [0.394, 0.543] | 0.366 [0.297, 0.440] | 175 | 1003.834 | 0.102 | 0.983 | 0.006 | 0.006 | 0 | 9.006 | 34.057 | 8.436 | 0.029 | -0.023 | 0.080 | 14 | 9 | 0.405 |
| vgc@0.7 | 0.731 [0.663, 0.794] | 0.469 [0.394, 0.543] | 0.360 [0.291, 0.434] | 175 | 1002.840 | 0.102 | 0.983 | 0.006 | 0.006 | 0 | 3.916 | 14.780 | 19.011 | 0.023 | -0.029 | 0.074 | 12 | 8 | 0.503 |
| vgc@0.5 | 0.703 [0.634, 0.766] | 0.429 [0.354, 0.503] | 0.349 [0.280, 0.417] | 175 | 826.063 | 0.261 | 0.983 | 0.006 | 0.000 | 0 | 3.523 | 12.430 | 20.534 | 0.011 | -0.046 | 0.069 | 14 | 12 | 0.845 |
| vgc_text@0.95 | 0.731 [0.669, 0.800] | 0.429 [0.354, 0.503] | 0.343 [0.274, 0.417] | 175 | 1062.377 | 0.049 | 0.983 | 0.006 | 0.011 | 0 | 4.125 | 14.148 | 18.802 | 0.006 | -0.034 | 0.046 | 7 | 6 | 1.000 |
| vgc_text@0.9 | 0.731 [0.669, 0.800] | 0.429 [0.360, 0.503] | 0.343 [0.274, 0.417] | 175 | 1062.171 | 0.049 | 0.989 | 0.006 | 0.006 | 0 | 9.174 | 30.977 | 8.413 | 0.006 | -0.029 | 0.040 | 5 | 4 | 1.000 |
| vgc_text@0.8 | 0.726 [0.657, 0.794] | 0.463 [0.389, 0.543] | 0.360 [0.291, 0.434] | 175 | 1017.800 | 0.089 | 0.977 | 0.006 | 0.006 | 0 | 3.992 | 15.068 | 20.326 | 0.023 | -0.029 | 0.074 | 12 | 8 | 0.503 |
| vgc_text@0.7 | 0.714 [0.646, 0.777] | 0.463 [0.389, 0.537] | 0.354 [0.286, 0.429] | 175 | 1016.806 | 0.090 | 0.977 | 0.006 | 0.006 | 0 | 8.958 | 34.237 | 8.347 | 0.017 | -0.034 | 0.069 | 12 | 9 | 0.664 |
| vgc_text@0.5 | 0.714 [0.646, 0.777] | 0.446 [0.377, 0.520] | 0.354 [0.286, 0.423] | 175 | 845.777 | 0.243 | 0.983 | 0.006 | 0.000 | 0 | 3.830 | 14.267 | 19.750 | 0.017 | -0.040 | 0.074 | 15 | 12 | 0.701 |
| inverse@0.95 | 0.726 [0.663, 0.794] | 0.446 [0.371, 0.520] | 0.360 [0.291, 0.434] | 175 | 1049.120 | 0.061 | 0.989 | 0.006 | 0.006 | 0 | 6.104 | 26.145 | 11.667 | 0.023 | -0.023 | 0.069 | 10 | 6 | 0.454 |
| random@0.5_s0 | 0.686 [0.617, 0.754] | 0.423 [0.349, 0.497] | 0.320 [0.251, 0.389] | 175 | 825.491 | 0.261 | 0.971 | 0.006 | 0.011 | 0 | 7.993 | 30.295 | 8.696 | -0.017 | -0.074 | 0.034 | 10 | 13 | 0.678 |
| random@0.5_s1 | 0.720 [0.651, 0.789] | 0.469 [0.394, 0.543] | 0.360 [0.291, 0.429] | 175 | 825.657 | 0.261 | 0.994 | 0.000 | 0.000 | 0 | 6.735 | 25.183 | 10.726 | 0.023 | -0.034 | 0.074 | 14 | 10 | 0.541 |
| random@0.5_s2 | 0.726 [0.657, 0.789] | 0.480 [0.406, 0.554] | 0.366 [0.297, 0.440] | 175 | 827.034 | 0.260 | 0.983 | 0.006 | 0.006 | 0 | 8.097 | 31.733 | 8.806 | 0.029 | -0.029 | 0.086 | 15 | 10 | 0.424 |
| random@0.8_s0 | 0.697 [0.629, 0.766] | 0.423 [0.354, 0.497] | 0.331 [0.263, 0.400] | 175 | 1004.834 | 0.101 | 0.960 | 0.006 | 0.011 | 0 | 6.168 | 24.713 | 12.129 | -0.006 | -0.057 | 0.046 | 11 | 12 | 1.000 |
| random@0.8_s1 | 0.754 [0.691, 0.817] | 0.497 [0.423, 0.571] | 0.377 [0.309, 0.451] | 175 | 1003.971 | 0.101 | 0.989 | 0.006 | 0.006 | 0 | 6.137 | 23.791 | 11.632 | 0.040 | -0.006 | 0.086 | 12 | 5 | 0.143 |
| random@0.8_s2 | 0.720 [0.651, 0.783] | 0.440 [0.371, 0.514] | 0.331 [0.263, 0.400] | 175 | 1004.674 | 0.101 | 0.977 | 0.006 | 0.006 | 0 | 6.802 | 22.175 | 11.591 | -0.006 | -0.063 | 0.046 | 11 | 12 | 1.000 |
| random@0.95_s0 | 0.749 [0.686, 0.817] | 0.451 [0.383, 0.526] | 0.354 [0.286, 0.429] | 175 | 1048.669 | 0.061 | 0.989 | 0.006 | 0.006 | 0 | 8.676 | 35.268 | 8.506 | 0.017 | -0.017 | 0.057 | 7 | 4 | 0.549 |
| random@0.95_s1 | 0.726 [0.657, 0.789] | 0.417 [0.349, 0.491] | 0.331 [0.263, 0.406] | 175 | 1048.960 | 0.061 | 0.977 | 0.006 | 0.006 | 0 | 8.940 | 33.342 | 8.365 | -0.006 | -0.040 | 0.029 | 5 | 6 | 1.000 |
| random@0.95_s2 | 0.737 [0.674, 0.800] | 0.463 [0.389, 0.537] | 0.354 [0.286, 0.429] | 175 | 1049.097 | 0.061 | 0.989 | 0.006 | 0.006 | 0 | 9.320 | 35.049 | 8.342 | 0.017 | -0.023 | 0.057 | 8 | 5 | 0.581 |

## qwen2.5_7b-instruct-q8_0 · metatool

| condition | selection | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.587 [0.556, 0.617] | 1000 | 6144.000 | 0.000 | 1.000 | 0.065 | 0.000 | 0 | 2.786 | 6.824 | 7.172 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.590 [0.560, 0.620] | 1000 | 5268.000 | 0.143 | 0.999 | 0.051 | 0.000 | 0 | 2.830 | 5.956 | 6.267 | 0.003 | -0.019 | 0.025 | 64 | 61 | 0.858 |
| first@0.5 | 0.566 [0.534, 0.596] | 1000 | 4373.000 | 0.288 | 1.000 | 0.049 | 0.000 | 0 | 2.228 | 4.264 | 7.540 | -0.021 | -0.044 | 0.002 | 59 | 80 | 0.089 |
| first@0.25 | 0.517 [0.487, 0.548] | 1000 | 3491.000 | 0.432 | 1.000 | 0.052 | 0.000 | 0 | 1.864 | 3.621 | 8.708 | -0.070 | -0.097 | -0.043 | 64 | 134 | 0.000 |
| last@0.75 | 0.578 [0.548, 0.609] | 1000 | 5277.000 | 0.141 | 1.000 | 0.045 | 0.000 | 0 | 2.853 | 6.516 | 6.377 | -0.009 | -0.030 | 0.012 | 53 | 62 | 0.456 |
| last@0.5 | 0.555 [0.523, 0.585] | 1000 | 4370.000 | 0.289 | 0.999 | 0.049 | 0.001 | 0 | 2.607 | 5.530 | 6.264 | -0.032 | -0.059 | -0.006 | 76 | 108 | 0.022 |
| last@0.25 | 0.520 [0.489, 0.553] | 1000 | 3494.000 | 0.431 | 0.998 | 0.050 | 0.002 | 0 | 1.717 | 3.740 | 9.459 | -0.067 | -0.098 | -0.036 | 91 | 158 | 0.000 |
| llmlingua2@0.75 | 0.588 [0.558, 0.618] | 1000 | 5039.000 | 0.180 | 1.000 | 0.063 | 0.000 | 0 | 1.984 | 4.013 | 8.190 | 0.001 | -0.018 | 0.019 | 46 | 45 | 1.000 |
| llmlingua2@0.5 | 0.582 [0.551, 0.613] | 1000 | 4167.000 | 0.322 | 1.000 | 0.050 | 0.000 | 0 | 1.895 | 3.851 | 8.518 | -0.005 | -0.027 | 0.017 | 62 | 67 | 0.725 |
| llmlingua2@0.25 | 0.540 [0.508, 0.571] | 1000 | 3381.000 | 0.450 | 1.000 | 0.041 | 0.000 | 0 | 1.640 | 3.133 | 9.431 | -0.047 | -0.074 | -0.020 | 72 | 119 | 0.001 |
| no_desc | 0.431 [0.402, 0.461] | 1000 | 1621.000 | 0.736 | 1.000 | 0.068 | 0.000 | 0 | 0.857 | 1.588 | 14.947 | -0.156 | -0.188 | -0.123 | 71 | 227 | 0.000 |
| vgc@0.95 | 0.581 [0.550, 0.611] | 1000 | 6069.000 | 0.012 | 1.000 | 0.067 | 0.000 | 0 | 2.257 | 4.875 | 7.815 | -0.006 | -0.018 | 0.005 | 15 | 21 | 0.405 |
| vgc@0.9 | 0.581 [0.550, 0.611] | 1000 | 6069.000 | 0.012 | 1.000 | 0.068 | 0.000 | 0 | 2.330 | 5.194 | 7.769 | -0.006 | -0.018 | 0.005 | 15 | 21 | 0.405 |
| vgc@0.8 | 0.554 [0.523, 0.585] | 1000 | 5648.000 | 0.081 | 1.000 | 0.051 | 0.000 | 0 | 2.580 | 5.465 | 6.344 | -0.033 | -0.055 | -0.011 | 47 | 80 | 0.004 |
| vgc@0.7 | 0.552 [0.521, 0.583] | 1000 | 5648.000 | 0.081 | 1.000 | 0.052 | 0.000 | 0 | 2.704 | 5.984 | 7.505 | -0.035 | -0.057 | -0.012 | 47 | 82 | 0.003 |
| vgc@0.5 | 0.486 [0.456, 0.517] | 1000 | 3601.000 | 0.414 | 1.000 | 0.048 | 0.000 | 0 | 1.816 | 3.961 | 8.144 | -0.101 | -0.130 | -0.072 | 63 | 164 | 0.000 |
| bm25top10 | 0.529 [0.497, 0.562] | 1000 | 314.009 | 0.949 | 0.998 | 0.033 | 0.000 | 0 | 0.694 | 0.960 | 20.031 | -0.058 | -0.087 | -0.030 | 80 | 138 | 0.000 |
| bm25top10_vgc_text@0.8 | 0.524 [0.492, 0.555] | 1000 | 292.377 | 0.952 | 1.000 | 0.035 | 0.000 | 0 | 0.613 | 0.846 | 22.918 | -0.063 | -0.093 | -0.034 | 84 | 147 | 0.000 |
| bm25top5 | 0.494 [0.463, 0.526] | 1000 | 155.934 | 0.975 | 0.992 | 0.034 | 0.000 | 0 | 0.567 | 0.815 | 23.062 | -0.093 | -0.123 | -0.064 | 73 | 166 | 0.000 |
| bm25top5_vgc_text@0.8 | 0.494 [0.462, 0.525] | 1000 | 145.053 | 0.976 | 0.990 | 0.032 | 0.000 | 0 | 0.343 | 0.462 | 37.979 | -0.093 | -0.124 | -0.063 | 77 | 170 | 0.000 |
| dense10 | 0.664 [0.635, 0.694] | 1000 | 303.923 | 0.951 | 1.000 | 0.001 | 0.000 | 0 | 0.456 | 0.607 | 29.816 | 0.077 | 0.050 | 0.104 | 144 | 67 | 0.000 |
| dense10_vgc@0.5 | 0.549 [0.519, 0.581] | 1000 | 188.275 | 0.969 | 1.000 | 0.003 | 0.000 | 0 | 0.617 | 0.858 | 22.951 | -0.038 | -0.068 | -0.009 | 97 | 135 | 0.015 |
| dense10_vgc_text@0.8 | 0.658 [0.628, 0.687] | 1000 | 280.555 | 0.954 | 1.000 | 0.001 | 0.000 | 0 | 0.443 | 0.592 | 30.584 | 0.071 | 0.042 | 0.100 | 151 | 80 | 0.000 |
| dense5 | 0.638 [0.609, 0.669] | 1000 | 151.814 | 0.975 | 1.000 | 0.004 | 0.000 | 0 | 0.531 | 0.752 | 25.835 | 0.051 | 0.022 | 0.080 | 135 | 84 | 0.001 |
| dense5_vgc_text@0.8 | 0.631 [0.601, 0.662] | 1000 | 139.649 | 0.977 | 0.998 | 0.003 | 0.000 | 0 | 0.346 | 0.458 | 37.469 | 0.044 | 0.014 | 0.073 | 138 | 94 | 0.005 |
| easytool | 0.594 [0.563, 0.625] | 1000 | 5037.000 | 0.180 | 1.000 | 0.037 | 0.000 | 0 | 0.701 | 0.990 | 26.342 | 0.007 | -0.012 | 0.027 | 53 | 46 | 0.547 |
| inverse@0.5 | 0.484 [0.453, 0.515] | 1000 | 3601.000 | 0.414 | 1.000 | 0.062 | 0.000 | 0 | 0.598 | 0.947 | 35.205 | -0.103 | -0.132 | -0.074 | 57 | 160 | 0.000 |
| inverse@0.8 | 0.538 [0.506, 0.569] | 1000 | 5653.000 | 0.080 | 1.000 | 0.066 | 0.000 | 0 | 0.729 | 1.108 | 41.931 | -0.049 | -0.070 | -0.028 | 36 | 85 | 0.000 |
| inverse@0.95 | 0.568 [0.537, 0.599] | 1000 | 6070.000 | 0.012 | 1.000 | 0.072 | 0.000 | 0 | 0.722 | 1.088 | 51.629 | -0.019 | -0.034 | -0.005 | 18 | 37 | 0.014 |
| opaque_none | 0.366 [0.335, 0.395] | 1000 | 6405.000 | -0.042 | 0.992 | 0.003 | 0.000 | 0 | 0.790 | 0.977 | 41.287 | -0.221 | -0.251 | -0.191 | 27 | 248 | 0.000 |
| opaque_scrub_none | 0.321 [0.292, 0.351] | 1000 | 6485.000 | -0.056 | 0.997 | 0.005 | 0.000 | 0 | 0.738 | 0.893 | 41.970 | -0.266 | -0.297 | -0.235 | 25 | 291 | 0.000 |
| opaque_scrub_vgc@0.5 | 0.199 [0.174, 0.224] | 1000 | 3887.000 | 0.367 | 0.992 | 0.000 | 0.000 | 0 | 0.333 | 0.367 | 58.318 | -0.388 | -0.423 | -0.353 | 37 | 425 | 0.000 |
| opaque_scrub_vgc@0.8 | 0.289 [0.261, 0.318] | 1000 | 5973.000 | 0.028 | 0.997 | 0.001 | 0.000 | 0 | 0.705 | 0.896 | 36.817 | -0.298 | -0.330 | -0.265 | 32 | 330 | 0.000 |
| opaque_scrub_vgc@0.95 | 0.331 [0.301, 0.361] | 1000 | 6407.000 | -0.043 | 0.995 | 0.006 | 0.000 | 0 | 0.728 | 0.882 | 42.049 | -0.256 | -0.287 | -0.225 | 27 | 283 | 0.000 |
| opaque_vgc@0.5 | 0.211 [0.187, 0.237] | 1000 | 3862.000 | 0.371 | 0.992 | 0.000 | 0.000 | 0 | 0.609 | 0.798 | 32.610 | -0.376 | -0.410 | -0.341 | 39 | 415 | 0.000 |
| opaque_vgc@0.8 | 0.337 [0.307, 0.367] | 1000 | 5909.000 | 0.038 | 0.996 | 0.004 | 0.000 | 0 | 0.397 | 0.450 | 61.264 | -0.250 | -0.281 | -0.220 | 25 | 275 | 0.000 |
| opaque_vgc@0.95 | 0.387 [0.356, 0.418] | 1000 | 6330.000 | -0.030 | 0.992 | 0.004 | 0.000 | 0 | 0.415 | 0.457 | 62.369 | -0.200 | -0.229 | -0.170 | 29 | 229 | 0.000 |
| random@0.5_s0 | 0.478 [0.447, 0.510] | 1000 | 3607.000 | 0.413 | 1.000 | 0.066 | 0.000 | 0 | 0.492 | 0.821 | 39.724 | -0.109 | -0.138 | -0.080 | 58 | 167 | 0.000 |
| random@0.5_s1 | 0.493 [0.462, 0.524] | 1000 | 3597.000 | 0.415 | 1.000 | 0.071 | 0.000 | 0 | 0.564 | 0.917 | 36.770 | -0.094 | -0.123 | -0.066 | 60 | 154 | 0.000 |
| random@0.5_s2 | 0.482 [0.452, 0.514] | 1000 | 3596.000 | 0.415 | 1.000 | 0.046 | 0.000 | 0 | 0.446 | 0.781 | 41.990 | -0.105 | -0.133 | -0.077 | 56 | 161 | 0.000 |
| random@0.8_s0 | 0.558 [0.528, 0.590] | 1000 | 5646.000 | 0.081 | 1.000 | 0.048 | 0.000 | 0 | 0.662 | 1.045 | 45.910 | -0.029 | -0.050 | -0.008 | 43 | 72 | 0.009 |
| random@0.8_s1 | 0.554 [0.522, 0.586] | 1000 | 5645.000 | 0.081 | 1.000 | 0.051 | 0.000 | 0 | 0.647 | 1.013 | 43.702 | -0.033 | -0.055 | -0.010 | 48 | 81 | 0.005 |
| random@0.8_s2 | 0.548 [0.517, 0.580] | 1000 | 5647.000 | 0.081 | 1.000 | 0.057 | 0.000 | 0 | 0.677 | 0.946 | 56.991 | -0.039 | -0.061 | -0.017 | 42 | 81 | 0.001 |
| random@0.95_s0 | 0.583 [0.553, 0.614] | 1000 | 6069.000 | 0.012 | 1.000 | 0.071 | 0.000 | 0 | 0.711 | 0.979 | 57.053 | -0.004 | -0.016 | 0.008 | 17 | 21 | 0.627 |
| random@0.95_s1 | 0.579 [0.548, 0.609] | 1000 | 6069.000 | 0.012 | 1.000 | 0.070 | 0.000 | 0 | 0.737 | 1.143 | 42.481 | -0.008 | -0.021 | 0.004 | 17 | 25 | 0.280 |
| random@0.95_s2 | 0.580 [0.549, 0.610] | 1000 | 6066.000 | 0.013 | 1.000 | 0.075 | 0.000 | 0 | 0.673 | 1.032 | 53.005 | -0.007 | -0.019 | 0.005 | 16 | 23 | 0.337 |
| selective_context@0.25 | 0.515 [0.483, 0.546] | 1000 | 3583.000 | 0.417 | 1.000 | 0.044 | 0.000 | 0 | 0.653 | 0.971 | 24.443 | -0.072 | -0.100 | -0.045 | 65 | 137 | 0.000 |
| selective_context@0.5 | 0.568 [0.538, 0.599] | 1000 | 4417.000 | 0.281 | 1.000 | 0.047 | 0.000 | 0 | 0.713 | 1.067 | 25.674 | -0.019 | -0.042 | 0.004 | 59 | 78 | 0.124 |
| selective_context@0.75 | 0.592 [0.560, 0.623] | 1000 | 5301.000 | 0.137 | 1.000 | 0.055 | 0.000 | 0 | 0.606 | 0.863 | 26.909 | 0.005 | -0.015 | 0.025 | 54 | 49 | 0.694 |
| vgc_contrast@0.5 | 0.542 [0.510, 0.573] | 1000 | 4868.000 | 0.208 | 1.000 | 0.062 | 0.000 | 0 | 0.701 | 1.072 | 26.187 | -0.045 | -0.068 | -0.023 | 45 | 90 | 0.000 |
| vgc_contrast@0.8 | 0.563 [0.532, 0.594] | 1000 | 5868.000 | 0.045 | 1.000 | 0.053 | 0.000 | 0 | 0.732 | 1.133 | 29.593 | -0.024 | -0.041 | -0.007 | 27 | 51 | 0.009 |
| vgc_contrast@0.95 | 0.581 [0.550, 0.610] | 1000 | 6093.000 | 0.008 | 1.000 | 0.061 | 0.000 | 0 | 0.822 | 1.265 | 29.368 | -0.006 | -0.018 | 0.006 | 15 | 21 | 0.405 |
| vgc_j70b@0.5 | 0.492 [0.460, 0.522] | 1000 | 3371.000 | 0.451 | 1.000 | 0.051 | 0.000 | 0 | 0.303 | 0.406 | 48.549 | -0.095 | -0.125 | -0.066 | 67 | 162 | 0.000 |
| vgc_j70b@0.8 | 0.532 [0.501, 0.561] | 1000 | 4570.000 | 0.256 | 1.000 | 0.062 | 0.000 | 0 | 0.595 | 0.966 | 40.533 | -0.055 | -0.081 | -0.030 | 61 | 116 | 0.000 |
| vgc_j70b@0.95 | 0.595 [0.564, 0.625] | 1000 | 6129.000 | 0.002 | 1.000 | 0.060 | 0.000 | 0 | 0.621 | 0.893 | 61.450 | 0.008 | -0.003 | 0.019 | 19 | 11 | 0.200 |
| vgc_k3@0.5 | 0.503 [0.471, 0.534] | 1000 | 3940.000 | 0.359 | 1.000 | 0.064 | 0.000 | 0 | 0.496 | 0.778 | 46.804 | -0.084 | -0.113 | -0.056 | 65 | 149 | 0.000 |
| vgc_k3@0.7 | 0.537 [0.506, 0.569] | 1000 | 5434.000 | 0.116 | 1.000 | 0.036 | 0.000 | 0 | 0.683 | 1.029 | 47.951 | -0.050 | -0.075 | -0.026 | 52 | 102 | 0.000 |
| vgc_k3@0.8 | 0.563 [0.531, 0.594] | 1000 | 5818.000 | 0.053 | 1.000 | 0.064 | 0.000 | 0 | 0.742 | 1.071 | 52.351 | -0.024 | -0.045 | -0.003 | 42 | 66 | 0.026 |
| vgc_k3@0.9 | 0.575 [0.545, 0.607] | 1000 | 5980.000 | 0.027 | 1.000 | 0.064 | 0.000 | 0 | 0.706 | 0.940 | 61.629 | -0.012 | -0.030 | 0.006 | 33 | 45 | 0.213 |
| vgc_k3@0.95 | 0.577 [0.545, 0.608] | 1000 | 6065.000 | 0.013 | 1.000 | 0.075 | 0.000 | 0 | 0.643 | 0.920 | 61.757 | -0.010 | -0.023 | 0.003 | 17 | 27 | 0.174 |
| vgc_kind_a | 0.481 [0.452, 0.513] | 1000 | 3601.000 | 0.414 | 1.000 | 0.046 | 0.000 | 0 | 0.544 | 0.848 | 39.299 | -0.106 | -0.134 | -0.077 | 59 | 165 | 0.000 |
| vgc_kind_b | 0.550 [0.519, 0.581] | 1000 | 5648.000 | 0.081 | 1.000 | 0.055 | 0.000 | 0 | 0.603 | 0.985 | 43.369 | -0.037 | -0.059 | -0.015 | 46 | 83 | 0.001 |
| vgc_text_j70b@0.5 | 0.494 [0.462, 0.525] | 1000 | 3371.000 | 0.451 | 1.000 | 0.050 | 0.000 | 0 | 0.294 | 0.390 | 46.373 | -0.093 | -0.123 | -0.063 | 71 | 164 | 0.000 |
| vgc_text_j70b@0.8 | 0.527 [0.495, 0.556] | 1000 | 4570.000 | 0.256 | 1.000 | 0.064 | 0.000 | 0 | 0.328 | 0.433 | 47.585 | -0.060 | -0.086 | -0.034 | 61 | 121 | 0.000 |
| vgc_text_j70b@0.95 | 0.594 [0.563, 0.623] | 1000 | 6129.000 | 0.002 | 1.000 | 0.069 | 0.000 | 0 | 0.371 | 0.486 | 45.249 | 0.007 | -0.004 | 0.018 | 20 | 13 | 0.296 |
| xfer_vgc@0.5 | 0.494 [0.463, 0.525] | 1000 | 4217.000 | 0.314 | 1.000 | 0.052 | 0.000 | 0 | 0.501 | 0.834 | 44.042 | -0.093 | -0.121 | -0.065 | 57 | 150 | 0.000 |
| xfer_vgc@0.8 | 0.558 [0.528, 0.589] | 1000 | 5835.000 | 0.050 | 1.000 | 0.067 | 0.000 | 0 | 0.696 | 1.026 | 45.939 | -0.029 | -0.050 | -0.008 | 41 | 70 | 0.008 |
| xfer_vgc@0.95 | 0.569 [0.538, 0.599] | 1000 | 6027.000 | 0.019 | 1.000 | 0.057 | 0.000 | 0 | 0.623 | 0.930 | 57.776 | -0.018 | -0.035 | -0.001 | 30 | 48 | 0.054 |

## qwen2.5_7b-instruct-q8_0 · bfcl

| condition | selection | arguments | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.995 [0.988, 1.000] | 0.957 [0.940, 0.972] | 600 | 266.803 | 0.000 | 0.997 | 0.000 | 0.000 | 0 | 2.653 | 4.614 | 16.010 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.993 [0.987, 0.998] | 0.897 [0.872, 0.920] | 600 | 253.672 | 0.049 | 0.995 | 0.000 | 0.000 | 0 | 2.784 | 4.492 | 15.571 | -0.060 | -0.083 | -0.038 | 6 | 42 | 0.000 |
| first@0.5 | 0.993 [0.987, 0.998] | 0.873 [0.845, 0.898] | 600 | 236.263 | 0.114 | 0.997 | 0.002 | 0.000 | 0 | 2.796 | 4.554 | 15.709 | -0.083 | -0.110 | -0.057 | 10 | 60 | 0.000 |
| first@0.25 | 0.992 [0.983, 0.998] | 0.822 [0.790, 0.850] | 600 | 218.912 | 0.180 | 0.993 | 0.002 | 0.000 | 0 | 2.788 | 4.455 | 16.015 | -0.135 | -0.167 | -0.105 | 9 | 90 | 0.000 |
| last@0.75 | 0.992 [0.983, 0.998] | 0.948 [0.930, 0.965] | 600 | 249.133 | 0.066 | 0.993 | 0.000 | 0.000 | 0 | 2.903 | 4.592 | 15.214 | -0.008 | -0.022 | 0.003 | 5 | 10 | 0.302 |
| last@0.5 | 0.993 [0.987, 0.998] | 0.943 [0.923, 0.962] | 600 | 231.348 | 0.133 | 0.995 | 0.000 | 0.002 | 0 | 2.777 | 4.383 | 16.075 | -0.013 | -0.030 | 0.003 | 9 | 17 | 0.169 |
| last@0.25 | 0.988 [0.978, 0.997] | 0.870 [0.843, 0.895] | 600 | 214.180 | 0.197 | 0.990 | 0.000 | 0.000 | 0 | 2.712 | 4.297 | 16.525 | -0.087 | -0.115 | -0.060 | 10 | 62 | 0.000 |
| llmlingua2@0.75 | 0.997 [0.992, 1.000] | 0.960 [0.943, 0.975] | 600 | 247.462 | 0.072 | 0.998 | 0.000 | 0.000 | 0 | 2.776 | 4.441 | 15.821 | 0.003 | -0.008 | 0.015 | 7 | 5 | 0.774 |
| llmlingua2@0.5 | 0.995 [0.988, 1.000] | 0.923 [0.902, 0.943] | 600 | 231.520 | 0.132 | 0.997 | 0.000 | 0.000 | 0 | 2.771 | 4.309 | 16.060 | -0.033 | -0.052 | -0.015 | 6 | 26 | 0.001 |
| llmlingua2@0.25 | 0.990 [0.982, 0.997] | 0.807 [0.773, 0.838] | 600 | 215.825 | 0.191 | 0.992 | 0.000 | 0.000 | 0 | 2.716 | 4.180 | 16.473 | -0.150 | -0.182 | -0.120 | 7 | 97 | 0.000 |
| no_desc | 0.990 [0.982, 0.997] | 0.833 [0.803, 0.862] | 600 | 164.297 | 0.384 | 0.995 | 0.003 | 0.000 | 0 | 2.597 | 3.932 | 17.343 | -0.123 | -0.153 | -0.095 | 9 | 83 | 0.000 |
| vgc@0.95 | 0.992 [0.983, 0.998] | 0.925 [0.902, 0.945] | 600 | 226.957 | 0.149 | 0.995 | 0.003 | 0.000 | 0 | 2.973 | 4.734 | 14.963 | -0.032 | -0.050 | -0.015 | 4 | 23 | 0.000 |
| vgc@0.9 | 0.992 [0.983, 0.998] | 0.925 [0.902, 0.945] | 600 | 226.522 | 0.151 | 0.995 | 0.003 | 0.000 | 0 | 2.051 | 3.466 | 19.903 | -0.032 | -0.050 | -0.015 | 4 | 23 | 0.000 |
| vgc@0.8 | 0.992 [0.983, 0.998] | 0.925 [0.902, 0.947] | 600 | 209.460 | 0.215 | 0.995 | 0.003 | 0.000 | 0 | 2.467 | 4.070 | 17.332 | -0.032 | -0.052 | -0.013 | 8 | 27 | 0.002 |
| vgc@0.7 | 0.992 [0.983, 0.998] | 0.925 [0.902, 0.947] | 600 | 209.350 | 0.215 | 0.995 | 0.003 | 0.000 | 0 | 2.006 | 3.340 | 20.955 | -0.032 | -0.052 | -0.013 | 8 | 27 | 0.002 |
| vgc@0.5 | 0.990 [0.982, 0.997] | 0.893 [0.868, 0.918] | 600 | 183.702 | 0.311 | 0.993 | 0.003 | 0.000 | 0 | 2.451 | 4.013 | 17.431 | -0.063 | -0.090 | -0.038 | 12 | 50 | 0.000 |
| vgc_text@0.95 | 0.993 [0.987, 0.998] | 0.943 [0.925, 0.962] | 600 | 228.787 | 0.142 | 0.997 | 0.003 | 0.000 | 0 | 2.525 | 4.276 | 16.853 | -0.013 | -0.028 | 0.000 | 5 | 13 | 0.096 |
| vgc_text@0.9 | 0.993 [0.987, 0.998] | 0.943 [0.925, 0.962] | 600 | 228.315 | 0.144 | 0.997 | 0.003 | 0.000 | 0 | 2.022 | 3.230 | 20.535 | -0.013 | -0.028 | 0.000 | 5 | 13 | 0.096 |
| vgc_text@0.8 | 0.995 [0.988, 1.000] | 0.942 [0.922, 0.960] | 600 | 211.077 | 0.209 | 0.998 | 0.003 | 0.000 | 0 | 2.470 | 4.242 | 17.290 | -0.015 | -0.032 | 0.002 | 8 | 17 | 0.108 |
| vgc_text@0.7 | 0.995 [0.988, 1.000] | 0.942 [0.922, 0.960] | 600 | 210.967 | 0.209 | 0.998 | 0.003 | 0.000 | 0 | 2.021 | 3.284 | 20.392 | -0.015 | -0.032 | 0.002 | 8 | 17 | 0.108 |
| vgc_text@0.5 | 0.993 [0.987, 0.998] | 0.910 [0.887, 0.932] | 600 | 185.298 | 0.305 | 0.997 | 0.003 | 0.000 | 0 | 2.532 | 3.982 | 17.078 | -0.047 | -0.070 | -0.023 | 12 | 40 | 0.000 |
| drop_description | 0.993 [0.987, 0.998] | 0.957 [0.938, 0.973] | 600 | 236.518 | 0.114 | 0.997 | 0.002 | 0.000 | 0 | 2.830 | 4.519 | 15.388 | 0.000 | -0.010 | 0.010 | 5 | 5 | 1.000 |
| drop_param_description | 0.997 [0.992, 1.000] | 0.830 [0.800, 0.858] | 600 | 194.582 | 0.271 | 0.998 | 0.000 | 0.000 | 0 | 2.770 | 4.379 | 16.088 | -0.127 | -0.157 | -0.097 | 10 | 86 | 0.000 |
| drop_optional_property | 0.993 [0.987, 0.998] | 0.865 [0.838, 0.892] | 600 | 235.412 | 0.118 | 0.995 | 0.000 | 0.000 | 0 | 2.875 | 4.668 | 15.190 | -0.092 | -0.117 | -0.068 | 3 | 58 | 0.000 |
| drop_enum | 0.992 [0.983, 0.998] | 0.923 [0.900, 0.943] | 600 | 260.327 | 0.024 | 0.993 | 0.000 | 0.000 | 0 | 2.604 | 4.710 | 16.109 | -0.033 | -0.050 | -0.018 | 2 | 22 | 0.000 |
| drop_default | 0.995 [0.988, 1.000] | 0.947 [0.928, 0.963] | 600 | 265.022 | 0.007 | 0.997 | 0.000 | 0.000 | 0 | 2.279 | 4.071 | 18.018 | -0.010 | -0.020 | -0.002 | 1 | 7 | 0.070 |
| easytool | 0.993 [0.987, 0.998] | 0.915 [0.892, 0.937] | 600 | 245.577 | 0.080 | 0.995 | 0.000 | 0.000 | 0 | 1.406 | 2.295 | 29.772 | -0.042 | -0.062 | -0.023 | 5 | 30 | 0.000 |
| inverse@0.5 | 0.992 [0.983, 0.998] | 0.785 [0.753, 0.817] | 600 | 183.682 | 0.312 | 0.995 | 0.003 | 0.000 | 0 | 1.030 | 1.635 | 41.963 | -0.172 | -0.205 | -0.138 | 8 | 111 | 0.000 |
| inverse@0.8 | 0.988 [0.978, 0.997] | 0.827 [0.797, 0.857] | 600 | 209.723 | 0.214 | 0.993 | 0.002 | 0.000 | 0 | 0.965 | 1.522 | 44.473 | -0.130 | -0.158 | -0.103 | 2 | 80 | 0.000 |
| inverse@0.95 | 0.988 [0.978, 0.997] | 0.848 [0.820, 0.877] | 600 | 227.178 | 0.149 | 0.992 | 0.002 | 0.000 | 0 | 0.985 | 1.666 | 43.756 | -0.108 | -0.135 | -0.083 | 2 | 67 | 0.000 |
| opaque_none | 0.990 [0.982, 0.997] | 0.950 [0.932, 0.967] | 600 | 265.180 | 0.006 | 0.992 | 0.000 | 0.000 | 0 | 1.173 | 1.875 | 34.543 | -0.007 | -0.018 | 0.005 | 4 | 8 | 0.388 |
| opaque_scrub_none | 0.988 [0.978, 0.995] | 0.948 [0.930, 0.967] | 600 | 265.277 | 0.006 | 0.990 | 0.000 | 0.000 | 0 | 1.203 | 1.843 | 34.222 | -0.008 | -0.020 | 0.003 | 4 | 9 | 0.267 |
| opaque_scrub_vgc@0.5 | 0.925 [0.902, 0.945] | 0.830 [0.800, 0.858] | 600 | 182.073 | 0.318 | 0.957 | 0.000 | 0.000 | 0 | 0.767 | 1.191 | 53.925 | -0.127 | -0.157 | -0.097 | 9 | 85 | 0.000 |
| opaque_scrub_vgc@0.8 | 0.957 [0.940, 0.972] | 0.888 [0.862, 0.912] | 600 | 207.850 | 0.221 | 0.967 | 0.000 | 0.000 | 0 | 1.143 | 1.750 | 36.459 | -0.068 | -0.095 | -0.043 | 10 | 51 | 0.000 |
| opaque_scrub_vgc@0.95 | 0.972 [0.958, 0.983] | 0.898 [0.873, 0.922] | 600 | 225.390 | 0.155 | 0.977 | 0.000 | 0.000 | 0 | 1.160 | 1.800 | 35.641 | -0.058 | -0.082 | -0.037 | 6 | 41 | 0.000 |
| opaque_vgc@0.5 | 0.925 [0.902, 0.945] | 0.830 [0.800, 0.858] | 600 | 182.078 | 0.318 | 0.953 | 0.000 | 0.000 | 0 | 1.059 | 1.704 | 38.411 | -0.127 | -0.157 | -0.097 | 9 | 85 | 0.000 |
| opaque_vgc@0.8 | 0.957 [0.940, 0.972] | 0.885 [0.858, 0.908] | 600 | 207.837 | 0.221 | 0.967 | 0.000 | 0.000 | 0 | 0.786 | 1.219 | 52.328 | -0.072 | -0.098 | -0.047 | 10 | 53 | 0.000 |
| opaque_vgc@0.95 | 0.972 [0.958, 0.983] | 0.895 [0.868, 0.918] | 600 | 225.333 | 0.155 | 0.978 | 0.000 | 0.000 | 0 | 0.788 | 1.243 | 52.070 | -0.062 | -0.083 | -0.042 | 4 | 41 | 0.000 |
| random@0.5_s0 | 0.985 [0.975, 0.993] | 0.823 [0.793, 0.853] | 600 | 183.688 | 0.312 | 0.988 | 0.003 | 0.000 | 0 | 0.798 | 1.245 | 53.235 | -0.133 | -0.163 | -0.103 | 8 | 88 | 0.000 |
| random@0.5_s1 | 0.983 [0.973, 0.993] | 0.822 [0.790, 0.853] | 600 | 183.818 | 0.311 | 0.987 | 0.003 | 0.000 | 0 | 0.862 | 1.333 | 50.258 | -0.135 | -0.167 | -0.103 | 11 | 92 | 0.000 |
| random@0.5_s2 | 0.988 [0.980, 0.995] | 0.830 [0.800, 0.858] | 600 | 183.905 | 0.311 | 0.992 | 0.003 | 0.000 | 0 | 0.786 | 1.207 | 56.027 | -0.127 | -0.157 | -0.097 | 8 | 84 | 0.000 |
| random@0.8_s0 | 0.988 [0.978, 0.997] | 0.868 [0.842, 0.895] | 600 | 209.295 | 0.216 | 0.990 | 0.002 | 0.000 | 0 | 0.926 | 1.462 | 46.332 | -0.088 | -0.115 | -0.063 | 6 | 59 | 0.000 |
| random@0.8_s1 | 0.985 [0.975, 0.993] | 0.868 [0.840, 0.893] | 600 | 209.695 | 0.214 | 0.987 | 0.002 | 0.000 | 0 | 0.967 | 1.561 | 44.948 | -0.088 | -0.117 | -0.062 | 10 | 63 | 0.000 |
| random@0.8_s2 | 0.987 [0.977, 0.995] | 0.877 [0.848, 0.902] | 600 | 209.685 | 0.214 | 0.993 | 0.003 | 0.000 | 0 | 0.959 | 1.629 | 44.449 | -0.080 | -0.107 | -0.055 | 8 | 56 | 0.000 |
| random@0.95_s0 | 0.990 [0.982, 0.997] | 0.882 [0.855, 0.907] | 600 | 226.738 | 0.150 | 0.992 | 0.002 | 0.000 | 0 | 0.977 | 1.672 | 43.467 | -0.075 | -0.098 | -0.053 | 3 | 48 | 0.000 |
| random@0.95_s1 | 0.988 [0.978, 0.997] | 0.875 [0.847, 0.902] | 600 | 227.038 | 0.149 | 0.990 | 0.002 | 0.000 | 0 | 1.033 | 1.659 | 41.596 | -0.082 | -0.107 | -0.057 | 7 | 56 | 0.000 |
| random@0.95_s2 | 0.992 [0.983, 0.998] | 0.898 [0.873, 0.922] | 600 | 227.030 | 0.149 | 0.993 | 0.002 | 0.000 | 0 | 0.928 | 1.631 | 45.342 | -0.058 | -0.080 | -0.037 | 5 | 40 | 0.000 |
| selective_context@0.25 | 0.985 [0.975, 0.993] | 0.865 [0.838, 0.892] | 600 | 218.210 | 0.182 | 0.988 | 0.000 | 0.000 | 0 | 1.418 | 2.231 | 30.314 | -0.092 | -0.118 | -0.067 | 8 | 63 | 0.000 |
| selective_context@0.5 | 0.995 [0.988, 1.000] | 0.903 [0.880, 0.928] | 600 | 233.752 | 0.124 | 0.997 | 0.000 | 0.000 | 0 | 1.497 | 2.210 | 28.649 | -0.053 | -0.077 | -0.032 | 8 | 40 | 0.000 |
| selective_context@0.75 | 0.993 [0.987, 0.998] | 0.937 [0.917, 0.955] | 600 | 249.557 | 0.065 | 0.997 | 0.000 | 0.000 | 0 | 1.096 | 1.824 | 37.833 | -0.020 | -0.037 | -0.005 | 5 | 17 | 0.017 |
| vgc_j70b@0.5 | 0.990 [0.982, 0.997] | 0.893 [0.868, 0.918] | 600 | 182.343 | 0.317 | 0.993 | 0.003 | 0.000 | 0 | 0.791 | 1.192 | 53.273 | -0.063 | -0.090 | -0.038 | 13 | 51 | 0.000 |
| vgc_j70b@0.8 | 0.990 [0.982, 0.997] | 0.908 [0.885, 0.932] | 600 | 192.887 | 0.277 | 0.993 | 0.003 | 0.000 | 0 | 0.825 | 1.259 | 53.369 | -0.048 | -0.072 | -0.027 | 11 | 40 | 0.000 |
| vgc_j70b@0.95 | 0.993 [0.987, 0.998] | 0.933 [0.912, 0.952] | 600 | 240.733 | 0.098 | 0.995 | 0.002 | 0.000 | 0 | 0.761 | 1.147 | 56.940 | -0.023 | -0.037 | -0.012 | 1 | 15 | 0.001 |
| vgc_k3@0.5 | 0.987 [0.977, 0.995] | 0.902 [0.877, 0.925] | 600 | 185.890 | 0.303 | 0.990 | 0.003 | 0.000 | 0 | 0.706 | 1.118 | 61.002 | -0.055 | -0.080 | -0.032 | 12 | 45 | 0.000 |
| vgc_k3@0.7 | 0.990 [0.982, 0.997] | 0.923 [0.902, 0.945] | 600 | 206.235 | 0.227 | 0.995 | 0.005 | 0.000 | 0 | 0.971 | 1.515 | 44.961 | -0.033 | -0.055 | -0.013 | 11 | 31 | 0.003 |
| vgc_k3@0.8 | 0.992 [0.983, 0.998] | 0.922 [0.898, 0.942] | 600 | 215.038 | 0.194 | 0.995 | 0.003 | 0.000 | 0 | 1.014 | 1.619 | 43.071 | -0.035 | -0.055 | -0.017 | 7 | 28 | 0.001 |
| vgc_k3@0.9 | 0.993 [0.987, 0.998] | 0.928 [0.905, 0.947] | 600 | 225.595 | 0.154 | 0.995 | 0.002 | 0.000 | 0 | 0.970 | 1.762 | 43.528 | -0.028 | -0.047 | -0.012 | 6 | 23 | 0.002 |
| vgc_k3@0.95 | 0.993 [0.987, 0.998] | 0.923 [0.900, 0.943] | 600 | 232.197 | 0.130 | 0.995 | 0.002 | 0.000 | 0 | 0.791 | 1.260 | 54.171 | -0.033 | -0.050 | -0.018 | 2 | 22 | 0.000 |
| vgc_keepstruct@0.5 | 0.992 [0.983, 0.998] | 0.912 [0.888, 0.935] | 600 | 184.390 | 0.309 | 0.995 | 0.003 | 0.000 | 0 | 1.218 | 1.800 | 35.259 | -0.045 | -0.068 | -0.022 | 12 | 39 | 0.000 |
| vgc_keepstruct@0.8 | 0.997 [0.992, 1.000] | 0.943 [0.923, 0.962] | 600 | 210.812 | 0.210 | 0.998 | 0.002 | 0.000 | 0 | 1.047 | 1.663 | 40.235 | -0.013 | -0.030 | 0.003 | 8 | 16 | 0.152 |
| vgc_kind_a | 0.995 [0.988, 1.000] | 0.945 [0.925, 0.963] | 600 | 210.778 | 0.210 | 0.997 | 0.002 | 0.000 | 0 | 0.824 | 1.292 | 52.419 | -0.012 | -0.027 | 0.003 | 6 | 13 | 0.167 |
| vgc_kind_b | 0.995 [0.988, 1.000] | 0.945 [0.925, 0.963] | 600 | 217.542 | 0.185 | 0.997 | 0.002 | 0.000 | 0 | 0.864 | 1.338 | 49.981 | -0.012 | -0.025 | 0.002 | 4 | 11 | 0.118 |
| vgc_text_j70b@0.5 | 0.992 [0.983, 0.998] | 0.913 [0.890, 0.935] | 600 | 184.043 | 0.310 | 0.995 | 0.003 | 0.000 | 0 | 0.782 | 1.180 | 53.427 | -0.043 | -0.067 | -0.020 | 12 | 38 | 0.000 |
| vgc_text_j70b@0.8 | 0.992 [0.983, 0.998] | 0.920 [0.900, 0.940] | 600 | 193.702 | 0.274 | 0.995 | 0.003 | 0.000 | 0 | 0.794 | 1.187 | 53.044 | -0.037 | -0.058 | -0.017 | 11 | 33 | 0.001 |
| vgc_text_j70b@0.95 | 0.997 [0.992, 1.000] | 0.950 [0.932, 0.967] | 600 | 242.855 | 0.090 | 0.998 | 0.002 | 0.000 | 0 | 0.824 | 1.259 | 51.088 | -0.007 | -0.015 | 0.000 | 1 | 5 | 0.219 |
| xfer_vgc@0.5 | 0.985 [0.975, 0.993] | 0.867 [0.838, 0.893] | 600 | 185.767 | 0.304 | 0.988 | 0.003 | 0.000 | 0 | 0.736 | 1.138 | 58.166 | -0.090 | -0.118 | -0.063 | 11 | 65 | 0.000 |
| xfer_vgc@0.8 | 0.990 [0.982, 0.997] | 0.902 [0.875, 0.923] | 600 | 214.548 | 0.196 | 0.992 | 0.000 | 0.000 | 0 | 1.002 | 1.561 | 42.268 | -0.055 | -0.078 | -0.033 | 8 | 41 | 0.000 |
| xfer_vgc@0.95 | 0.988 [0.978, 0.997] | 0.905 [0.880, 0.927] | 600 | 227.422 | 0.148 | 0.992 | 0.000 | 0.000 | 0 | 0.766 | 1.183 | 56.310 | -0.052 | -0.073 | -0.032 | 5 | 36 | 0.000 |
| xfer_vgc_text@0.5 | 0.993 [0.987, 0.998] | 0.910 [0.887, 0.933] | 600 | 188.518 | 0.293 | 0.997 | 0.003 | 0.000 | 0 | 1.072 | 1.676 | 39.248 | -0.047 | -0.070 | -0.023 | 11 | 39 | 0.000 |
| xfer_vgc_text@0.8 | 0.997 [0.992, 1.000] | 0.938 [0.918, 0.955] | 600 | 217.235 | 0.186 | 0.998 | 0.000 | 0.000 | 0 | 0.762 | 1.350 | 54.894 | -0.018 | -0.038 | 0.000 | 10 | 21 | 0.071 |
| xfer_vgc_text@0.95 | 0.993 [0.987, 0.998] | 0.942 [0.923, 0.958] | 600 | 230.223 | 0.137 | 0.997 | 0.000 | 0.000 | 0 | 0.786 | 1.230 | 54.666 | -0.015 | -0.032 | 0.000 | 7 | 16 | 0.093 |

## qwen2.5_7b-instruct-q8_0 · rotbench

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.697 [0.629, 0.766] | 0.349 [0.280, 0.423] | 0.297 [0.234, 0.366] | 175 | 1117.240 | 0.000 | 0.943 | 0.000 | 0.011 | 0 | 5.749 | 22.895 | 11.918 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.663 [0.594, 0.731] | 0.349 [0.280, 0.423] | 0.303 [0.240, 0.371] | 175 | 1003.177 | 0.102 | 0.937 | 0.000 | 0.011 | 0 | 5.769 | 24.950 | 11.464 | 0.006 | -0.040 | 0.051 | 9 | 8 | 1.000 |
| first@0.5 | 0.646 [0.571, 0.714] | 0.320 [0.257, 0.389] | 0.280 [0.217, 0.349] | 175 | 877.994 | 0.214 | 0.954 | 0.000 | 0.017 | 0 | 5.412 | 22.759 | 12.094 | -0.017 | -0.069 | 0.034 | 9 | 12 | 0.664 |
| first@0.25 | 0.634 [0.566, 0.703] | 0.320 [0.257, 0.389] | 0.257 [0.194, 0.320] | 175 | 756.434 | 0.323 | 0.943 | 0.000 | 0.017 | 0 | 5.336 | 26.647 | 12.725 | -0.040 | -0.091 | 0.011 | 7 | 14 | 0.189 |
| last@0.75 | 0.646 [0.577, 0.714] | 0.320 [0.251, 0.389] | 0.257 [0.200, 0.320] | 175 | 989.320 | 0.114 | 0.937 | 0.000 | 0.011 | 0 | 6.045 | 25.514 | 11.458 | -0.040 | -0.086 | 0.000 | 4 | 11 | 0.118 |
| last@0.5 | 0.634 [0.566, 0.703] | 0.354 [0.286, 0.423] | 0.286 [0.217, 0.349] | 175 | 862.989 | 0.228 | 0.937 | 0.000 | 0.023 | 0 | 5.610 | 24.746 | 12.302 | -0.011 | -0.069 | 0.046 | 12 | 14 | 0.845 |
| last@0.25 | 0.611 [0.537, 0.680] | 0.280 [0.211, 0.349] | 0.217 [0.154, 0.274] | 175 | 738.629 | 0.339 | 0.954 | 0.000 | 0.023 | 0 | 5.238 | 24.507 | 12.867 | -0.080 | -0.131 | -0.034 | 3 | 17 | 0.003 |
| llmlingua2@0.75 | 0.640 [0.571, 0.709] | 0.320 [0.257, 0.389] | 0.280 [0.217, 0.349] | 175 | 988.389 | 0.115 | 0.943 | 0.006 | 0.011 | 0 | 6.096 | 27.915 | 10.904 | -0.017 | -0.051 | 0.017 | 3 | 6 | 0.508 |
| llmlingua2@0.5 | 0.646 [0.577, 0.714] | 0.320 [0.257, 0.389] | 0.263 [0.200, 0.326] | 175 | 860.914 | 0.229 | 0.954 | 0.000 | 0.017 | 0 | 5.737 | 26.924 | 11.540 | -0.034 | -0.074 | 0.006 | 4 | 10 | 0.180 |
| llmlingua2@0.25 | 0.606 [0.531, 0.674] | 0.291 [0.229, 0.360] | 0.223 [0.160, 0.286] | 175 | 729.400 | 0.347 | 0.949 | 0.000 | 0.023 | 0 | 5.638 | 22.169 | 12.562 | -0.074 | -0.131 | -0.023 | 6 | 19 | 0.015 |
| no_desc | 0.634 [0.566, 0.703] | 0.297 [0.234, 0.371] | 0.240 [0.177, 0.303] | 175 | 472.531 | 0.577 | 0.966 | 0.000 | 0.017 | 0 | 4.753 | 21.693 | 13.514 | -0.057 | -0.114 | 0.000 | 8 | 18 | 0.076 |
| vgc@0.95 | 0.686 [0.617, 0.749] | 0.326 [0.263, 0.394] | 0.274 [0.211, 0.337] | 175 | 1027.274 | 0.081 | 0.943 | 0.000 | 0.017 | 0 | 5.909 | 26.546 | 11.370 | -0.023 | -0.069 | 0.023 | 6 | 10 | 0.454 |
| vgc@0.9 | 0.686 [0.617, 0.749] | 0.320 [0.257, 0.389] | 0.269 [0.206, 0.337] | 175 | 1027.274 | 0.081 | 0.943 | 0.000 | 0.017 | 0 | 4.149 | 14.964 | 16.572 | -0.029 | -0.074 | 0.011 | 5 | 10 | 0.302 |
| vgc@0.8 | 0.674 [0.606, 0.743] | 0.326 [0.263, 0.394] | 0.274 [0.211, 0.343] | 175 | 1002.617 | 0.103 | 0.937 | 0.000 | 0.011 | 0 | 5.138 | 27.999 | 12.330 | -0.023 | -0.069 | 0.017 | 6 | 10 | 0.454 |
| vgc@0.7 | 0.674 [0.606, 0.743] | 0.320 [0.257, 0.389] | 0.269 [0.206, 0.337] | 175 | 1002.617 | 0.103 | 0.937 | 0.000 | 0.011 | 0 | 3.857 | 16.684 | 16.024 | -0.029 | -0.074 | 0.011 | 5 | 10 | 0.302 |
| vgc@0.5 | 0.629 [0.554, 0.697] | 0.291 [0.229, 0.360] | 0.240 [0.183, 0.309] | 175 | 836.154 | 0.252 | 0.949 | 0.000 | 0.017 | 0 | 5.454 | 27.821 | 12.073 | -0.057 | -0.109 | -0.011 | 5 | 15 | 0.041 |
| vgc_text@0.95 | 0.680 [0.611, 0.749] | 0.326 [0.263, 0.394] | 0.274 [0.211, 0.343] | 175 | 1048.149 | 0.062 | 0.943 | 0.000 | 0.017 | 0 | 6.316 | 26.661 | 10.785 | -0.023 | -0.063 | 0.017 | 5 | 9 | 0.424 |
| vgc_text@0.9 | 0.680 [0.611, 0.749] | 0.326 [0.263, 0.394] | 0.274 [0.211, 0.343] | 175 | 1048.149 | 0.062 | 0.943 | 0.000 | 0.017 | 0 | 4.079 | 14.036 | 16.722 | -0.023 | -0.063 | 0.017 | 5 | 9 | 0.424 |
| vgc_text@0.8 | 0.680 [0.611, 0.749] | 0.326 [0.257, 0.394] | 0.274 [0.211, 0.343] | 175 | 1023.491 | 0.084 | 0.937 | 0.000 | 0.011 | 0 | 5.157 | 26.083 | 12.015 | -0.023 | -0.063 | 0.017 | 5 | 9 | 0.424 |
| vgc_text@0.7 | 0.674 [0.606, 0.743] | 0.331 [0.269, 0.400] | 0.280 [0.217, 0.349] | 175 | 1023.491 | 0.084 | 0.937 | 0.000 | 0.011 | 0 | 4.094 | 15.268 | 16.239 | -0.017 | -0.063 | 0.023 | 6 | 9 | 0.607 |
| vgc_text@0.5 | 0.640 [0.571, 0.709] | 0.291 [0.229, 0.360] | 0.251 [0.189, 0.320] | 175 | 858.400 | 0.232 | 0.943 | 0.000 | 0.017 | 0 | 5.876 | 28.352 | 11.617 | -0.046 | -0.091 | 0.000 | 5 | 13 | 0.096 |
| drop_description | 0.651 [0.577, 0.720] | 0.309 [0.240, 0.377] | 0.263 [0.200, 0.326] | 175 | 962.143 | 0.139 | 0.943 | 0.006 | 0.011 | 0 | 6.085 | 29.394 | 10.952 | -0.034 | -0.074 | 0.000 | 3 | 9 | 0.146 |
| drop_param_description | 0.629 [0.560, 0.697] | 0.309 [0.240, 0.377] | 0.257 [0.194, 0.320] | 175 | 629.571 | 0.436 | 0.954 | 0.000 | 0.017 | 0 | 5.584 | 21.182 | 13.047 | -0.040 | -0.086 | 0.006 | 5 | 12 | 0.143 |
| drop_optional_property | 0.680 [0.606, 0.749] | 0.349 [0.280, 0.417] | 0.269 [0.206, 0.331] | 175 | 801.274 | 0.283 | 0.943 | 0.000 | 0.023 | 0 | 5.397 | 22.807 | 12.189 | -0.029 | -0.069 | 0.006 | 3 | 8 | 0.227 |
| easytool | 0.686 [0.617, 0.754] | 0.343 [0.274, 0.417] | 0.286 [0.217, 0.354] | 175 | 918.543 | 0.178 | 0.954 | 0.000 | 0.017 | 0 | 2.604 | 9.093 | 26.914 | -0.011 | -0.051 | 0.029 | 5 | 7 | 0.774 |
| hist_vgc@0.5 | 0.663 [0.594, 0.731] | 0.320 [0.251, 0.389] | 0.274 [0.211, 0.343] | 175 | 860.160 | 0.230 | 0.943 | 0.000 | 0.017 | 0 | 2.475 | 9.991 | 27.542 | -0.023 | -0.074 | 0.029 | 8 | 12 | 0.503 |
| hist_vgc@0.8 | 0.691 [0.623, 0.760] | 0.326 [0.257, 0.394] | 0.269 [0.206, 0.331] | 175 | 1012.966 | 0.093 | 0.943 | 0.000 | 0.017 | 0 | 2.413 | 9.903 | 26.970 | -0.029 | -0.074 | 0.011 | 5 | 10 | 0.302 |
| hist_vgc@0.95 | 0.680 [0.611, 0.743] | 0.320 [0.257, 0.389] | 0.269 [0.206, 0.331] | 175 | 1034.400 | 0.074 | 0.937 | 0.000 | 0.023 | 0 | 2.667 | 9.396 | 25.130 | -0.029 | -0.069 | 0.011 | 4 | 9 | 0.267 |
| hist_vgc_text@0.5 | 0.669 [0.594, 0.737] | 0.314 [0.251, 0.383] | 0.274 [0.211, 0.343] | 175 | 880.743 | 0.212 | 0.943 | 0.000 | 0.017 | 0 | 2.397 | 8.757 | 28.537 | -0.023 | -0.069 | 0.023 | 6 | 10 | 0.454 |
| hist_vgc_text@0.8 | 0.691 [0.623, 0.754] | 0.337 [0.269, 0.406] | 0.274 [0.211, 0.343] | 175 | 1032.383 | 0.076 | 0.937 | 0.000 | 0.023 | 0 | 2.208 | 10.957 | 31.666 | -0.023 | -0.063 | 0.017 | 5 | 9 | 0.424 |
| hist_vgc_text@0.95 | 0.680 [0.611, 0.749] | 0.343 [0.274, 0.417] | 0.280 [0.217, 0.349] | 175 | 1053.817 | 0.057 | 0.937 | 0.000 | 0.017 | 0 | 2.582 | 9.053 | 26.867 | -0.017 | -0.051 | 0.017 | 3 | 6 | 0.508 |
| inverse@0.5 | 0.663 [0.594, 0.731] | 0.314 [0.251, 0.383] | 0.274 [0.211, 0.337] | 175 | 837.086 | 0.251 | 0.954 | 0.000 | 0.011 | 0 | 1.782 | 6.383 | 39.572 | -0.023 | -0.074 | 0.029 | 8 | 12 | 0.503 |
| inverse@0.8 | 0.686 [0.617, 0.754] | 0.366 [0.297, 0.434] | 0.314 [0.246, 0.383] | 175 | 1003.251 | 0.102 | 0.943 | 0.000 | 0.011 | 0 | 1.676 | 5.150 | 41.293 | 0.017 | -0.023 | 0.057 | 8 | 5 | 0.581 |
| inverse@0.95 | 0.680 [0.611, 0.749] | 0.349 [0.280, 0.423] | 0.303 [0.234, 0.371] | 175 | 1026.149 | 0.082 | 0.954 | 0.000 | 0.011 | 0 | 1.747 | 6.150 | 38.225 | 0.006 | -0.040 | 0.051 | 8 | 7 | 1.000 |
| random@0.5_s0 | 0.623 [0.554, 0.697] | 0.320 [0.251, 0.389] | 0.269 [0.206, 0.337] | 175 | 835.703 | 0.252 | 0.954 | 0.000 | 0.017 | 0 | 1.476 | 5.514 | 44.261 | -0.029 | -0.086 | 0.029 | 10 | 15 | 0.424 |
| random@0.5_s1 | 0.657 [0.583, 0.726] | 0.331 [0.263, 0.406] | 0.280 [0.217, 0.349] | 175 | 835.040 | 0.253 | 0.966 | 0.000 | 0.023 | 0 | 1.497 | 5.179 | 46.443 | -0.017 | -0.069 | 0.029 | 8 | 11 | 0.648 |
| random@0.5_s2 | 0.651 [0.583, 0.720] | 0.314 [0.246, 0.383] | 0.257 [0.194, 0.326] | 175 | 837.137 | 0.251 | 0.949 | 0.000 | 0.017 | 0 | 1.367 | 4.719 | 49.695 | -0.040 | -0.091 | 0.011 | 7 | 14 | 0.189 |
| random@0.8_s0 | 0.651 [0.577, 0.720] | 0.349 [0.280, 0.417] | 0.286 [0.217, 0.349] | 175 | 1003.497 | 0.102 | 0.937 | 0.000 | 0.011 | 0 | 1.530 | 5.556 | 42.584 | -0.011 | -0.063 | 0.040 | 9 | 11 | 0.824 |
| random@0.8_s1 | 0.669 [0.600, 0.731] | 0.343 [0.274, 0.411] | 0.291 [0.229, 0.354] | 175 | 1003.743 | 0.102 | 0.943 | 0.000 | 0.011 | 0 | 1.702 | 6.129 | 40.771 | -0.006 | -0.046 | 0.034 | 6 | 7 | 1.000 |
| random@0.8_s2 | 0.663 [0.594, 0.731] | 0.331 [0.263, 0.406] | 0.269 [0.206, 0.337] | 175 | 1003.697 | 0.102 | 0.949 | 0.000 | 0.011 | 0 | 1.837 | 5.803 | 39.322 | -0.029 | -0.074 | 0.011 | 5 | 10 | 0.302 |
| random@0.95_s0 | 0.680 [0.611, 0.749] | 0.354 [0.286, 0.429] | 0.291 [0.223, 0.360] | 175 | 1027.737 | 0.080 | 0.937 | 0.000 | 0.017 | 0 | 1.833 | 6.337 | 38.013 | -0.006 | -0.051 | 0.040 | 8 | 9 | 1.000 |
| random@0.95_s1 | 0.680 [0.611, 0.749] | 0.354 [0.286, 0.423] | 0.309 [0.240, 0.371] | 175 | 1028.097 | 0.080 | 0.954 | 0.000 | 0.011 | 0 | 1.789 | 5.411 | 40.626 | 0.011 | -0.023 | 0.046 | 6 | 4 | 0.754 |
| random@0.95_s2 | 0.680 [0.611, 0.749] | 0.360 [0.291, 0.429] | 0.303 [0.234, 0.371] | 175 | 1028.394 | 0.080 | 0.949 | 0.000 | 0.017 | 0 | 1.728 | 6.072 | 39.332 | 0.006 | -0.034 | 0.046 | 7 | 6 | 1.000 |
| selective_context@0.25 | 0.617 [0.549, 0.686] | 0.291 [0.229, 0.360] | 0.229 [0.166, 0.291] | 175 | 780.349 | 0.302 | 0.937 | 0.000 | 0.011 | 0 | 2.424 | 8.256 | 28.569 | -0.069 | -0.114 | -0.023 | 3 | 15 | 0.008 |
| selective_context@0.5 | 0.663 [0.600, 0.731] | 0.303 [0.240, 0.371] | 0.251 [0.189, 0.314] | 175 | 882.526 | 0.210 | 0.954 | 0.000 | 0.023 | 0 | 2.561 | 8.625 | 28.604 | -0.046 | -0.080 | -0.011 | 1 | 9 | 0.021 |
| selective_context@0.75 | 0.657 [0.589, 0.726] | 0.343 [0.274, 0.417] | 0.291 [0.229, 0.360] | 175 | 995.137 | 0.109 | 0.949 | 0.000 | 0.011 | 0 | 2.278 | 6.597 | 30.690 | -0.006 | -0.034 | 0.023 | 3 | 4 | 1.000 |
| vgc_j70b@0.5 | 0.640 [0.566, 0.709] | 0.309 [0.240, 0.383] | 0.263 [0.200, 0.331] | 175 | 837.474 | 0.250 | 0.960 | 0.000 | 0.017 | 0 | 1.441 | 4.630 | 48.406 | -0.034 | -0.074 | 0.006 | 4 | 10 | 0.180 |
| vgc_j70b@0.8 | 0.663 [0.594, 0.731] | 0.314 [0.251, 0.383] | 0.257 [0.200, 0.320] | 175 | 914.457 | 0.182 | 0.931 | 0.000 | 0.023 | 0 | 1.502 | 5.103 | 47.348 | -0.040 | -0.080 | 0.000 | 3 | 10 | 0.092 |
| vgc_j70b@0.95 | 0.680 [0.611, 0.749] | 0.326 [0.263, 0.394] | 0.286 [0.223, 0.349] | 175 | 1057.909 | 0.053 | 0.943 | 0.000 | 0.011 | 0 | 1.488 | 5.041 | 46.439 | -0.011 | -0.051 | 0.029 | 6 | 8 | 0.791 |
| vgc_k3@0.5 | 0.646 [0.577, 0.714] | 0.303 [0.240, 0.371] | 0.263 [0.206, 0.331] | 175 | 851.371 | 0.238 | 0.943 | 0.000 | 0.017 | 0 | 1.446 | 5.833 | 44.725 | -0.034 | -0.080 | 0.011 | 5 | 11 | 0.210 |
| vgc_k3@0.7 | 0.697 [0.629, 0.766] | 0.349 [0.280, 0.417] | 0.297 [0.234, 0.366] | 175 | 992.526 | 0.112 | 0.949 | 0.000 | 0.011 | 0 | 1.882 | 6.889 | 35.837 | 0.000 | -0.040 | 0.040 | 7 | 7 | 1.000 |
| vgc_k3@0.8 | 0.680 [0.611, 0.749] | 0.326 [0.263, 0.394] | 0.280 [0.217, 0.349] | 175 | 1009.177 | 0.097 | 0.943 | 0.000 | 0.017 | 0 | 1.755 | 5.870 | 40.477 | -0.017 | -0.063 | 0.023 | 6 | 9 | 0.607 |
| vgc_k3@0.9 | 0.669 [0.600, 0.737] | 0.326 [0.257, 0.394] | 0.280 [0.217, 0.349] | 175 | 1042.531 | 0.067 | 0.937 | 0.000 | 0.011 | 0 | 1.877 | 6.304 | 37.404 | -0.017 | -0.063 | 0.023 | 6 | 9 | 0.607 |
| vgc_k3@0.95 | 0.680 [0.611, 0.749] | 0.314 [0.246, 0.383] | 0.269 [0.206, 0.331] | 175 | 1048.817 | 0.061 | 0.949 | 0.000 | 0.006 | 0 | 1.758 | 5.401 | 42.055 | -0.029 | -0.069 | 0.011 | 4 | 9 | 0.267 |
| vgc_kind_a | 0.646 [0.577, 0.714] | 0.314 [0.251, 0.383] | 0.280 [0.217, 0.349] | 175 | 937.600 | 0.161 | 0.931 | 0.000 | 0.017 | 0 | 1.358 | 4.416 | 52.377 | -0.017 | -0.063 | 0.029 | 7 | 10 | 0.629 |
| vgc_kind_b | 0.697 [0.629, 0.760] | 0.337 [0.274, 0.411] | 0.286 [0.223, 0.354] | 175 | 1037.280 | 0.072 | 0.954 | 0.000 | 0.017 | 0 | 1.568 | 5.535 | 44.444 | -0.011 | -0.046 | 0.023 | 4 | 6 | 0.754 |
| vgc_text_j70b@0.5 | 0.634 [0.560, 0.703] | 0.297 [0.234, 0.366] | 0.257 [0.194, 0.326] | 175 | 859.720 | 0.230 | 0.954 | 0.000 | 0.011 | 0 | 1.491 | 4.821 | 47.528 | -0.040 | -0.086 | 0.006 | 5 | 12 | 0.143 |
| vgc_text_j70b@0.8 | 0.657 [0.589, 0.726] | 0.320 [0.257, 0.389] | 0.251 [0.194, 0.314] | 175 | 935.331 | 0.163 | 0.937 | 0.000 | 0.029 | 0 | 1.427 | 4.479 | 47.661 | -0.046 | -0.086 | -0.011 | 2 | 10 | 0.039 |
| vgc_text_j70b@0.95 | 0.686 [0.617, 0.754] | 0.331 [0.269, 0.406] | 0.286 [0.217, 0.354] | 175 | 1078.783 | 0.034 | 0.949 | 0.000 | 0.011 | 0 | 1.466 | 4.939 | 46.208 | -0.011 | -0.051 | 0.029 | 5 | 7 | 0.774 |
| xfer_vgc@0.5 | 0.651 [0.583, 0.720] | 0.314 [0.251, 0.383] | 0.269 [0.206, 0.337] | 175 | 879.869 | 0.212 | 0.937 | 0.000 | 0.017 | 0 | 1.284 | 4.841 | 51.888 | -0.029 | -0.080 | 0.023 | 8 | 13 | 0.383 |
| xfer_vgc@0.8 | 0.669 [0.600, 0.737] | 0.320 [0.257, 0.389] | 0.274 [0.211, 0.343] | 175 | 1003.057 | 0.102 | 0.943 | 0.000 | 0.011 | 0 | 1.736 | 5.554 | 40.126 | -0.023 | -0.063 | 0.017 | 4 | 8 | 0.388 |
| xfer_vgc@0.95 | 0.674 [0.606, 0.743] | 0.343 [0.274, 0.417] | 0.286 [0.223, 0.354] | 175 | 1025.217 | 0.082 | 0.937 | 0.000 | 0.023 | 0 | 1.507 | 6.584 | 42.390 | -0.011 | -0.057 | 0.034 | 7 | 9 | 0.804 |
| xfer_vgc_text@0.5 | 0.663 [0.589, 0.731] | 0.320 [0.251, 0.389] | 0.280 [0.217, 0.343] | 175 | 889.909 | 0.203 | 0.937 | 0.000 | 0.017 | 0 | 2.034 | 7.144 | 34.523 | -0.017 | -0.063 | 0.029 | 7 | 10 | 0.629 |
| xfer_vgc_text@0.8 | 0.691 [0.623, 0.760] | 0.331 [0.263, 0.406] | 0.286 [0.223, 0.354] | 175 | 1011.554 | 0.095 | 0.949 | 0.000 | 0.017 | 0 | 1.621 | 4.755 | 43.375 | -0.011 | -0.051 | 0.029 | 5 | 7 | 0.774 |
| xfer_vgc_text@0.95 | 0.691 [0.623, 0.760] | 0.343 [0.274, 0.417] | 0.297 [0.234, 0.366] | 175 | 1033.714 | 0.075 | 0.943 | 0.000 | 0.011 | 0 | 1.316 | 5.537 | 51.067 | 0.000 | -0.040 | 0.040 | 6 | 6 | 1.000 |

## qwen2.5_7b-instruct-q8_0 · rotbench_noisy

| condition | ts | pi | cf | n | schema_tokens | schema_saved | parsed | hallucinated | truncated | repeat_aborted | latency_p50_s | latency_p95_s | gen_tok_per_s | delta_main | delta_lo | delta_hi | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.585 [0.557, 0.613] | 0.288 [0.264, 0.312] | 0.213 [0.189, 0.236] | 1225 | 1143.566 | 0.000 | 0.940 | 0.016 | 0.016 | 0 | 7.002 | 24.783 | 11.158 | 0.000 | 0.000 | 0.000 | 0 | 0 | 1.000 |
| first@0.75 | 0.558 [0.531, 0.587] | 0.273 [0.247, 0.298] | 0.186 [0.163, 0.207] | 1225 | 1027.666 | 0.101 | 0.940 | 0.018 | 0.019 | 0 | 7.834 | 32.509 | 7.240 | -0.027 | -0.044 | -0.010 | 42 | 75 | 0.003 |
| first@0.5 | 0.548 [0.519, 0.576] | 0.256 [0.232, 0.280] | 0.170 [0.148, 0.190] | 1225 | 900.770 | 0.212 | 0.947 | 0.024 | 0.023 | 0 | 6.300 | 23.832 | 11.943 | -0.043 | -0.063 | -0.024 | 44 | 97 | 0.000 |
| first@0.25 | 0.531 [0.502, 0.560] | 0.254 [0.229, 0.279] | 0.162 [0.142, 0.183] | 1225 | 778.114 | 0.320 | 0.950 | 0.018 | 0.014 | 0 | 6.406 | 23.110 | 11.678 | -0.051 | -0.070 | -0.032 | 42 | 104 | 0.000 |
| last@0.75 | 0.544 [0.514, 0.571] | 0.256 [0.230, 0.280] | 0.198 [0.174, 0.220] | 1225 | 1014.154 | 0.113 | 0.939 | 0.021 | 0.016 | 0 | 8.147 | 31.581 | 8.546 | -0.016 | -0.031 | 0.000 | 37 | 56 | 0.061 |
| last@0.5 | 0.522 [0.494, 0.550] | 0.264 [0.239, 0.291] | 0.189 [0.166, 0.211] | 1225 | 886.311 | 0.225 | 0.945 | 0.020 | 0.020 | 1 | 6.774 | 25.807 | 10.803 | -0.024 | -0.042 | -0.007 | 49 | 79 | 0.010 |
| last@0.25 | 0.493 [0.464, 0.521] | 0.251 [0.225, 0.276] | 0.167 [0.145, 0.188] | 1225 | 760.230 | 0.335 | 0.949 | 0.025 | 0.019 | 0 | 6.492 | 24.479 | 11.432 | -0.046 | -0.064 | -0.027 | 43 | 99 | 0.000 |
| llmlingua2@0.75 | 0.565 [0.536, 0.593] | 0.281 [0.255, 0.306] | 0.203 [0.180, 0.225] | 1225 | 1013.410 | 0.114 | 0.949 | 0.021 | 0.016 | 0 | 7.240 | 25.545 | 10.795 | -0.010 | -0.025 | 0.005 | 39 | 51 | 0.246 |
| llmlingua2@0.5 | 0.551 [0.522, 0.579] | 0.262 [0.236, 0.288] | 0.189 [0.166, 0.211] | 1225 | 884.043 | 0.227 | 0.949 | 0.017 | 0.016 | 0 | 7.366 | 35.106 | 8.880 | -0.024 | -0.040 | -0.009 | 33 | 63 | 0.003 |
| llmlingua2@0.25 | 0.526 [0.497, 0.553] | 0.254 [0.230, 0.278] | 0.166 [0.144, 0.185] | 1225 | 750.487 | 0.344 | 0.953 | 0.020 | 0.018 | 0 | 2.267 | 8.345 | 30.426 | -0.047 | -0.066 | -0.029 | 42 | 100 | 0.000 |
| no_desc | 0.457 [0.427, 0.484] | 0.229 [0.206, 0.252] | 0.146 [0.127, 0.165] | 1225 | 490.534 | 0.571 | 0.960 | 0.029 | 0.016 | 0 | 1.594 | 5.530 | 43.528 | -0.067 | -0.087 | -0.047 | 45 | 127 | 0.000 |
| vgc@0.95 | 0.582 [0.553, 0.610] | 0.279 [0.253, 0.304] | 0.208 [0.183, 0.229] | 1225 | 1068.165 | 0.066 | 0.936 | 0.022 | 0.018 | 0 | 1.958 | 7.221 | 37.664 | -0.005 | -0.018 | 0.007 | 28 | 34 | 0.526 |
| vgc@0.9 | 0.589 [0.560, 0.616] | 0.286 [0.260, 0.311] | 0.211 [0.188, 0.233] | 1225 | 1068.131 | 0.066 | 0.939 | 0.023 | 0.017 | 0 | 1.648 | 5.715 | 44.174 | -0.002 | -0.016 | 0.011 | 33 | 36 | 0.810 |
| vgc@0.8 | 0.580 [0.552, 0.607] | 0.286 [0.260, 0.313] | 0.207 [0.183, 0.229] | 1225 | 1042.384 | 0.088 | 0.946 | 0.020 | 0.016 | 0 | 1.546 | 5.228 | 46.199 | -0.007 | -0.020 | 0.007 | 34 | 42 | 0.422 |
| vgc@0.7 | 0.570 [0.541, 0.597] | 0.276 [0.251, 0.303] | 0.202 [0.179, 0.224] | 1225 | 1042.198 | 0.089 | 0.945 | 0.020 | 0.017 | 0 | 1.639 | 5.372 | 44.366 | -0.011 | -0.026 | 0.003 | 34 | 48 | 0.151 |
| vgc@0.5 | 0.519 [0.490, 0.546] | 0.256 [0.230, 0.279] | 0.185 [0.162, 0.207] | 1225 | 874.397 | 0.235 | 0.945 | 0.029 | 0.020 | 0 | 1.803 | 6.009 | 40.136 | -0.028 | -0.046 | -0.010 | 47 | 81 | 0.003 |
| vgc_text@0.95 | 0.582 [0.553, 0.610] | 0.278 [0.253, 0.301] | 0.208 [0.184, 0.229] | 1225 | 1085.359 | 0.051 | 0.935 | 0.021 | 0.017 | 0 | 2.007 | 6.823 | 36.993 | -0.005 | -0.017 | 0.007 | 25 | 31 | 0.504 |
| vgc_text@0.9 | 0.586 [0.557, 0.613] | 0.283 [0.258, 0.308] | 0.211 [0.186, 0.233] | 1225 | 1085.325 | 0.051 | 0.940 | 0.024 | 0.018 | 0 | 2.026 | 6.874 | 35.954 | -0.002 | -0.015 | 0.010 | 27 | 30 | 0.791 |
| vgc_text@0.8 | 0.571 [0.543, 0.599] | 0.280 [0.254, 0.307] | 0.204 [0.180, 0.226] | 1225 | 1059.579 | 0.073 | 0.943 | 0.021 | 0.016 | 0 | 1.822 | 6.397 | 39.833 | -0.009 | -0.023 | 0.005 | 32 | 43 | 0.248 |
| vgc_text@0.7 | 0.577 [0.549, 0.604] | 0.286 [0.260, 0.312] | 0.209 [0.184, 0.231] | 1225 | 1059.393 | 0.074 | 0.946 | 0.018 | 0.017 | 0 | 1.795 | 6.187 | 41.281 | -0.004 | -0.018 | 0.009 | 32 | 37 | 0.630 |
| vgc_text@0.5 | 0.526 [0.497, 0.553] | 0.260 [0.234, 0.283] | 0.190 [0.167, 0.211] | 1225 | 892.113 | 0.220 | 0.946 | 0.023 | 0.018 | 0 | 1.762 | 5.877 | 41.233 | -0.023 | -0.041 | -0.006 | 48 | 76 | 0.015 |
| drop_description | 0.522 [0.493, 0.549] | 0.247 [0.223, 0.271] | 0.184 [0.162, 0.206] | 1225 | 988.469 | 0.136 | 0.950 | 0.025 | 0.016 | 1 | 1.895 | 6.145 | 37.804 | -0.029 | -0.047 | -0.012 | 43 | 79 | 0.001 |
| drop_param_description | 0.542 [0.513, 0.570] | 0.274 [0.249, 0.300] | 0.176 [0.154, 0.197] | 1225 | 647.574 | 0.434 | 0.950 | 0.017 | 0.011 | 0 | 1.751 | 6.346 | 40.197 | -0.037 | -0.055 | -0.019 | 43 | 88 | 0.000 |
| drop_optional_property | 0.571 [0.542, 0.599] | 0.301 [0.275, 0.326] | 0.220 [0.198, 0.242] | 1225 | 827.379 | 0.276 | 0.943 | 0.017 | 0.017 | 0 | 1.641 | 5.966 | 42.566 | 0.007 | -0.008 | 0.023 | 50 | 41 | 0.402 |
| hist_vgc@0.5 | 0.543 [0.513, 0.569] | 0.268 [0.242, 0.291] | 0.192 [0.168, 0.213] | 1225 | 896.591 | 0.216 | 0.956 | 0.027 | 0.014 | 0 | 2.578 | 8.729 | 27.397 | -0.021 | -0.038 | -0.005 | 42 | 68 | 0.017 |
| hist_vgc@0.8 | 0.567 [0.537, 0.595] | 0.275 [0.250, 0.301] | 0.205 [0.181, 0.227] | 1225 | 1051.416 | 0.081 | 0.936 | 0.023 | 0.021 | 0 | 2.687 | 9.681 | 26.697 | -0.008 | -0.022 | 0.005 | 30 | 40 | 0.282 |
| hist_vgc@0.95 | 0.576 [0.548, 0.605] | 0.279 [0.254, 0.304] | 0.210 [0.186, 0.232] | 1225 | 1074.580 | 0.060 | 0.935 | 0.024 | 0.019 | 0 | 2.675 | 9.531 | 26.973 | -0.003 | -0.016 | 0.009 | 28 | 32 | 0.699 |
| hist_vgc_text@0.5 | 0.546 [0.518, 0.572] | 0.273 [0.247, 0.296] | 0.198 [0.175, 0.220] | 1225 | 913.000 | 0.202 | 0.953 | 0.025 | 0.018 | 0 | 2.515 | 8.830 | 28.166 | -0.015 | -0.033 | 0.002 | 50 | 68 | 0.117 |
| hist_vgc_text@0.8 | 0.585 [0.556, 0.613] | 0.292 [0.266, 0.319] | 0.216 [0.192, 0.239] | 1225 | 1067.350 | 0.067 | 0.944 | 0.023 | 0.018 | 0 | 2.761 | 9.364 | 26.128 | 0.003 | -0.010 | 0.016 | 37 | 33 | 0.720 |
| hist_vgc_text@0.95 | 0.588 [0.559, 0.615] | 0.287 [0.262, 0.312] | 0.213 [0.189, 0.235] | 1225 | 1090.515 | 0.046 | 0.940 | 0.022 | 0.017 | 0 | 2.945 | 10.981 | 23.484 | 0.000 | -0.012 | 0.011 | 27 | 27 | 1.000 |
| inverse@0.5 | 0.543 [0.514, 0.570] | 0.260 [0.236, 0.285] | 0.179 [0.158, 0.200] | 1225 | 875.549 | 0.234 | 0.951 | 0.027 | 0.016 | 0 | 1.471 | 5.154 | 47.845 | -0.034 | -0.052 | -0.017 | 41 | 83 | 0.000 |
| inverse@0.8 | 0.580 [0.552, 0.608] | 0.292 [0.267, 0.317] | 0.210 [0.186, 0.232] | 1225 | 1043.509 | 0.087 | 0.947 | 0.018 | 0.015 | 0 | 1.567 | 5.797 | 45.832 | -0.003 | -0.018 | 0.012 | 42 | 46 | 0.749 |
| inverse@0.95 | 0.583 [0.555, 0.611] | 0.280 [0.254, 0.304] | 0.205 [0.182, 0.227] | 1225 | 1067.016 | 0.067 | 0.949 | 0.022 | 0.013 | 0 | 1.778 | 6.275 | 40.804 | -0.008 | -0.021 | 0.005 | 28 | 38 | 0.268 |
| random@0.5_s0 | 0.543 [0.513, 0.570] | 0.269 [0.243, 0.293] | 0.187 [0.165, 0.208] | 1225 | 875.528 | 0.234 | 0.956 | 0.027 | 0.019 | 0 | 1.557 | 5.488 | 46.278 | -0.026 | -0.043 | -0.009 | 45 | 77 | 0.005 |
| random@0.5_s1 | 0.552 [0.522, 0.580] | 0.261 [0.236, 0.285] | 0.186 [0.164, 0.208] | 1225 | 875.539 | 0.234 | 0.956 | 0.026 | 0.020 | 0 | 1.537 | 5.462 | 46.925 | -0.027 | -0.045 | -0.010 | 43 | 76 | 0.003 |
| random@0.5_s2 | 0.547 [0.518, 0.574] | 0.263 [0.238, 0.287] | 0.189 [0.167, 0.211] | 1225 | 875.540 | 0.234 | 0.953 | 0.031 | 0.020 | 0 | 1.475 | 5.354 | 48.428 | -0.024 | -0.042 | -0.006 | 50 | 79 | 0.013 |
| random@0.8_s0 | 0.561 [0.532, 0.589] | 0.265 [0.240, 0.289] | 0.191 [0.168, 0.212] | 1225 | 1043.536 | 0.087 | 0.942 | 0.017 | 0.018 | 0 | 1.963 | 6.410 | 37.364 | -0.022 | -0.037 | -0.007 | 30 | 57 | 0.005 |
| random@0.8_s1 | 0.567 [0.537, 0.595] | 0.278 [0.253, 0.303] | 0.199 [0.177, 0.221] | 1225 | 1043.535 | 0.087 | 0.937 | 0.017 | 0.016 | 0 | 1.621 | 5.427 | 44.942 | -0.014 | -0.029 | 0.001 | 36 | 53 | 0.089 |
| random@0.8_s2 | 0.555 [0.527, 0.584] | 0.269 [0.243, 0.293] | 0.193 [0.171, 0.214] | 1225 | 1043.521 | 0.087 | 0.940 | 0.020 | 0.015 | 0 | 2.042 | 6.550 | 36.184 | -0.020 | -0.035 | -0.006 | 28 | 53 | 0.007 |
| random@0.95_s0 | 0.584 [0.556, 0.612] | 0.290 [0.264, 0.313] | 0.211 [0.188, 0.233] | 1225 | 1069.316 | 0.065 | 0.949 | 0.020 | 0.016 | 0 | 1.946 | 6.529 | 37.156 | -0.002 | -0.016 | 0.012 | 36 | 38 | 0.908 |
| random@0.95_s1 | 0.562 [0.536, 0.591] | 0.278 [0.252, 0.304] | 0.202 [0.180, 0.224] | 1225 | 1069.322 | 0.065 | 0.941 | 0.021 | 0.014 | 0 | 1.901 | 6.373 | 38.298 | -0.011 | -0.024 | 0.002 | 29 | 42 | 0.154 |
| random@0.95_s2 | 0.568 [0.539, 0.595] | 0.282 [0.256, 0.307] | 0.203 [0.180, 0.224] | 1225 | 1069.182 | 0.065 | 0.949 | 0.024 | 0.012 | 0 | 2.021 | 6.503 | 36.515 | -0.010 | -0.024 | 0.004 | 31 | 43 | 0.201 |
| vgc_kind_a | 0.550 [0.522, 0.577] | 0.257 [0.232, 0.282] | 0.191 [0.168, 0.212] | 1225 | 979.966 | 0.143 | 0.949 | 0.026 | 0.015 | 0 | 1.508 | 4.904 | 47.029 | -0.022 | -0.039 | -0.005 | 42 | 69 | 0.013 |
| vgc_kind_b | 0.582 [0.553, 0.610] | 0.284 [0.259, 0.310] | 0.207 [0.184, 0.229] | 1225 | 1075.171 | 0.060 | 0.937 | 0.020 | 0.016 | 0 | 1.543 | 5.396 | 47.190 | -0.006 | -0.019 | 0.007 | 29 | 36 | 0.457 |
| xfer_vgc@0.5 | 0.529 [0.500, 0.557] | 0.254 [0.229, 0.280] | 0.186 [0.162, 0.207] | 1225 | 921.070 | 0.195 | 0.943 | 0.024 | 0.022 | 0 | 1.518 | 5.399 | 46.658 | -0.027 | -0.045 | -0.009 | 48 | 81 | 0.005 |
| xfer_vgc@0.8 | 0.571 [0.543, 0.598] | 0.278 [0.251, 0.303] | 0.201 [0.178, 0.223] | 1225 | 1048.687 | 0.083 | 0.936 | 0.018 | 0.017 | 0 | 1.706 | 6.171 | 41.179 | -0.012 | -0.027 | 0.002 | 34 | 49 | 0.124 |
| xfer_vgc@0.95 | 0.572 [0.544, 0.599] | 0.277 [0.251, 0.301] | 0.207 [0.183, 0.229] | 1225 | 1067.949 | 0.066 | 0.934 | 0.020 | 0.014 | 0 | 1.535 | 5.463 | 46.443 | -0.007 | -0.020 | 0.007 | 32 | 40 | 0.410 |
| xfer_vgc_text@0.5 | 0.522 [0.492, 0.549] | 0.247 [0.222, 0.272] | 0.182 [0.159, 0.203] | 1225 | 928.984 | 0.188 | 0.942 | 0.024 | 0.019 | 0 | 1.704 | 6.126 | 42.551 | -0.031 | -0.049 | -0.013 | 41 | 79 | 0.001 |
| xfer_vgc_text@0.8 | 0.566 [0.537, 0.593] | 0.277 [0.251, 0.303] | 0.202 [0.180, 0.224] | 1225 | 1055.055 | 0.077 | 0.937 | 0.020 | 0.016 | 0 | 1.547 | 5.303 | 47.123 | -0.011 | -0.025 | 0.004 | 34 | 47 | 0.182 |
| xfer_vgc_text@0.95 | 0.576 [0.548, 0.603] | 0.279 [0.254, 0.304] | 0.205 [0.181, 0.228] | 1225 | 1074.301 | 0.061 | 0.936 | 0.019 | 0.015 | 0 | 1.577 | 5.757 | 45.619 | -0.008 | -0.021 | 0.005 | 29 | 39 | 0.275 |

## Main metric by category (no compression)

| model | dataset | category | n | metric | accuracy |
|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | bfcl | multiple | 200 | arguments | 0.845 |
| llama3.1_8b-instruct-q8_0 | bfcl | simple | 400 | arguments | 0.920 |
| llama3.1_8b-instruct-q8_0 | metatool | single_tool | 1000 | selection | 0.564 |
| llama3.1_8b-instruct-q8_0 | rotbench | AM | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | DU | 15 | cf | 0.467 |
| llama3.1_8b-instruct-q8_0 | rotbench | FT | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench | IR | 15 | cf | 0.267 |
| llama3.1_8b-instruct-q8_0 | rotbench | PL | 15 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench | RS | 15 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench | TG | 15 | cf | 0.133 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/AM | 10 | cf | 0.500 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/DU | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/FT | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/IR | 10 | cf | 0.400 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/PL | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/RS | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench | turn3/TG | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/AM | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/DU | 30 | cf | 0.133 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/FT | 30 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/IR | 30 | cf | 0.100 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/PL | 30 | cf | 0.033 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/RS | 30 | cf | 0.033 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/TG | 30 | cf | 0.033 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/AM | 20 | cf | 0.500 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/DU | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/FT | 20 | cf | 0.350 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/IR | 20 | cf | 0.250 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/PL | 20 | cf | 0.100 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/RS | 20 | cf | 0.150 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | heavy/turn3/TG | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/AM | 30 | cf | 0.033 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/DU | 30 | cf | 0.433 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/FT | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/IR | 30 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/PL | 30 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/RS | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/TG | 30 | cf | 0.133 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/AM | 20 | cf | 0.450 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/DU | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/FT | 20 | cf | 0.150 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/IR | 20 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/PL | 20 | cf | 0.150 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/RS | 20 | cf | 0.100 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | medium/turn3/TG | 20 | cf | 0.050 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/AM | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/DU | 30 | cf | 0.433 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/FT | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/IR | 30 | cf | 0.167 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/PL | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/RS | 30 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/TG | 30 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/AM | 20 | cf | 0.500 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/DU | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/FT | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/IR | 20 | cf | 0.250 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/PL | 20 | cf | 0.100 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/RS | 20 | cf | 0.150 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | slight/turn3/TG | 20 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/AM | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/DU | 15 | cf | 0.467 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/FT | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/IR | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/PL | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/RS | 15 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/TG | 15 | cf | 0.067 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/AM | 10 | cf | 0.100 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/DU | 10 | cf | 0.300 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/FT | 10 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/IR | 10 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/PL | 10 | cf | 0.000 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/RS | 10 | cf | 0.200 |
| llama3.1_8b-instruct-q8_0 | rotbench_noisy | union/turn3/TG | 10 | cf | 0.100 |
| llama3.3_70b-instruct-q4_K_M | bfcl | multiple | 200 | arguments | 0.925 |
| llama3.3_70b-instruct-q4_K_M | bfcl | simple | 400 | arguments | 0.965 |
| llama3.3_70b-instruct-q4_K_M | metatool | single_tool | 1000 | selection | 0.675 |
| llama3.3_70b-instruct-q4_K_M | rotbench | AM | 15 | cf | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | DU | 15 | cf | 0.200 |
| llama3.3_70b-instruct-q4_K_M | rotbench | FT | 15 | cf | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | IR | 15 | cf | 0.267 |
| llama3.3_70b-instruct-q4_K_M | rotbench | PL | 15 | cf | 0.200 |
| llama3.3_70b-instruct-q4_K_M | rotbench | RS | 15 | cf | 0.000 |
| llama3.3_70b-instruct-q4_K_M | rotbench | TG | 15 | cf | 0.333 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/AM | 10 | cf | 0.600 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/DU | 10 | cf | 0.500 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/FT | 10 | cf | 0.400 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/IR | 10 | cf | 0.500 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/PL | 10 | cf | 0.500 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/RS | 10 | cf | 0.300 |
| llama3.3_70b-instruct-q4_K_M | rotbench | turn3/TG | 10 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | bfcl | multiple | 200 | arguments | 0.955 |
| qwen2.5_14b-instruct-q8_0 | bfcl | simple | 400 | arguments | 0.968 |
| qwen2.5_14b-instruct-q8_0 | metatool | single_tool | 1000 | selection | 0.698 |
| qwen2.5_14b-instruct-q8_0 | rotbench | AM | 15 | cf | 0.067 |
| qwen2.5_14b-instruct-q8_0 | rotbench | DU | 15 | cf | 0.267 |
| qwen2.5_14b-instruct-q8_0 | rotbench | FT | 15 | cf | 0.133 |
| qwen2.5_14b-instruct-q8_0 | rotbench | IR | 15 | cf | 0.533 |
| qwen2.5_14b-instruct-q8_0 | rotbench | PL | 15 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench | RS | 15 | cf | 0.267 |
| qwen2.5_14b-instruct-q8_0 | rotbench | TG | 15 | cf | 0.667 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/AM | 10 | cf | 0.500 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/DU | 10 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/FT | 10 | cf | 0.600 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/IR | 10 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/PL | 10 | cf | 0.500 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/RS | 10 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench | turn3/TG | 10 | cf | 0.500 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/AM | 30 | cf | 0.100 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/DU | 30 | cf | 0.067 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/FT | 30 | cf | 0.167 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/IR | 30 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/PL | 30 | cf | 0.100 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/RS | 30 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/TG | 30 | cf | 0.233 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/AM | 20 | cf | 0.350 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/DU | 20 | cf | 0.150 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/FT | 20 | cf | 0.600 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/IR | 20 | cf | 0.150 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/PL | 20 | cf | 0.350 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/RS | 20 | cf | 0.150 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | heavy/turn3/TG | 20 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/AM | 30 | cf | 0.033 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/DU | 30 | cf | 0.367 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/FT | 30 | cf | 0.133 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/IR | 30 | cf | 0.467 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/PL | 30 | cf | 0.167 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/RS | 30 | cf | 0.167 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/TG | 30 | cf | 0.533 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/AM | 20 | cf | 0.450 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/DU | 20 | cf | 0.250 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/FT | 20 | cf | 0.450 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/IR | 20 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/PL | 20 | cf | 0.350 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/RS | 20 | cf | 0.150 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | medium/turn3/TG | 20 | cf | 0.250 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/AM | 30 | cf | 0.033 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/DU | 30 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/FT | 30 | cf | 0.100 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/IR | 30 | cf | 0.367 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/PL | 30 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/RS | 30 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/TG | 30 | cf | 0.333 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/AM | 20 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/DU | 20 | cf | 0.150 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/FT | 20 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/IR | 20 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/PL | 20 | cf | 0.350 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/RS | 20 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | slight/turn3/TG | 20 | cf | 0.350 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/AM | 15 | cf | 0.067 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/DU | 15 | cf | 0.333 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/FT | 15 | cf | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/IR | 15 | cf | 0.267 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/PL | 15 | cf | 0.067 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/RS | 15 | cf | 0.067 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/TG | 15 | cf | 0.333 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/AM | 10 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/DU | 10 | cf | 0.200 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/FT | 10 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/IR | 10 | cf | 0.000 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/PL | 10 | cf | 0.400 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/RS | 10 | cf | 0.300 |
| qwen2.5_14b-instruct-q8_0 | rotbench_noisy | union/turn3/TG | 10 | cf | 0.200 |
| qwen2.5_32b-instruct-q8_0 | bfcl | multiple | 200 | arguments | 0.960 |
| qwen2.5_32b-instruct-q8_0 | bfcl | simple | 400 | arguments | 0.980 |
| qwen2.5_32b-instruct-q8_0 | metatool | single_tool | 1000 | selection | 0.679 |
| qwen2.5_32b-instruct-q8_0 | rotbench | AM | 15 | cf | 0.067 |
| qwen2.5_32b-instruct-q8_0 | rotbench | DU | 15 | cf | 0.600 |
| qwen2.5_32b-instruct-q8_0 | rotbench | FT | 15 | cf | 0.000 |
| qwen2.5_32b-instruct-q8_0 | rotbench | IR | 15 | cf | 0.333 |
| qwen2.5_32b-instruct-q8_0 | rotbench | PL | 15 | cf | 0.267 |
| qwen2.5_32b-instruct-q8_0 | rotbench | RS | 15 | cf | 0.267 |
| qwen2.5_32b-instruct-q8_0 | rotbench | TG | 15 | cf | 0.333 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/AM | 10 | cf | 0.600 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/DU | 10 | cf | 0.700 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/FT | 10 | cf | 0.300 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/IR | 10 | cf | 0.500 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/PL | 10 | cf | 0.300 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/RS | 10 | cf | 0.400 |
| qwen2.5_32b-instruct-q8_0 | rotbench | turn3/TG | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | bfcl | multiple | 200 | arguments | 0.950 |
| qwen2.5_7b-instruct-q8_0 | bfcl | simple | 400 | arguments | 0.960 |
| qwen2.5_7b-instruct-q8_0 | metatool | single_tool | 1000 | selection | 0.587 |
| qwen2.5_7b-instruct-q8_0 | rotbench | AM | 15 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | DU | 15 | cf | 0.467 |
| qwen2.5_7b-instruct-q8_0 | rotbench | FT | 15 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench | IR | 15 | cf | 0.333 |
| qwen2.5_7b-instruct-q8_0 | rotbench | PL | 15 | cf | 0.133 |
| qwen2.5_7b-instruct-q8_0 | rotbench | RS | 15 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench | TG | 15 | cf | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/AM | 10 | cf | 0.600 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/DU | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/FT | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/IR | 10 | cf | 0.500 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/PL | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/RS | 10 | cf | 0.500 |
| qwen2.5_7b-instruct-q8_0 | rotbench | turn3/TG | 10 | cf | 0.600 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/AM | 30 | cf | 0.133 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/DU | 30 | cf | 0.167 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/FT | 30 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/IR | 30 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/PL | 30 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/RS | 30 | cf | 0.100 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/TG | 30 | cf | 0.267 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/AM | 20 | cf | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/DU | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/FT | 20 | cf | 0.350 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/IR | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/PL | 20 | cf | 0.250 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/RS | 20 | cf | 0.150 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | heavy/turn3/TG | 20 | cf | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/AM | 30 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/DU | 30 | cf | 0.433 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/FT | 30 | cf | 0.033 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/IR | 30 | cf | 0.367 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/PL | 30 | cf | 0.100 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/RS | 30 | cf | 0.033 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/TG | 30 | cf | 0.333 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/AM | 20 | cf | 0.450 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/DU | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/FT | 20 | cf | 0.250 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/IR | 20 | cf | 0.250 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/PL | 20 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/RS | 20 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | medium/turn3/TG | 20 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/AM | 30 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/DU | 30 | cf | 0.367 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/FT | 30 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/IR | 30 | cf | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/PL | 30 | cf | 0.100 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/RS | 30 | cf | 0.033 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/TG | 30 | cf | 0.333 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/AM | 20 | cf | 0.400 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/DU | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/FT | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/IR | 20 | cf | 0.250 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/PL | 20 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/RS | 20 | cf | 0.150 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | slight/turn3/TG | 20 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/AM | 15 | cf | 0.000 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/DU | 15 | cf | 0.467 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/FT | 15 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/IR | 15 | cf | 0.333 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/PL | 15 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/RS | 15 | cf | 0.067 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/TG | 15 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/AM | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/DU | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/FT | 10 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/IR | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/PL | 10 | cf | 0.300 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/RS | 10 | cf | 0.200 |
| qwen2.5_7b-instruct-q8_0 | rotbench_noisy | union/turn3/TG | 10 | cf | 0.400 |

## RoTBench by turn

Content filling per turn: first-turn tasks and the third-turn tasks (`turn3/*`, which carry the conversation history), each against no compression on the same turn.

| model | condition | turn | n | cf | schema_saved | delta | delta_ci | gained | lost | mcnemar_p |
|---|---|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | none | 1 | 105 | 0.143 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| llama3.1_8b-instruct-q8_0 | none | 3 | 70 | 0.343 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| llama3.1_8b-instruct-q8_0 | first@0.75 | 1 | 105 | 0.124 | 0.100 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | first@0.75 | 3 | 70 | 0.257 | 0.099 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| llama3.1_8b-instruct-q8_0 | first@0.5 | 1 | 105 | 0.124 | 0.212 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | first@0.5 | 3 | 70 | 0.257 | 0.209 | -0.086 | [-0.186, +0.014] | 4 | 10 | 0.180 |
| llama3.1_8b-instruct-q8_0 | first@0.25 | 1 | 105 | 0.114 | 0.320 | -0.029 | [-0.086, +0.029] | 3 | 6 | 0.508 |
| llama3.1_8b-instruct-q8_0 | first@0.25 | 3 | 70 | 0.214 | 0.316 | -0.129 | [-0.229, -0.029] | 3 | 12 | 0.035 |
| llama3.1_8b-instruct-q8_0 | last@0.75 | 1 | 105 | 0.152 | 0.115 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | last@0.75 | 3 | 70 | 0.271 | 0.114 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.1_8b-instruct-q8_0 | last@0.5 | 1 | 105 | 0.124 | 0.228 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | last@0.5 | 3 | 70 | 0.257 | 0.225 | -0.086 | [-0.186, +0.014] | 3 | 9 | 0.146 |
| llama3.1_8b-instruct-q8_0 | last@0.25 | 1 | 105 | 0.086 | 0.339 | -0.057 | [-0.124, +0.010] | 3 | 9 | 0.146 |
| llama3.1_8b-instruct-q8_0 | last@0.25 | 3 | 70 | 0.271 | 0.334 | -0.071 | [-0.171, +0.029] | 4 | 9 | 0.267 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.75 | 1 | 105 | 0.105 | 0.117 | -0.038 | [-0.086, +0.000] | 1 | 5 | 0.219 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.75 | 3 | 70 | 0.300 | 0.115 | -0.043 | [-0.129, +0.043] | 3 | 6 | 0.508 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.5 | 1 | 105 | 0.124 | 0.231 | -0.019 | [-0.076, +0.029] | 3 | 5 | 0.727 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.5 | 3 | 70 | 0.257 | 0.228 | -0.086 | [-0.186, +0.014] | 4 | 10 | 0.180 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.25 | 1 | 105 | 0.095 | 0.346 | -0.048 | [-0.105, +0.010] | 2 | 7 | 0.180 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.25 | 3 | 70 | 0.243 | 0.343 | -0.100 | [-0.200, +0.000] | 3 | 10 | 0.092 |
| llama3.1_8b-instruct-q8_0 | no_desc | 1 | 105 | 0.076 | 0.576 | -0.067 | [-0.124, -0.010] | 2 | 9 | 0.065 |
| llama3.1_8b-instruct-q8_0 | no_desc | 3 | 70 | 0.257 | 0.572 | -0.086 | [-0.186, +0.014] | 4 | 10 | 0.180 |
| llama3.1_8b-instruct-q8_0 | vgc@0.95 | 1 | 105 | 0.124 | 0.083 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | vgc@0.95 | 3 | 70 | 0.286 | 0.081 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| llama3.1_8b-instruct-q8_0 | vgc@0.9 | 1 | 105 | 0.124 | 0.083 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | vgc@0.9 | 3 | 70 | 0.286 | 0.081 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| llama3.1_8b-instruct-q8_0 | vgc@0.8 | 1 | 105 | 0.133 | 0.102 | -0.010 | [-0.038, +0.019] | 1 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc@0.8 | 3 | 70 | 0.271 | 0.102 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.1_8b-instruct-q8_0 | vgc@0.7 | 1 | 105 | 0.133 | 0.102 | -0.010 | [-0.038, +0.019] | 1 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc@0.7 | 3 | 70 | 0.271 | 0.102 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.1_8b-instruct-q8_0 | vgc@0.5 | 1 | 105 | 0.105 | 0.211 | -0.038 | [-0.095, +0.019] | 3 | 7 | 0.344 |
| llama3.1_8b-instruct-q8_0 | vgc@0.5 | 3 | 70 | 0.314 | 0.212 | -0.029 | [-0.114, +0.057] | 4 | 6 | 0.754 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.95 | 1 | 105 | 0.133 | 0.076 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.95 | 3 | 70 | 0.300 | 0.074 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.9 | 1 | 105 | 0.133 | 0.076 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.9 | 3 | 70 | 0.300 | 0.074 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.8 | 1 | 105 | 0.143 | 0.095 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.8 | 3 | 70 | 0.286 | 0.095 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.7 | 1 | 105 | 0.143 | 0.095 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.7 | 3 | 70 | 0.286 | 0.095 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.5 | 1 | 105 | 0.105 | 0.203 | -0.038 | [-0.095, +0.019] | 3 | 7 | 0.344 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.5 | 3 | 70 | 0.314 | 0.205 | -0.029 | [-0.114, +0.057] | 4 | 6 | 0.754 |
| llama3.1_8b-instruct-q8_0 | drop_description | 1 | 105 | 0.124 | 0.138 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| llama3.1_8b-instruct-q8_0 | drop_description | 3 | 70 | 0.257 | 0.140 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| llama3.1_8b-instruct-q8_0 | drop_param_description | 1 | 105 | 0.095 | 0.435 | -0.048 | [-0.105, +0.010] | 2 | 7 | 0.180 |
| llama3.1_8b-instruct-q8_0 | drop_param_description | 3 | 70 | 0.357 | 0.430 | 0.014 | [-0.086, +0.114] | 7 | 6 | 1.000 |
| llama3.1_8b-instruct-q8_0 | drop_optional_property | 1 | 105 | 0.124 | 0.286 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | drop_optional_property | 3 | 70 | 0.329 | 0.273 | -0.014 | [-0.100, +0.086] | 5 | 6 | 1.000 |
| llama3.1_8b-instruct-q8_0 | easytool | 1 | 105 | 0.143 | 0.120 | 0.000 | [-0.048, +0.057] | 4 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | easytool | 3 | 70 | 0.271 | 0.113 | -0.071 | [-0.157, +0.014] | 2 | 7 | 0.180 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.5 | 1 | 105 | 0.105 | 0.211 | -0.038 | [-0.095, +0.019] | 3 | 7 | 0.344 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.5 | 3 | 70 | 0.314 | 0.168 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.8 | 1 | 105 | 0.143 | 0.102 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.8 | 3 | 70 | 0.329 | 0.081 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.95 | 1 | 105 | 0.114 | 0.083 | -0.029 | [-0.076, +0.010] | 1 | 4 | 0.375 |
| llama3.1_8b-instruct-q8_0 | hist_vgc@0.95 | 3 | 70 | 0.314 | 0.066 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.5 | 1 | 105 | 0.124 | 0.203 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.5 | 3 | 70 | 0.300 | 0.162 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.8 | 1 | 105 | 0.152 | 0.095 | 0.010 | [-0.029, +0.057] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.8 | 3 | 70 | 0.343 | 0.076 | 0.000 | [-0.071, +0.071] | 4 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.95 | 1 | 105 | 0.133 | 0.076 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | hist_vgc_text@0.95 | 3 | 70 | 0.314 | 0.061 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | inverse@0.5 | 1 | 105 | 0.114 | 0.210 | -0.029 | [-0.086, +0.029] | 3 | 6 | 0.508 |
| llama3.1_8b-instruct-q8_0 | inverse@0.5 | 3 | 70 | 0.243 | 0.214 | -0.100 | [-0.186, -0.014] | 2 | 9 | 0.065 |
| llama3.1_8b-instruct-q8_0 | inverse@0.8 | 1 | 105 | 0.143 | 0.101 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | inverse@0.8 | 3 | 70 | 0.314 | 0.101 | -0.029 | [-0.086, +0.029] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | inverse@0.95 | 1 | 105 | 0.143 | 0.082 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | inverse@0.95 | 3 | 70 | 0.314 | 0.081 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s0 | 1 | 105 | 0.152 | 0.210 | 0.010 | [-0.048, +0.067] | 5 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s0 | 3 | 70 | 0.300 | 0.212 | -0.043 | [-0.143, +0.057] | 5 | 8 | 0.581 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s1 | 1 | 105 | 0.133 | 0.211 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s1 | 3 | 70 | 0.300 | 0.213 | -0.043 | [-0.143, +0.057] | 5 | 8 | 0.581 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s2 | 1 | 105 | 0.133 | 0.210 | -0.010 | [-0.067, +0.057] | 5 | 6 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s2 | 3 | 70 | 0.286 | 0.212 | -0.057 | [-0.157, +0.043] | 4 | 8 | 0.388 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s0 | 1 | 105 | 0.143 | 0.103 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s0 | 3 | 70 | 0.300 | 0.099 | -0.043 | [-0.129, +0.043] | 3 | 6 | 0.508 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s1 | 1 | 105 | 0.124 | 0.101 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s1 | 3 | 70 | 0.300 | 0.101 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s2 | 1 | 105 | 0.124 | 0.101 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s2 | 3 | 70 | 0.314 | 0.103 | -0.029 | [-0.114, +0.043] | 3 | 5 | 0.727 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s0 | 1 | 105 | 0.152 | 0.082 | 0.010 | [-0.029, +0.057] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s0 | 3 | 70 | 0.343 | 0.081 | 0.000 | [-0.071, +0.071] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s1 | 1 | 105 | 0.124 | 0.081 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s1 | 3 | 70 | 0.314 | 0.082 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s2 | 1 | 105 | 0.143 | 0.083 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s2 | 3 | 70 | 0.314 | 0.082 | -0.029 | [-0.114, +0.043] | 3 | 5 | 0.727 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.25 | 1 | 105 | 0.105 | 0.302 | -0.038 | [-0.086, +0.000] | 1 | 5 | 0.219 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.25 | 3 | 70 | 0.286 | 0.300 | -0.057 | [-0.157, +0.043] | 5 | 9 | 0.424 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.5 | 1 | 105 | 0.076 | 0.211 | -0.067 | [-0.114, -0.019] | 0 | 7 | 0.016 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.5 | 3 | 70 | 0.229 | 0.209 | -0.114 | [-0.214, -0.014] | 3 | 11 | 0.057 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.75 | 1 | 105 | 0.124 | 0.110 | -0.019 | [-0.067, +0.029] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.75 | 3 | 70 | 0.271 | 0.110 | -0.071 | [-0.157, +0.014] | 2 | 7 | 0.180 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.5 | 1 | 105 | 0.133 | 0.217 | -0.010 | [-0.076, +0.048] | 5 | 6 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.5 | 3 | 70 | 0.271 | 0.216 | -0.071 | [-0.157, +0.014] | 3 | 8 | 0.227 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.8 | 1 | 105 | 0.114 | 0.163 | -0.029 | [-0.086, +0.029] | 3 | 6 | 0.508 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.8 | 3 | 70 | 0.257 | 0.162 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.95 | 1 | 105 | 0.152 | 0.049 | 0.010 | [-0.029, +0.057] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.95 | 3 | 70 | 0.343 | 0.049 | 0.000 | [-0.071, +0.071] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.5 | 1 | 105 | 0.114 | 0.202 | -0.029 | [-0.086, +0.029] | 4 | 7 | 0.549 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.5 | 3 | 70 | 0.300 | 0.201 | -0.043 | [-0.129, +0.043] | 4 | 7 | 0.549 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.7 | 1 | 105 | 0.124 | 0.102 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.7 | 3 | 70 | 0.314 | 0.103 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.8 | 1 | 105 | 0.124 | 0.084 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.8 | 3 | 70 | 0.314 | 0.083 | -0.029 | [-0.114, +0.043] | 3 | 5 | 0.727 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.9 | 1 | 105 | 0.143 | 0.047 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.9 | 3 | 70 | 0.314 | 0.046 | -0.029 | [-0.071, +0.000] | 0 | 2 | 0.500 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.95 | 1 | 105 | 0.152 | 0.042 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.95 | 3 | 70 | 0.329 | 0.041 | -0.014 | [-0.071, +0.043] | 2 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_a | 1 | 105 | 0.124 | 0.137 | -0.019 | [-0.067, +0.029] | 3 | 5 | 0.727 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_a | 3 | 70 | 0.257 | 0.140 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_b | 1 | 105 | 0.143 | 0.089 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_b | 3 | 70 | 0.343 | 0.090 | 0.000 | [-0.071, +0.071] | 4 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.5 | 1 | 105 | 0.143 | 0.209 | 0.000 | [-0.057, +0.057] | 5 | 5 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.5 | 3 | 70 | 0.286 | 0.208 | -0.057 | [-0.143, +0.029] | 3 | 7 | 0.344 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.8 | 1 | 105 | 0.105 | 0.156 | -0.038 | [-0.086, +0.010] | 1 | 5 | 0.219 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.8 | 3 | 70 | 0.257 | 0.155 | -0.086 | [-0.186, +0.000] | 3 | 9 | 0.146 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.95 | 1 | 105 | 0.143 | 0.042 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.95 | 3 | 70 | 0.343 | 0.042 | 0.000 | [-0.071, +0.071] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.5 | 1 | 105 | 0.086 | 0.247 | -0.057 | [-0.124, +0.000] | 3 | 9 | 0.146 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.5 | 3 | 70 | 0.300 | 0.253 | -0.043 | [-0.129, +0.043] | 4 | 7 | 0.549 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.8 | 1 | 105 | 0.143 | 0.099 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.8 | 3 | 70 | 0.371 | 0.104 | 0.029 | [-0.057, +0.114] | 5 | 3 | 0.727 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.95 | 1 | 105 | 0.114 | 0.078 | -0.029 | [-0.067, +0.010] | 1 | 4 | 0.375 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.95 | 3 | 70 | 0.357 | 0.081 | 0.014 | [-0.057, +0.086] | 4 | 3 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.5 | 1 | 105 | 0.095 | 0.230 | -0.048 | [-0.114, +0.010] | 3 | 8 | 0.227 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.5 | 3 | 70 | 0.257 | 0.234 | -0.086 | [-0.186, +0.014] | 4 | 10 | 0.180 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.8 | 1 | 105 | 0.133 | 0.083 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.8 | 3 | 70 | 0.343 | 0.086 | 0.000 | [-0.071, +0.086] | 4 | 4 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.95 | 1 | 105 | 0.152 | 0.062 | 0.010 | [-0.029, +0.057] | 3 | 2 | 1.000 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.95 | 3 | 70 | 0.329 | 0.062 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | none | 1 | 105 | 0.143 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | none | 3 | 70 | 0.457 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | first@0.75 | 1 | 105 | 0.133 | 0.100 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | first@0.75 | 3 | 70 | 0.386 | 0.099 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.3_70b-instruct-q4_K_M | first@0.5 | 1 | 105 | 0.095 | 0.212 | -0.048 | [-0.105, +0.010] | 2 | 7 | 0.180 |
| llama3.3_70b-instruct-q4_K_M | first@0.5 | 3 | 70 | 0.386 | 0.209 | -0.071 | [-0.157, +0.014] | 3 | 8 | 0.227 |
| llama3.3_70b-instruct-q4_K_M | first@0.25 | 1 | 105 | 0.086 | 0.320 | -0.057 | [-0.124, +0.010] | 3 | 9 | 0.146 |
| llama3.3_70b-instruct-q4_K_M | first@0.25 | 3 | 70 | 0.371 | 0.316 | -0.086 | [-0.186, +0.014] | 3 | 9 | 0.146 |
| llama3.3_70b-instruct-q4_K_M | last@0.75 | 1 | 105 | 0.114 | 0.115 | -0.029 | [-0.076, +0.019] | 2 | 5 | 0.453 |
| llama3.3_70b-instruct-q4_K_M | last@0.75 | 3 | 70 | 0.457 | 0.114 | 0.000 | [-0.071, +0.071] | 3 | 3 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | last@0.5 | 1 | 105 | 0.124 | 0.228 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| llama3.3_70b-instruct-q4_K_M | last@0.5 | 3 | 70 | 0.457 | 0.225 | 0.000 | [-0.086, +0.086] | 5 | 5 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | last@0.25 | 1 | 105 | 0.086 | 0.339 | -0.057 | [-0.124, +0.000] | 3 | 9 | 0.146 |
| llama3.3_70b-instruct-q4_K_M | last@0.25 | 3 | 70 | 0.386 | 0.334 | -0.071 | [-0.157, +0.014] | 3 | 8 | 0.227 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.75 | 1 | 105 | 0.114 | 0.117 | -0.029 | [-0.076, +0.019] | 2 | 5 | 0.453 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.75 | 3 | 70 | 0.443 | 0.115 | -0.014 | [-0.071, +0.029] | 1 | 2 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.5 | 1 | 105 | 0.105 | 0.231 | -0.038 | [-0.105, +0.029] | 5 | 9 | 0.424 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.5 | 3 | 70 | 0.429 | 0.228 | -0.029 | [-0.114, +0.043] | 3 | 5 | 0.727 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.25 | 1 | 105 | 0.067 | 0.346 | -0.076 | [-0.133, -0.019] | 1 | 9 | 0.021 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.25 | 3 | 70 | 0.371 | 0.343 | -0.086 | [-0.186, +0.014] | 3 | 9 | 0.146 |
| llama3.3_70b-instruct-q4_K_M | no_desc | 1 | 105 | 0.057 | 0.576 | -0.086 | [-0.152, -0.029] | 1 | 10 | 0.012 |
| llama3.3_70b-instruct-q4_K_M | no_desc | 3 | 70 | 0.400 | 0.572 | -0.057 | [-0.157, +0.043] | 5 | 9 | 0.424 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.95 | 1 | 105 | 0.095 | 0.080 | -0.048 | [-0.105, +0.010] | 2 | 7 | 0.180 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.95 | 3 | 70 | 0.400 | 0.081 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.9 | 1 | 105 | 0.095 | 0.080 | -0.048 | [-0.105, +0.010] | 2 | 7 | 0.180 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.9 | 3 | 70 | 0.386 | 0.081 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.8 | 1 | 105 | 0.086 | 0.105 | -0.057 | [-0.124, +0.000] | 3 | 9 | 0.146 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.8 | 3 | 70 | 0.371 | 0.105 | -0.086 | [-0.157, -0.014] | 1 | 7 | 0.070 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.7 | 1 | 105 | 0.076 | 0.104 | -0.067 | [-0.124, -0.010] | 2 | 9 | 0.065 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.7 | 3 | 70 | 0.371 | 0.105 | -0.086 | [-0.157, -0.014] | 1 | 7 | 0.070 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.5 | 1 | 105 | 0.124 | 0.249 | -0.019 | [-0.076, +0.029] | 3 | 5 | 0.727 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.5 | 3 | 70 | 0.371 | 0.251 | -0.086 | [-0.186, +0.014] | 4 | 10 | 0.180 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.95 | 1 | 105 | 0.105 | 0.062 | -0.038 | [-0.086, +0.000] | 1 | 5 | 0.219 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.95 | 3 | 70 | 0.414 | 0.063 | -0.043 | [-0.100, +0.014] | 1 | 4 | 0.375 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.9 | 1 | 105 | 0.105 | 0.063 | -0.038 | [-0.095, +0.019] | 3 | 7 | 0.344 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.9 | 3 | 70 | 0.386 | 0.063 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.8 | 1 | 105 | 0.086 | 0.087 | -0.057 | [-0.114, +0.000] | 2 | 8 | 0.109 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.8 | 3 | 70 | 0.400 | 0.087 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.7 | 1 | 105 | 0.105 | 0.087 | -0.038 | [-0.095, +0.019] | 3 | 7 | 0.344 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.7 | 3 | 70 | 0.400 | 0.087 | -0.057 | [-0.129, +0.014] | 2 | 6 | 0.289 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.5 | 1 | 105 | 0.133 | 0.231 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.5 | 3 | 70 | 0.343 | 0.233 | -0.114 | [-0.214, -0.029] | 2 | 10 | 0.039 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s0 | 1 | 105 | 0.124 | 0.249 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s0 | 3 | 70 | 0.286 | 0.252 | -0.171 | [-0.271, -0.071] | 1 | 13 | 0.002 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s1 | 1 | 105 | 0.133 | 0.248 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s1 | 3 | 70 | 0.386 | 0.252 | -0.071 | [-0.171, +0.029] | 4 | 9 | 0.267 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s2 | 1 | 105 | 0.133 | 0.247 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s2 | 3 | 70 | 0.371 | 0.250 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s0 | 1 | 105 | 0.076 | 0.106 | -0.067 | [-0.124, -0.019] | 1 | 8 | 0.039 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s0 | 3 | 70 | 0.357 | 0.102 | -0.100 | [-0.186, -0.029] | 1 | 8 | 0.039 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s1 | 1 | 105 | 0.086 | 0.104 | -0.057 | [-0.114, -0.010] | 1 | 7 | 0.070 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s1 | 3 | 70 | 0.386 | 0.104 | -0.071 | [-0.143, -0.014] | 0 | 5 | 0.062 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s2 | 1 | 105 | 0.114 | 0.104 | -0.029 | [-0.076, +0.019] | 2 | 5 | 0.453 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s2 | 3 | 70 | 0.400 | 0.106 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s0 | 1 | 105 | 0.114 | 0.079 | -0.029 | [-0.086, +0.029] | 3 | 6 | 0.508 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s0 | 3 | 70 | 0.371 | 0.080 | -0.086 | [-0.157, -0.029] | 0 | 6 | 0.031 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s1 | 1 | 105 | 0.124 | 0.079 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s1 | 3 | 70 | 0.386 | 0.081 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s2 | 1 | 105 | 0.152 | 0.079 | 0.010 | [-0.048, +0.067] | 5 | 4 | 1.000 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s2 | 3 | 70 | 0.357 | 0.080 | -0.100 | [-0.171, -0.043] | 0 | 7 | 0.016 |
| qwen2.5_14b-instruct-q8_0 | none | 1 | 105 | 0.305 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | none | 3 | 70 | 0.443 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | first@0.75 | 1 | 105 | 0.229 | 0.103 | -0.076 | [-0.152, +0.000] | 5 | 13 | 0.096 |
| qwen2.5_14b-instruct-q8_0 | first@0.75 | 3 | 70 | 0.386 | 0.101 | -0.057 | [-0.157, +0.043] | 4 | 8 | 0.388 |
| qwen2.5_14b-instruct-q8_0 | first@0.5 | 1 | 105 | 0.257 | 0.215 | -0.048 | [-0.124, +0.029] | 5 | 10 | 0.302 |
| qwen2.5_14b-instruct-q8_0 | first@0.5 | 3 | 70 | 0.414 | 0.212 | -0.029 | [-0.129, +0.071] | 5 | 7 | 0.774 |
| qwen2.5_14b-instruct-q8_0 | first@0.25 | 1 | 105 | 0.286 | 0.325 | -0.019 | [-0.105, +0.067] | 9 | 11 | 0.824 |
| qwen2.5_14b-instruct-q8_0 | first@0.25 | 3 | 70 | 0.400 | 0.320 | -0.043 | [-0.129, +0.057] | 4 | 7 | 0.549 |
| qwen2.5_14b-instruct-q8_0 | last@0.75 | 1 | 105 | 0.238 | 0.115 | -0.067 | [-0.133, +0.000] | 3 | 10 | 0.092 |
| qwen2.5_14b-instruct-q8_0 | last@0.75 | 3 | 70 | 0.500 | 0.114 | 0.057 | [-0.043, +0.157] | 8 | 4 | 0.388 |
| qwen2.5_14b-instruct-q8_0 | last@0.5 | 1 | 105 | 0.257 | 0.229 | -0.048 | [-0.133, +0.038] | 8 | 13 | 0.383 |
| qwen2.5_14b-instruct-q8_0 | last@0.5 | 3 | 70 | 0.429 | 0.226 | -0.014 | [-0.129, +0.100] | 7 | 8 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | last@0.25 | 1 | 105 | 0.238 | 0.341 | -0.067 | [-0.152, +0.019] | 7 | 14 | 0.189 |
| qwen2.5_14b-instruct-q8_0 | last@0.25 | 3 | 70 | 0.429 | 0.336 | -0.014 | [-0.114, +0.086] | 6 | 7 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.75 | 1 | 105 | 0.295 | 0.116 | -0.010 | [-0.076, +0.067] | 7 | 8 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.75 | 3 | 70 | 0.429 | 0.114 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.5 | 1 | 105 | 0.257 | 0.231 | -0.048 | [-0.124, +0.019] | 5 | 10 | 0.302 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.5 | 3 | 70 | 0.386 | 0.228 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.25 | 1 | 105 | 0.257 | 0.348 | -0.048 | [-0.124, +0.029] | 6 | 11 | 0.332 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.25 | 3 | 70 | 0.414 | 0.345 | -0.029 | [-0.129, +0.071] | 5 | 7 | 0.774 |
| qwen2.5_14b-instruct-q8_0 | no_desc | 1 | 105 | 0.324 | 0.579 | 0.019 | [-0.076, +0.114] | 14 | 12 | 0.845 |
| qwen2.5_14b-instruct-q8_0 | no_desc | 3 | 70 | 0.400 | 0.574 | -0.043 | [-0.143, +0.071] | 6 | 9 | 0.607 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.95 | 1 | 105 | 0.305 | 0.063 | 0.000 | [-0.057, +0.057] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.95 | 3 | 70 | 0.429 | 0.065 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.9 | 1 | 105 | 0.305 | 0.063 | 0.000 | [-0.057, +0.057] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.9 | 3 | 70 | 0.443 | 0.065 | 0.000 | [-0.086, +0.086] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.8 | 1 | 105 | 0.257 | 0.109 | -0.048 | [-0.114, +0.010] | 3 | 8 | 0.227 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.8 | 3 | 70 | 0.400 | 0.115 | -0.043 | [-0.143, +0.043] | 4 | 7 | 0.549 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.7 | 1 | 105 | 0.257 | 0.109 | -0.048 | [-0.114, +0.019] | 4 | 9 | 0.267 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.7 | 3 | 70 | 0.429 | 0.115 | -0.014 | [-0.114, +0.086] | 6 | 7 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.5 | 1 | 105 | 0.276 | 0.255 | -0.029 | [-0.086, +0.029] | 4 | 7 | 0.549 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.5 | 3 | 70 | 0.386 | 0.261 | -0.057 | [-0.157, +0.043] | 5 | 9 | 0.424 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.95 | 1 | 105 | 0.295 | 0.041 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.95 | 3 | 70 | 0.429 | 0.041 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.9 | 1 | 105 | 0.305 | 0.041 | 0.000 | [-0.057, +0.057] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.9 | 3 | 70 | 0.429 | 0.041 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.8 | 1 | 105 | 0.295 | 0.087 | -0.010 | [-0.076, +0.048] | 5 | 6 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.8 | 3 | 70 | 0.443 | 0.090 | 0.000 | [-0.086, +0.086] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.7 | 1 | 105 | 0.295 | 0.087 | -0.010 | [-0.076, +0.048] | 5 | 6 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.7 | 3 | 70 | 0.443 | 0.090 | 0.000 | [-0.100, +0.100] | 6 | 6 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.5 | 1 | 105 | 0.286 | 0.232 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.5 | 3 | 70 | 0.343 | 0.236 | -0.100 | [-0.200, +0.000] | 3 | 10 | 0.092 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.8 | 1 | 105 | 0.286 | 0.109 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.8 | 3 | 70 | 0.414 | 0.113 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.95 | 1 | 105 | 0.286 | 0.062 | -0.019 | [-0.076, +0.029] | 3 | 5 | 0.727 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.95 | 3 | 70 | 0.400 | 0.064 | -0.043 | [-0.100, +0.014] | 1 | 4 | 0.375 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s0 | 1 | 105 | 0.276 | 0.254 | -0.029 | [-0.095, +0.038] | 5 | 8 | 0.581 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s0 | 3 | 70 | 0.429 | 0.262 | -0.014 | [-0.100, +0.071] | 4 | 5 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s1 | 1 | 105 | 0.257 | 0.255 | -0.048 | [-0.124, +0.019] | 5 | 10 | 0.302 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s1 | 3 | 70 | 0.386 | 0.262 | -0.057 | [-0.157, +0.043] | 5 | 9 | 0.424 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s2 | 1 | 105 | 0.314 | 0.254 | 0.010 | [-0.057, +0.076] | 7 | 6 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s2 | 3 | 70 | 0.314 | 0.261 | -0.129 | [-0.229, -0.029] | 3 | 12 | 0.035 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s0 | 1 | 105 | 0.257 | 0.110 | -0.048 | [-0.133, +0.029] | 7 | 12 | 0.359 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s0 | 3 | 70 | 0.400 | 0.112 | -0.043 | [-0.143, +0.057] | 4 | 7 | 0.549 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s1 | 1 | 105 | 0.295 | 0.109 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s1 | 3 | 70 | 0.443 | 0.114 | 0.000 | [-0.086, +0.086] | 5 | 5 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s2 | 1 | 105 | 0.295 | 0.108 | -0.010 | [-0.076, +0.057] | 6 | 7 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s2 | 3 | 70 | 0.429 | 0.115 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s0 | 1 | 105 | 0.286 | 0.062 | -0.019 | [-0.076, +0.029] | 3 | 5 | 0.727 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s0 | 3 | 70 | 0.414 | 0.064 | -0.029 | [-0.114, +0.057] | 3 | 5 | 0.727 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s1 | 1 | 105 | 0.295 | 0.062 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s1 | 3 | 70 | 0.443 | 0.065 | 0.000 | [-0.071, +0.086] | 4 | 4 | 1.000 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s2 | 1 | 105 | 0.324 | 0.062 | 0.019 | [-0.048, +0.086] | 8 | 6 | 0.791 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s2 | 3 | 70 | 0.457 | 0.064 | 0.014 | [-0.071, +0.100] | 5 | 4 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | none | 1 | 105 | 0.267 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | none | 3 | 70 | 0.443 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | first@0.75 | 1 | 105 | 0.305 | 0.103 | 0.038 | [-0.038, +0.114] | 10 | 6 | 0.454 |
| qwen2.5_32b-instruct-q8_0 | first@0.75 | 3 | 70 | 0.514 | 0.101 | 0.071 | [-0.029, +0.171] | 9 | 4 | 0.267 |
| qwen2.5_32b-instruct-q8_0 | first@0.5 | 1 | 105 | 0.314 | 0.215 | 0.048 | [-0.019, +0.124] | 10 | 5 | 0.302 |
| qwen2.5_32b-instruct-q8_0 | first@0.5 | 3 | 70 | 0.471 | 0.212 | 0.029 | [-0.057, +0.114] | 6 | 4 | 0.754 |
| qwen2.5_32b-instruct-q8_0 | first@0.25 | 1 | 105 | 0.295 | 0.325 | 0.029 | [-0.038, +0.095] | 9 | 6 | 0.607 |
| qwen2.5_32b-instruct-q8_0 | first@0.25 | 3 | 70 | 0.471 | 0.320 | 0.029 | [-0.071, +0.129] | 7 | 5 | 0.774 |
| qwen2.5_32b-instruct-q8_0 | last@0.75 | 1 | 105 | 0.267 | 0.115 | 0.000 | [-0.067, +0.067] | 6 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | last@0.75 | 3 | 70 | 0.543 | 0.114 | 0.100 | [+0.029, +0.186] | 8 | 1 | 0.039 |
| qwen2.5_32b-instruct-q8_0 | last@0.5 | 1 | 105 | 0.324 | 0.229 | 0.057 | [-0.038, +0.152] | 16 | 10 | 0.327 |
| qwen2.5_32b-instruct-q8_0 | last@0.5 | 3 | 70 | 0.514 | 0.226 | 0.071 | [-0.014, +0.157] | 8 | 3 | 0.227 |
| qwen2.5_32b-instruct-q8_0 | last@0.25 | 1 | 105 | 0.324 | 0.341 | 0.057 | [-0.029, +0.152] | 15 | 9 | 0.307 |
| qwen2.5_32b-instruct-q8_0 | last@0.25 | 3 | 70 | 0.571 | 0.336 | 0.129 | [+0.029, +0.229] | 12 | 3 | 0.035 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.75 | 1 | 105 | 0.314 | 0.116 | 0.048 | [-0.019, +0.114] | 9 | 4 | 0.267 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.75 | 3 | 70 | 0.529 | 0.114 | 0.086 | [-0.014, +0.186] | 9 | 3 | 0.146 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.5 | 1 | 105 | 0.305 | 0.231 | 0.038 | [-0.029, +0.105] | 9 | 5 | 0.424 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.5 | 3 | 70 | 0.514 | 0.228 | 0.071 | [-0.014, +0.157] | 8 | 3 | 0.227 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.25 | 1 | 105 | 0.276 | 0.348 | 0.010 | [-0.057, +0.076] | 7 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.25 | 3 | 70 | 0.500 | 0.345 | 0.057 | [-0.057, +0.171] | 10 | 6 | 0.454 |
| qwen2.5_32b-instruct-q8_0 | no_desc | 1 | 105 | 0.333 | 0.579 | 0.067 | [-0.010, +0.152] | 13 | 6 | 0.167 |
| qwen2.5_32b-instruct-q8_0 | no_desc | 3 | 70 | 0.486 | 0.574 | 0.043 | [-0.071, +0.157] | 10 | 7 | 0.629 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.95 | 1 | 105 | 0.267 | 0.063 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.95 | 3 | 70 | 0.457 | 0.060 | 0.014 | [-0.057, +0.086] | 4 | 3 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.9 | 1 | 105 | 0.257 | 0.063 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.9 | 3 | 70 | 0.486 | 0.060 | 0.043 | [-0.043, +0.129] | 6 | 3 | 0.508 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.8 | 1 | 105 | 0.267 | 0.103 | 0.000 | [-0.067, +0.067] | 6 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.8 | 3 | 70 | 0.514 | 0.100 | 0.071 | [-0.014, +0.171] | 8 | 3 | 0.227 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.7 | 1 | 105 | 0.267 | 0.103 | 0.000 | [-0.067, +0.067] | 6 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.7 | 3 | 70 | 0.500 | 0.101 | 0.057 | [-0.014, +0.143] | 6 | 2 | 0.289 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.5 | 1 | 105 | 0.286 | 0.259 | 0.019 | [-0.048, +0.086] | 8 | 6 | 0.791 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.5 | 3 | 70 | 0.443 | 0.264 | 0.000 | [-0.100, +0.100] | 6 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.95 | 1 | 105 | 0.276 | 0.049 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.95 | 3 | 70 | 0.443 | 0.049 | 0.000 | [-0.086, +0.086] | 4 | 4 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.9 | 1 | 105 | 0.267 | 0.049 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.9 | 3 | 70 | 0.457 | 0.049 | 0.014 | [-0.043, +0.071] | 3 | 2 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.8 | 1 | 105 | 0.267 | 0.089 | 0.000 | [-0.057, +0.057] | 5 | 5 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.8 | 3 | 70 | 0.500 | 0.089 | 0.057 | [-0.029, +0.143] | 7 | 3 | 0.344 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.7 | 1 | 105 | 0.276 | 0.090 | 0.010 | [-0.048, +0.076] | 6 | 5 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.7 | 3 | 70 | 0.471 | 0.090 | 0.029 | [-0.057, +0.114] | 6 | 4 | 0.754 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.5 | 1 | 105 | 0.286 | 0.241 | 0.019 | [-0.048, +0.086] | 8 | 6 | 0.791 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.5 | 3 | 70 | 0.457 | 0.247 | 0.014 | [-0.086, +0.114] | 7 | 6 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | inverse@0.95 | 1 | 105 | 0.286 | 0.062 | 0.019 | [-0.029, +0.076] | 5 | 3 | 0.727 |
| qwen2.5_32b-instruct-q8_0 | inverse@0.95 | 3 | 70 | 0.471 | 0.059 | 0.029 | [-0.043, +0.114] | 5 | 3 | 0.727 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s0 | 1 | 105 | 0.229 | 0.259 | -0.038 | [-0.105, +0.029] | 4 | 8 | 0.388 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s0 | 3 | 70 | 0.457 | 0.264 | 0.014 | [-0.086, +0.100] | 6 | 5 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s1 | 1 | 105 | 0.267 | 0.259 | 0.000 | [-0.067, +0.067] | 7 | 7 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s1 | 3 | 70 | 0.500 | 0.264 | 0.057 | [-0.029, +0.143] | 7 | 3 | 0.344 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s2 | 1 | 105 | 0.295 | 0.258 | 0.029 | [-0.038, +0.095] | 9 | 6 | 0.607 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s2 | 3 | 70 | 0.471 | 0.263 | 0.029 | [-0.057, +0.114] | 6 | 4 | 0.754 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s0 | 1 | 105 | 0.219 | 0.101 | -0.048 | [-0.105, +0.010] | 3 | 8 | 0.227 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s0 | 3 | 70 | 0.500 | 0.099 | 0.057 | [-0.043, +0.157] | 8 | 4 | 0.388 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s1 | 1 | 105 | 0.267 | 0.102 | 0.000 | [-0.048, +0.057] | 4 | 4 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s1 | 3 | 70 | 0.543 | 0.100 | 0.100 | [+0.029, +0.186] | 8 | 1 | 0.039 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s2 | 1 | 105 | 0.248 | 0.101 | -0.019 | [-0.086, +0.048] | 5 | 7 | 0.774 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s2 | 3 | 70 | 0.457 | 0.100 | 0.014 | [-0.086, +0.100] | 6 | 5 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s0 | 1 | 105 | 0.267 | 0.062 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s0 | 3 | 70 | 0.486 | 0.060 | 0.043 | [-0.014, +0.100] | 4 | 1 | 0.375 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s1 | 1 | 105 | 0.238 | 0.062 | -0.029 | [-0.076, +0.010] | 1 | 4 | 0.375 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s1 | 3 | 70 | 0.471 | 0.060 | 0.029 | [-0.043, +0.100] | 4 | 2 | 0.688 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s2 | 1 | 105 | 0.276 | 0.062 | 0.010 | [-0.038, +0.057] | 4 | 3 | 1.000 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s2 | 3 | 70 | 0.471 | 0.059 | 0.029 | [-0.043, +0.100] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | none | 1 | 105 | 0.200 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | none | 3 | 70 | 0.443 | 0.000 | 0.000 | [+0.000, +0.000] | 0 | 0 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | first@0.75 | 1 | 105 | 0.210 | 0.103 | 0.010 | [-0.048, +0.067] | 5 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | first@0.75 | 3 | 70 | 0.443 | 0.101 | 0.000 | [-0.071, +0.086] | 4 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | first@0.5 | 1 | 105 | 0.219 | 0.215 | 0.019 | [-0.048, +0.086] | 7 | 5 | 0.774 |
| qwen2.5_7b-instruct-q8_0 | first@0.5 | 3 | 70 | 0.371 | 0.212 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | first@0.25 | 1 | 105 | 0.181 | 0.325 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| qwen2.5_7b-instruct-q8_0 | first@0.25 | 3 | 70 | 0.371 | 0.320 | -0.071 | [-0.171, +0.014] | 3 | 8 | 0.227 |
| qwen2.5_7b-instruct-q8_0 | last@0.75 | 1 | 105 | 0.171 | 0.115 | -0.029 | [-0.076, +0.019] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | last@0.75 | 3 | 70 | 0.386 | 0.114 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | last@0.5 | 1 | 105 | 0.210 | 0.229 | 0.010 | [-0.067, +0.086] | 8 | 7 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | last@0.5 | 3 | 70 | 0.400 | 0.226 | -0.043 | [-0.143, +0.043] | 4 | 7 | 0.549 |
| qwen2.5_7b-instruct-q8_0 | last@0.25 | 1 | 105 | 0.133 | 0.341 | -0.067 | [-0.124, -0.019] | 1 | 8 | 0.039 |
| qwen2.5_7b-instruct-q8_0 | last@0.25 | 3 | 70 | 0.343 | 0.336 | -0.100 | [-0.200, -0.014] | 2 | 9 | 0.065 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.75 | 1 | 105 | 0.210 | 0.116 | 0.010 | [-0.019, +0.048] | 2 | 1 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.75 | 3 | 70 | 0.386 | 0.114 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.5 | 1 | 105 | 0.210 | 0.231 | 0.010 | [-0.019, +0.048] | 2 | 1 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.5 | 3 | 70 | 0.343 | 0.228 | -0.100 | [-0.200, -0.014] | 2 | 9 | 0.065 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.25 | 1 | 105 | 0.152 | 0.348 | -0.048 | [-0.105, +0.010] | 3 | 8 | 0.227 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.25 | 3 | 70 | 0.329 | 0.345 | -0.114 | [-0.214, -0.014] | 3 | 11 | 0.057 |
| qwen2.5_7b-instruct-q8_0 | no_desc | 1 | 105 | 0.133 | 0.579 | -0.067 | [-0.133, -0.010] | 2 | 9 | 0.065 |
| qwen2.5_7b-instruct-q8_0 | no_desc | 3 | 70 | 0.400 | 0.574 | -0.043 | [-0.143, +0.057] | 6 | 9 | 0.607 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.95 | 1 | 105 | 0.210 | 0.080 | 0.010 | [-0.038, +0.057] | 4 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.95 | 3 | 70 | 0.371 | 0.082 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.9 | 1 | 105 | 0.200 | 0.080 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.9 | 3 | 70 | 0.371 | 0.082 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.8 | 1 | 105 | 0.210 | 0.101 | 0.010 | [-0.038, +0.057] | 4 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.8 | 3 | 70 | 0.371 | 0.105 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.7 | 1 | 105 | 0.200 | 0.101 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.7 | 3 | 70 | 0.371 | 0.105 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.5 | 1 | 105 | 0.181 | 0.249 | -0.019 | [-0.067, +0.029] | 3 | 5 | 0.727 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.5 | 3 | 70 | 0.329 | 0.255 | -0.114 | [-0.214, -0.029] | 2 | 10 | 0.039 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.95 | 1 | 105 | 0.219 | 0.062 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.95 | 3 | 70 | 0.357 | 0.062 | -0.086 | [-0.171, -0.014] | 1 | 7 | 0.070 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.9 | 1 | 105 | 0.219 | 0.062 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.9 | 3 | 70 | 0.357 | 0.062 | -0.086 | [-0.171, -0.014] | 1 | 7 | 0.070 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.8 | 1 | 105 | 0.210 | 0.083 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.8 | 3 | 70 | 0.371 | 0.086 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.7 | 1 | 105 | 0.219 | 0.083 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.7 | 3 | 70 | 0.371 | 0.086 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.5 | 1 | 105 | 0.190 | 0.230 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.5 | 3 | 70 | 0.343 | 0.234 | -0.100 | [-0.186, -0.014] | 2 | 9 | 0.065 |
| qwen2.5_7b-instruct-q8_0 | drop_description | 1 | 105 | 0.171 | 0.138 | -0.029 | [-0.076, +0.010] | 1 | 4 | 0.375 |
| qwen2.5_7b-instruct-q8_0 | drop_description | 3 | 70 | 0.400 | 0.140 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | drop_param_description | 1 | 105 | 0.171 | 0.439 | -0.029 | [-0.086, +0.029] | 3 | 6 | 0.508 |
| qwen2.5_7b-instruct-q8_0 | drop_param_description | 3 | 70 | 0.386 | 0.433 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | drop_optional_property | 1 | 105 | 0.200 | 0.288 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | drop_optional_property | 3 | 70 | 0.371 | 0.275 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | easytool | 1 | 105 | 0.210 | 0.179 | 0.010 | [-0.029, +0.057] | 3 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | easytool | 3 | 70 | 0.400 | 0.176 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.5 | 1 | 105 | 0.181 | 0.249 | -0.019 | [-0.076, +0.038] | 4 | 6 | 0.754 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.5 | 3 | 70 | 0.414 | 0.201 | -0.029 | [-0.114, +0.057] | 4 | 6 | 0.754 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.8 | 1 | 105 | 0.190 | 0.101 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.8 | 3 | 70 | 0.386 | 0.082 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.95 | 1 | 105 | 0.200 | 0.080 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc@0.95 | 3 | 70 | 0.371 | 0.066 | -0.071 | [-0.157, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.5 | 1 | 105 | 0.190 | 0.230 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.5 | 3 | 70 | 0.400 | 0.184 | -0.043 | [-0.129, +0.043] | 3 | 6 | 0.508 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.8 | 1 | 105 | 0.190 | 0.083 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.8 | 3 | 70 | 0.400 | 0.066 | -0.043 | [-0.129, +0.043] | 3 | 6 | 0.508 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.95 | 1 | 105 | 0.210 | 0.062 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | hist_vgc_text@0.95 | 3 | 70 | 0.386 | 0.049 | -0.057 | [-0.114, -0.014] | 0 | 4 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.5 | 1 | 105 | 0.190 | 0.248 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.5 | 3 | 70 | 0.400 | 0.255 | -0.043 | [-0.143, +0.043] | 4 | 7 | 0.549 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.8 | 1 | 105 | 0.257 | 0.101 | 0.057 | [+0.019, +0.105] | 6 | 0 | 0.031 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.8 | 3 | 70 | 0.400 | 0.104 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.95 | 1 | 105 | 0.229 | 0.081 | 0.029 | [-0.010, +0.076] | 4 | 1 | 0.375 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.95 | 3 | 70 | 0.414 | 0.082 | -0.029 | [-0.114, +0.057] | 4 | 6 | 0.754 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s0 | 1 | 105 | 0.210 | 0.249 | 0.010 | [-0.067, +0.086] | 8 | 7 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s0 | 3 | 70 | 0.357 | 0.256 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s1 | 1 | 105 | 0.190 | 0.251 | -0.010 | [-0.067, +0.048] | 4 | 5 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s1 | 3 | 70 | 0.414 | 0.256 | -0.029 | [-0.114, +0.057] | 4 | 6 | 0.754 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s2 | 1 | 105 | 0.190 | 0.249 | -0.010 | [-0.067, +0.048] | 5 | 6 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s2 | 3 | 70 | 0.357 | 0.254 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s0 | 1 | 105 | 0.229 | 0.101 | 0.029 | [-0.038, +0.086] | 7 | 4 | 0.549 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s0 | 3 | 70 | 0.371 | 0.102 | -0.071 | [-0.157, +0.014] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s1 | 1 | 105 | 0.219 | 0.100 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s1 | 3 | 70 | 0.400 | 0.104 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s2 | 1 | 105 | 0.190 | 0.099 | -0.010 | [-0.057, +0.038] | 3 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s2 | 3 | 70 | 0.386 | 0.105 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s0 | 1 | 105 | 0.248 | 0.079 | 0.048 | [-0.010, +0.114] | 8 | 3 | 0.227 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s0 | 3 | 70 | 0.357 | 0.081 | -0.086 | [-0.157, -0.029] | 0 | 6 | 0.031 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s1 | 1 | 105 | 0.238 | 0.078 | 0.038 | [+0.010, +0.076] | 4 | 0 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s1 | 3 | 70 | 0.414 | 0.082 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s2 | 1 | 105 | 0.248 | 0.079 | 0.048 | [+0.000, +0.095] | 6 | 1 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s2 | 3 | 70 | 0.386 | 0.080 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.25 | 1 | 105 | 0.152 | 0.303 | -0.048 | [-0.095, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.25 | 3 | 70 | 0.343 | 0.300 | -0.100 | [-0.200, -0.014] | 2 | 9 | 0.065 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.5 | 1 | 105 | 0.162 | 0.211 | -0.038 | [-0.076, -0.010] | 0 | 4 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.5 | 3 | 70 | 0.386 | 0.209 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.75 | 1 | 105 | 0.200 | 0.110 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.75 | 3 | 70 | 0.429 | 0.109 | -0.014 | [-0.057, +0.029] | 1 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.5 | 1 | 105 | 0.152 | 0.249 | -0.048 | [-0.095, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.5 | 3 | 70 | 0.429 | 0.253 | -0.014 | [-0.086, +0.057] | 3 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.8 | 1 | 105 | 0.181 | 0.181 | -0.019 | [-0.057, +0.019] | 1 | 3 | 0.625 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.8 | 3 | 70 | 0.371 | 0.183 | -0.071 | [-0.157, +0.000] | 2 | 7 | 0.180 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.95 | 1 | 105 | 0.200 | 0.052 | 0.000 | [-0.057, +0.048] | 4 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.95 | 3 | 70 | 0.414 | 0.055 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.5 | 1 | 105 | 0.200 | 0.236 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.5 | 3 | 70 | 0.357 | 0.241 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.7 | 1 | 105 | 0.210 | 0.109 | 0.010 | [-0.048, +0.067] | 5 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.7 | 3 | 70 | 0.429 | 0.115 | -0.014 | [-0.086, +0.043] | 2 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.8 | 1 | 105 | 0.210 | 0.095 | 0.010 | [-0.038, +0.057] | 4 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.8 | 3 | 70 | 0.386 | 0.099 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.9 | 1 | 105 | 0.219 | 0.066 | 0.019 | [-0.038, +0.076] | 5 | 3 | 0.727 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.9 | 3 | 70 | 0.371 | 0.069 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.95 | 1 | 105 | 0.200 | 0.061 | 0.000 | [-0.048, +0.048] | 3 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.95 | 3 | 70 | 0.371 | 0.062 | -0.071 | [-0.143, +0.000] | 1 | 6 | 0.125 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_a | 1 | 105 | 0.229 | 0.160 | 0.029 | [-0.019, +0.076] | 5 | 2 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_a | 3 | 70 | 0.357 | 0.163 | -0.086 | [-0.171, +0.000] | 2 | 8 | 0.109 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_b | 1 | 105 | 0.210 | 0.071 | 0.010 | [-0.029, +0.048] | 3 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_b | 3 | 70 | 0.400 | 0.072 | -0.043 | [-0.114, +0.014] | 1 | 4 | 0.375 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.5 | 1 | 105 | 0.162 | 0.229 | -0.038 | [-0.086, +0.000] | 1 | 5 | 0.219 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.5 | 3 | 70 | 0.400 | 0.232 | -0.043 | [-0.143, +0.043] | 4 | 7 | 0.549 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.8 | 1 | 105 | 0.190 | 0.163 | -0.010 | [-0.048, +0.029] | 2 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.8 | 3 | 70 | 0.343 | 0.163 | -0.100 | [-0.171, -0.029] | 0 | 7 | 0.016 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.95 | 1 | 105 | 0.219 | 0.034 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.95 | 3 | 70 | 0.386 | 0.035 | -0.057 | [-0.129, +0.000] | 1 | 5 | 0.219 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.5 | 1 | 105 | 0.210 | 0.212 | 0.010 | [-0.048, +0.067] | 5 | 4 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.5 | 3 | 70 | 0.357 | 0.213 | -0.086 | [-0.186, +0.014] | 3 | 9 | 0.146 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.8 | 1 | 105 | 0.190 | 0.102 | -0.010 | [-0.057, +0.029] | 2 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.8 | 3 | 70 | 0.400 | 0.102 | -0.043 | [-0.114, +0.029] | 2 | 5 | 0.453 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.95 | 1 | 105 | 0.219 | 0.083 | 0.019 | [-0.038, +0.067] | 5 | 3 | 0.727 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.95 | 3 | 70 | 0.386 | 0.081 | -0.057 | [-0.143, +0.014] | 2 | 6 | 0.289 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.5 | 1 | 105 | 0.210 | 0.203 | 0.010 | [-0.038, +0.057] | 4 | 3 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.5 | 3 | 70 | 0.386 | 0.205 | -0.057 | [-0.143, +0.029] | 3 | 7 | 0.344 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.8 | 1 | 105 | 0.200 | 0.094 | 0.000 | [-0.038, +0.038] | 2 | 2 | 1.000 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.8 | 3 | 70 | 0.414 | 0.095 | -0.029 | [-0.114, +0.043] | 3 | 5 | 0.727 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.95 | 1 | 105 | 0.219 | 0.075 | 0.019 | [-0.029, +0.067] | 4 | 2 | 0.688 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.95 | 3 | 70 | 0.414 | 0.074 | -0.029 | [-0.100, +0.043] | 2 | 4 | 0.688 |

## BFCL failures by kind

Checked in order: wrong function, wrong number of calls, an unexpected parameter, a missing required parameter, a wrong value.

| model | condition | failures | wrong_function | call_count | unexpected_param | missing_param | wrong_value | unparsed |
|---|---|---|---|---|---|---|---|---|
| llama3.1_8b-instruct-q8_0 | none | 63 | 4 | 8 | 0 | 3 | 48 | 0 |
| llama3.1_8b-instruct-q8_0 | first@0.75 | 105 | 3 | 8 | 0 | 0 | 94 | 0 |
| llama3.1_8b-instruct-q8_0 | first@0.5 | 130 | 3 | 8 | 0 | 0 | 119 | 0 |
| llama3.1_8b-instruct-q8_0 | first@0.25 | 148 | 3 | 11 | 0 | 0 | 134 | 0 |
| llama3.1_8b-instruct-q8_0 | last@0.75 | 67 | 3 | 8 | 0 | 3 | 53 | 0 |
| llama3.1_8b-instruct-q8_0 | last@0.5 | 73 | 3 | 12 | 0 | 2 | 56 | 0 |
| llama3.1_8b-instruct-q8_0 | last@0.25 | 115 | 5 | 9 | 0 | 3 | 98 | 0 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.75 | 72 | 4 | 10 | 0 | 3 | 55 | 0 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.5 | 102 | 2 | 11 | 0 | 1 | 88 | 0 |
| llama3.1_8b-instruct-q8_0 | llmlingua2@0.25 | 155 | 3 | 11 | 0 | 2 | 139 | 0 |
| llama3.1_8b-instruct-q8_0 | no_desc | 170 | 6 | 14 | 0 | 2 | 148 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc@0.95 | 76 | 3 | 7 | 0 | 3 | 63 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc@0.9 | 76 | 3 | 7 | 0 | 3 | 63 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc@0.8 | 89 | 3 | 11 | 0 | 3 | 72 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc@0.7 | 89 | 3 | 11 | 0 | 3 | 72 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc@0.5 | 101 | 4 | 9 | 0 | 2 | 86 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.95 | 69 | 3 | 8 | 0 | 3 | 55 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.9 | 69 | 3 | 8 | 0 | 3 | 55 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.8 | 78 | 3 | 12 | 0 | 3 | 60 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.7 | 79 | 3 | 13 | 0 | 3 | 60 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text@0.5 | 90 | 4 | 10 | 0 | 2 | 74 | 0 |
| llama3.1_8b-instruct-q8_0 | drop_description | 66 | 4 | 12 | 0 | 2 | 48 | 0 |
| llama3.1_8b-instruct-q8_0 | drop_param_description | 166 | 4 | 10 | 0 | 2 | 150 | 0 |
| llama3.1_8b-instruct-q8_0 | drop_optional_property | 148 | 4 | 12 | 0 | 2 | 129 | 1 |
| llama3.1_8b-instruct-q8_0 | drop_enum | 79 | 4 | 7 | 0 | 2 | 66 | 0 |
| llama3.1_8b-instruct-q8_0 | drop_default | 68 | 4 | 8 | 0 | 3 | 53 | 0 |
| llama3.1_8b-instruct-q8_0 | easytool | 85 | 4 | 12 | 0 | 1 | 68 | 0 |
| llama3.1_8b-instruct-q8_0 | inverse@0.5 | 183 | 3 | 11 | 0 | 2 | 167 | 0 |
| llama3.1_8b-instruct-q8_0 | inverse@0.8 | 150 | 5 | 10 | 0 | 3 | 132 | 0 |
| llama3.1_8b-instruct-q8_0 | inverse@0.95 | 140 | 5 | 11 | 0 | 2 | 122 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_none | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_none | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.5 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.8 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_scrub_vgc@0.95 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.5 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.8 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | opaque_vgc@0.95 | 600 | 600 | 0 | 0 | 0 | 0 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s0 | 143 | 3 | 8 | 0 | 0 | 132 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s1 | 159 | 5 | 11 | 0 | 1 | 141 | 1 |
| llama3.1_8b-instruct-q8_0 | random@0.5_s2 | 154 | 6 | 10 | 0 | 1 | 137 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s0 | 119 | 3 | 9 | 0 | 1 | 106 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s1 | 121 | 4 | 10 | 0 | 1 | 105 | 1 |
| llama3.1_8b-instruct-q8_0 | random@0.8_s2 | 116 | 4 | 12 | 0 | 2 | 98 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s0 | 105 | 3 | 9 | 0 | 1 | 92 | 0 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s1 | 112 | 4 | 9 | 0 | 2 | 96 | 1 |
| llama3.1_8b-instruct-q8_0 | random@0.95_s2 | 95 | 4 | 10 | 0 | 2 | 79 | 0 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.25 | 122 | 3 | 12 | 0 | 1 | 105 | 1 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.5 | 93 | 2 | 8 | 0 | 2 | 81 | 0 |
| llama3.1_8b-instruct-q8_0 | selective_context@0.75 | 75 | 3 | 9 | 0 | 2 | 61 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.5 | 98 | 4 | 10 | 0 | 1 | 83 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.8 | 100 | 5 | 9 | 0 | 3 | 83 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_j70b@0.95 | 76 | 3 | 8 | 0 | 3 | 62 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.5 | 103 | 5 | 9 | 0 | 2 | 87 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.7 | 86 | 3 | 10 | 0 | 3 | 70 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.8 | 81 | 3 | 8 | 0 | 3 | 67 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.9 | 74 | 3 | 7 | 0 | 3 | 61 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_k3@0.95 | 72 | 4 | 7 | 0 | 3 | 58 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_keepstruct@0.5 | 93 | 4 | 10 | 0 | 2 | 77 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_keepstruct@0.8 | 80 | 3 | 13 | 0 | 4 | 60 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_a | 72 | 4 | 11 | 0 | 3 | 54 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_kind_b | 70 | 3 | 11 | 0 | 4 | 52 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.5 | 92 | 4 | 11 | 1 | 1 | 75 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.8 | 88 | 5 | 11 | 0 | 3 | 69 | 0 |
| llama3.1_8b-instruct-q8_0 | vgc_text_j70b@0.95 | 65 | 3 | 9 | 0 | 3 | 50 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.5 | 97 | 5 | 10 | 0 | 1 | 81 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.8 | 88 | 2 | 10 | 0 | 4 | 72 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc@0.95 | 81 | 4 | 8 | 0 | 4 | 65 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.5 | 95 | 5 | 11 | 0 | 1 | 78 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.8 | 82 | 2 | 11 | 0 | 4 | 65 | 0 |
| llama3.1_8b-instruct-q8_0 | xfer_vgc_text@0.95 | 77 | 4 | 8 | 0 | 5 | 60 | 0 |
| llama3.3_70b-instruct-q4_K_M | none | 29 | 1 | 5 | 0 | 4 | 19 | 0 |
| llama3.3_70b-instruct-q4_K_M | first@0.75 | 59 | 2 | 5 | 0 | 1 | 50 | 1 |
| llama3.3_70b-instruct-q4_K_M | first@0.5 | 67 | 3 | 5 | 0 | 1 | 56 | 2 |
| llama3.3_70b-instruct-q4_K_M | first@0.25 | 95 | 3 | 5 | 0 | 0 | 84 | 3 |
| llama3.3_70b-instruct-q4_K_M | last@0.75 | 38 | 1 | 5 | 0 | 2 | 30 | 0 |
| llama3.3_70b-instruct-q4_K_M | last@0.5 | 41 | 2 | 5 | 0 | 2 | 32 | 0 |
| llama3.3_70b-instruct-q4_K_M | last@0.25 | 69 | 3 | 5 | 0 | 2 | 57 | 2 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.75 | 26 | 1 | 5 | 0 | 2 | 17 | 1 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.5 | 49 | 2 | 5 | 0 | 1 | 41 | 0 |
| llama3.3_70b-instruct-q4_K_M | llmlingua2@0.25 | 91 | 3 | 5 | 0 | 1 | 80 | 2 |
| llama3.3_70b-instruct-q4_K_M | no_desc | 89 | 3 | 6 | 0 | 2 | 76 | 2 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.95 | 52 | 1 | 4 | 0 | 2 | 44 | 1 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.9 | 52 | 1 | 4 | 0 | 2 | 44 | 1 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.8 | 63 | 1 | 4 | 0 | 2 | 54 | 2 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.7 | 63 | 1 | 4 | 0 | 2 | 55 | 1 |
| llama3.3_70b-instruct-q4_K_M | vgc@0.5 | 79 | 2 | 4 | 0 | 1 | 69 | 3 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.95 | 30 | 1 | 5 | 0 | 2 | 22 | 0 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.9 | 33 | 1 | 5 | 0 | 2 | 23 | 2 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.8 | 37 | 1 | 5 | 0 | 3 | 28 | 0 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.7 | 38 | 1 | 5 | 1 | 2 | 27 | 2 |
| llama3.3_70b-instruct-q4_K_M | vgc_text@0.5 | 56 | 2 | 5 | 0 | 0 | 47 | 2 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s0 | 103 | 2 | 5 | 2 | 2 | 91 | 1 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s1 | 113 | 2 | 8 | 0 | 0 | 103 | 0 |
| llama3.3_70b-instruct-q4_K_M | random@0.5_s2 | 108 | 2 | 5 | 0 | 2 | 97 | 2 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s0 | 91 | 1 | 5 | 1 | 0 | 84 | 0 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s1 | 90 | 1 | 7 | 0 | 2 | 79 | 1 |
| llama3.3_70b-instruct-q4_K_M | random@0.8_s2 | 81 | 1 | 5 | 1 | 1 | 71 | 2 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s0 | 75 | 1 | 5 | 0 | 0 | 67 | 2 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s1 | 74 | 1 | 6 | 0 | 2 | 64 | 1 |
| llama3.3_70b-instruct-q4_K_M | random@0.95_s2 | 66 | 1 | 5 | 0 | 1 | 58 | 1 |
| llama3.3_70b-instruct-q4_K_M | vgc_keepstruct@0.5 | 60 | 2 | 5 | 0 | 2 | 48 | 3 |
| llama3.3_70b-instruct-q4_K_M | vgc_keepstruct@0.8 | 38 | 1 | 5 | 1 | 3 | 27 | 1 |
| qwen2.5_14b-instruct-q8_0 | none | 22 | 2 | 3 | 0 | 1 | 16 | 0 |
| qwen2.5_14b-instruct-q8_0 | first@0.75 | 50 | 3 | 2 | 0 | 0 | 45 | 0 |
| qwen2.5_14b-instruct-q8_0 | first@0.5 | 70 | 4 | 1 | 0 | 1 | 64 | 0 |
| qwen2.5_14b-instruct-q8_0 | first@0.25 | 92 | 3 | 2 | 0 | 0 | 87 | 0 |
| qwen2.5_14b-instruct-q8_0 | last@0.75 | 23 | 2 | 2 | 0 | 1 | 18 | 0 |
| qwen2.5_14b-instruct-q8_0 | last@0.5 | 24 | 2 | 2 | 0 | 1 | 18 | 1 |
| qwen2.5_14b-instruct-q8_0 | last@0.25 | 69 | 3 | 1 | 0 | 2 | 60 | 3 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.75 | 16 | 2 | 2 | 0 | 0 | 12 | 0 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.5 | 35 | 2 | 2 | 0 | 0 | 29 | 2 |
| qwen2.5_14b-instruct-q8_0 | llmlingua2@0.25 | 94 | 3 | 1 | 0 | 2 | 88 | 0 |
| qwen2.5_14b-instruct-q8_0 | no_desc | 89 | 4 | 3 | 0 | 0 | 81 | 1 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.95 | 66 | 3 | 6 | 0 | 1 | 55 | 1 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.9 | 66 | 3 | 5 | 0 | 1 | 56 | 1 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.8 | 74 | 3 | 4 | 0 | 2 | 63 | 2 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.7 | 73 | 3 | 4 | 0 | 2 | 62 | 2 |
| qwen2.5_14b-instruct-q8_0 | vgc@0.5 | 88 | 3 | 5 | 0 | 1 | 75 | 4 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.95 | 36 | 3 | 4 | 0 | 1 | 28 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.9 | 34 | 3 | 4 | 0 | 1 | 26 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.8 | 41 | 3 | 3 | 0 | 0 | 35 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.7 | 42 | 3 | 3 | 0 | 0 | 36 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_text@0.5 | 49 | 4 | 3 | 0 | 0 | 42 | 0 |
| qwen2.5_14b-instruct-q8_0 | drop_description | 22 | 1 | 3 | 0 | 1 | 17 | 0 |
| qwen2.5_14b-instruct-q8_0 | drop_param_description | 95 | 4 | 3 | 0 | 2 | 85 | 1 |
| qwen2.5_14b-instruct-q8_0 | drop_optional_property | 77 | 3 | 1 | 0 | 4 | 68 | 1 |
| qwen2.5_14b-instruct-q8_0 | drop_enum | 42 | 2 | 3 | 0 | 1 | 36 | 0 |
| qwen2.5_14b-instruct-q8_0 | drop_default | 28 | 2 | 4 | 0 | 1 | 21 | 0 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.8 | 98 | 4 | 3 | 0 | 3 | 87 | 1 |
| qwen2.5_14b-instruct-q8_0 | inverse@0.95 | 82 | 3 | 2 | 0 | 2 | 74 | 1 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s0 | 109 | 4 | 4 | 0 | 4 | 95 | 2 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s1 | 116 | 3 | 6 | 0 | 0 | 105 | 2 |
| qwen2.5_14b-instruct-q8_0 | random@0.5_s2 | 109 | 4 | 4 | 0 | 3 | 96 | 2 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s0 | 84 | 3 | 2 | 0 | 1 | 77 | 1 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s1 | 89 | 1 | 5 | 0 | 1 | 82 | 0 |
| qwen2.5_14b-instruct-q8_0 | random@0.8_s2 | 95 | 3 | 2 | 0 | 3 | 86 | 1 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s0 | 68 | 2 | 4 | 0 | 3 | 58 | 1 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s1 | 75 | 1 | 6 | 0 | 0 | 68 | 0 |
| qwen2.5_14b-instruct-q8_0 | random@0.95_s2 | 65 | 2 | 4 | 0 | 4 | 54 | 1 |
| qwen2.5_14b-instruct-q8_0 | vgc_keepstruct@0.5 | 49 | 3 | 4 | 0 | 0 | 42 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_keepstruct@0.8 | 42 | 3 | 2 | 0 | 0 | 37 | 0 |
| qwen2.5_14b-instruct-q8_0 | vgc_kind_b | 33 | 2 | 3 | 0 | 0 | 28 | 0 |
| qwen2.5_32b-instruct-q8_0 | none | 16 | 1 | 2 | 0 | 0 | 13 | 0 |
| qwen2.5_32b-instruct-q8_0 | first@0.75 | 39 | 2 | 2 | 0 | 0 | 35 | 0 |
| qwen2.5_32b-instruct-q8_0 | first@0.5 | 51 | 3 | 2 | 0 | 1 | 45 | 0 |
| qwen2.5_32b-instruct-q8_0 | first@0.25 | 63 | 3 | 2 | 0 | 0 | 58 | 0 |
| qwen2.5_32b-instruct-q8_0 | last@0.75 | 20 | 1 | 2 | 0 | 1 | 16 | 0 |
| qwen2.5_32b-instruct-q8_0 | last@0.5 | 28 | 1 | 3 | 0 | 1 | 23 | 0 |
| qwen2.5_32b-instruct-q8_0 | last@0.25 | 43 | 2 | 2 | 0 | 2 | 36 | 1 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.75 | 14 | 1 | 2 | 0 | 0 | 11 | 0 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.5 | 28 | 1 | 3 | 0 | 1 | 23 | 0 |
| qwen2.5_32b-instruct-q8_0 | llmlingua2@0.25 | 68 | 3 | 2 | 0 | 1 | 61 | 1 |
| qwen2.5_32b-instruct-q8_0 | no_desc | 74 | 3 | 3 | 0 | 0 | 68 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.95 | 54 | 1 | 2 | 0 | 2 | 49 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.9 | 56 | 1 | 2 | 0 | 2 | 51 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.8 | 67 | 3 | 3 | 0 | 3 | 58 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.7 | 66 | 3 | 3 | 0 | 3 | 57 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc@0.5 | 79 | 2 | 4 | 0 | 2 | 70 | 1 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.95 | 22 | 1 | 1 | 0 | 0 | 20 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.9 | 22 | 1 | 1 | 0 | 0 | 20 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.8 | 33 | 3 | 2 | 0 | 0 | 28 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.7 | 33 | 3 | 2 | 0 | 0 | 28 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_text@0.5 | 46 | 2 | 3 | 0 | 0 | 41 | 0 |
| qwen2.5_32b-instruct-q8_0 | drop_description | 14 | 1 | 3 | 0 | 0 | 10 | 0 |
| qwen2.5_32b-instruct-q8_0 | drop_param_description | 63 | 2 | 2 | 0 | 2 | 57 | 0 |
| qwen2.5_32b-instruct-q8_0 | drop_optional_property | 44 | 1 | 3 | 0 | 3 | 37 | 0 |
| qwen2.5_32b-instruct-q8_0 | drop_enum | 34 | 1 | 2 | 0 | 0 | 31 | 0 |
| qwen2.5_32b-instruct-q8_0 | drop_default | 23 | 1 | 2 | 0 | 0 | 20 | 0 |
| qwen2.5_32b-instruct-q8_0 | inverse@0.95 | 54 | 2 | 2 | 0 | 1 | 49 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s0 | 84 | 2 | 4 | 0 | 2 | 76 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s1 | 84 | 2 | 4 | 0 | 0 | 77 | 1 |
| qwen2.5_32b-instruct-q8_0 | random@0.5_s2 | 87 | 3 | 3 | 0 | 2 | 79 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s0 | 70 | 3 | 4 | 0 | 1 | 62 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s1 | 68 | 2 | 3 | 0 | 1 | 61 | 1 |
| qwen2.5_32b-instruct-q8_0 | random@0.8_s2 | 77 | 2 | 5 | 0 | 2 | 68 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s0 | 50 | 1 | 4 | 0 | 0 | 45 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s1 | 56 | 1 | 2 | 0 | 1 | 52 | 0 |
| qwen2.5_32b-instruct-q8_0 | random@0.95_s2 | 54 | 1 | 4 | 0 | 2 | 47 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_keepstruct@0.5 | 46 | 2 | 2 | 0 | 0 | 42 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_keepstruct@0.8 | 32 | 3 | 2 | 0 | 0 | 27 | 0 |
| qwen2.5_32b-instruct-q8_0 | vgc_kind_b | 22 | 1 | 2 | 0 | 0 | 19 | 0 |
| qwen2.5_7b-instruct-q8_0 | none | 26 | 1 | 2 | 0 | 1 | 20 | 2 |
| qwen2.5_7b-instruct-q8_0 | first@0.75 | 62 | 1 | 2 | 1 | 0 | 55 | 3 |
| qwen2.5_7b-instruct-q8_0 | first@0.5 | 76 | 2 | 1 | 0 | 0 | 71 | 2 |
| qwen2.5_7b-instruct-q8_0 | first@0.25 | 107 | 1 | 2 | 0 | 0 | 100 | 4 |
| qwen2.5_7b-instruct-q8_0 | last@0.75 | 31 | 1 | 1 | 0 | 2 | 23 | 4 |
| qwen2.5_7b-instruct-q8_0 | last@0.5 | 34 | 1 | 1 | 1 | 1 | 27 | 3 |
| qwen2.5_7b-instruct-q8_0 | last@0.25 | 78 | 1 | 2 | 0 | 1 | 68 | 6 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.75 | 24 | 1 | 2 | 0 | 0 | 20 | 1 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.5 | 46 | 1 | 3 | 0 | 1 | 39 | 2 |
| qwen2.5_7b-instruct-q8_0 | llmlingua2@0.25 | 116 | 1 | 3 | 0 | 1 | 106 | 5 |
| qwen2.5_7b-instruct-q8_0 | no_desc | 100 | 3 | 3 | 0 | 0 | 91 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.95 | 45 | 2 | 3 | 0 | 0 | 37 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.9 | 45 | 2 | 3 | 0 | 0 | 37 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.8 | 45 | 2 | 3 | 0 | 0 | 37 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.7 | 45 | 2 | 3 | 0 | 0 | 37 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc@0.5 | 64 | 2 | 2 | 0 | 0 | 56 | 4 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.95 | 34 | 2 | 3 | 0 | 0 | 27 | 2 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.9 | 34 | 2 | 3 | 0 | 0 | 27 | 2 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.8 | 35 | 2 | 3 | 0 | 0 | 29 | 1 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.7 | 35 | 2 | 3 | 0 | 0 | 29 | 1 |
| qwen2.5_7b-instruct-q8_0 | vgc_text@0.5 | 54 | 2 | 2 | 0 | 0 | 48 | 2 |
| qwen2.5_7b-instruct-q8_0 | drop_description | 26 | 2 | 1 | 0 | 0 | 21 | 2 |
| qwen2.5_7b-instruct-q8_0 | drop_param_description | 102 | 1 | 1 | 0 | 2 | 97 | 1 |
| qwen2.5_7b-instruct-q8_0 | drop_optional_property | 81 | 1 | 2 | 0 | 4 | 71 | 3 |
| qwen2.5_7b-instruct-q8_0 | drop_enum | 46 | 1 | 2 | 0 | 1 | 38 | 4 |
| qwen2.5_7b-instruct-q8_0 | drop_default | 32 | 1 | 2 | 0 | 1 | 26 | 2 |
| qwen2.5_7b-instruct-q8_0 | easytool | 51 | 1 | 2 | 0 | 2 | 43 | 3 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.5 | 129 | 2 | 2 | 0 | 3 | 119 | 3 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.8 | 104 | 3 | 3 | 0 | 3 | 91 | 4 |
| qwen2.5_7b-instruct-q8_0 | inverse@0.95 | 91 | 2 | 3 | 0 | 3 | 78 | 5 |
| qwen2.5_7b-instruct-q8_0 | opaque_none | 600 | 595 | 0 | 0 | 0 | 0 | 5 |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_none | 600 | 594 | 0 | 0 | 0 | 0 | 6 |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.5 | 600 | 574 | 0 | 0 | 0 | 0 | 26 |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.8 | 600 | 580 | 0 | 0 | 0 | 0 | 20 |
| qwen2.5_7b-instruct-q8_0 | opaque_scrub_vgc@0.95 | 600 | 586 | 0 | 0 | 0 | 0 | 14 |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.5 | 600 | 572 | 0 | 0 | 0 | 0 | 28 |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.8 | 600 | 580 | 0 | 0 | 0 | 0 | 20 |
| qwen2.5_7b-instruct-q8_0 | opaque_vgc@0.95 | 600 | 587 | 0 | 0 | 0 | 0 | 13 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s0 | 106 | 2 | 3 | 0 | 1 | 93 | 7 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s1 | 107 | 2 | 4 | 1 | 0 | 92 | 8 |
| qwen2.5_7b-instruct-q8_0 | random@0.5_s2 | 102 | 2 | 4 | 0 | 2 | 89 | 5 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s0 | 79 | 1 | 3 | 0 | 1 | 68 | 6 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s1 | 79 | 1 | 4 | 0 | 2 | 64 | 8 |
| qwen2.5_7b-instruct-q8_0 | random@0.8_s2 | 74 | 4 | 3 | 0 | 1 | 62 | 4 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s0 | 71 | 1 | 3 | 0 | 1 | 61 | 5 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s1 | 75 | 1 | 4 | 0 | 0 | 64 | 6 |
| qwen2.5_7b-instruct-q8_0 | random@0.95_s2 | 61 | 1 | 3 | 0 | 2 | 51 | 4 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.25 | 81 | 2 | 4 | 0 | 0 | 68 | 7 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.5 | 58 | 1 | 2 | 0 | 2 | 51 | 2 |
| qwen2.5_7b-instruct-q8_0 | selective_context@0.75 | 38 | 2 | 2 | 0 | 0 | 32 | 2 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.5 | 64 | 2 | 2 | 0 | 0 | 56 | 4 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.8 | 55 | 2 | 3 | 0 | 0 | 46 | 4 |
| qwen2.5_7b-instruct-q8_0 | vgc_j70b@0.95 | 40 | 1 | 3 | 0 | 1 | 32 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.5 | 59 | 2 | 2 | 0 | 0 | 49 | 6 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.7 | 46 | 3 | 3 | 0 | 0 | 37 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.8 | 47 | 2 | 3 | 0 | 0 | 39 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.9 | 43 | 1 | 3 | 0 | 0 | 36 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_k3@0.95 | 46 | 1 | 3 | 0 | 1 | 38 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_keepstruct@0.5 | 53 | 2 | 2 | 0 | 0 | 46 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_keepstruct@0.8 | 34 | 1 | 3 | 0 | 0 | 29 | 1 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_a | 33 | 1 | 2 | 0 | 0 | 28 | 2 |
| qwen2.5_7b-instruct-q8_0 | vgc_kind_b | 33 | 1 | 3 | 0 | 0 | 27 | 2 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.5 | 52 | 2 | 3 | 0 | 0 | 44 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.8 | 48 | 2 | 3 | 0 | 0 | 40 | 3 |
| qwen2.5_7b-instruct-q8_0 | vgc_text_j70b@0.95 | 30 | 1 | 3 | 0 | 1 | 24 | 1 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.5 | 80 | 2 | 3 | 0 | 0 | 68 | 7 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.8 | 59 | 1 | 1 | 0 | 0 | 52 | 5 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc@0.95 | 57 | 2 | 2 | 0 | 2 | 46 | 5 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.5 | 54 | 2 | 3 | 0 | 0 | 47 | 2 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.8 | 37 | 1 | 1 | 0 | 0 | 34 | 1 |
| qwen2.5_7b-instruct-q8_0 | xfer_vgc_text@0.95 | 35 | 2 | 2 | 0 | 2 | 27 | 2 |
