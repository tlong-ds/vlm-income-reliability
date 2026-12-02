# E1 report

Protocol/git: `657eea1-dirty`. Variant `audited` unless noted. Gap = target − L4 (source = test households only). CI: 95% household cluster bootstrap; `n` = resamples where the statistic is defined. Wide CIs are not evidence of no difference; risk rising at a fixed threshold is not evidence of worse ranking.

## Groups

| Run | Variant | Group | Households | Images | Correct | Wrong |
|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | all | L4 | 48 | 678 | 624 | 54 |
| siglip2_b16__dollarstreet__en3 | all | L1 | 38 | 415 | 230 | 185 |
| siglip2_b16__dollarstreet__en3 | all | L2 | 99 | 1214 | 900 | 314 |
| siglip2_b16__dollarstreet__en3 | all | L3 | 114 | 1498 | 1295 | 203 |
| siglip2_b16__dollarstreet__en3 | all | dev | 49 | 673 | 625 | 48 |
| siglip2_b16__dollarstreet__en3 | all | calib | 48 | 693 | 639 | 54 |
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 668 | 619 | 49 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 412 | 230 | 182 |
| siglip2_b16__dollarstreet__en3 | audited | L2 | 99 | 1200 | 891 | 309 |
| siglip2_b16__dollarstreet__en3 | audited | L3 | 114 | 1471 | 1279 | 192 |
| siglip2_b16__dollarstreet__en3 | audited | dev | 49 | 667 | 620 | 47 |
| siglip2_b16__dollarstreet__en3 | audited | calib | 48 | 682 | 633 | 49 |
| clip_l14__dollarstreet__en3 | all | L4 | 48 | 678 | 625 | 53 |
| clip_l14__dollarstreet__en3 | all | L1 | 38 | 415 | 236 | 179 |
| clip_l14__dollarstreet__en3 | all | L2 | 99 | 1214 | 893 | 321 |
| clip_l14__dollarstreet__en3 | all | L3 | 114 | 1498 | 1272 | 226 |
| clip_l14__dollarstreet__en3 | all | dev | 49 | 673 | 615 | 58 |
| clip_l14__dollarstreet__en3 | all | calib | 48 | 693 | 631 | 62 |
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 668 | 619 | 49 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 412 | 235 | 177 |
| clip_l14__dollarstreet__en3 | audited | L2 | 99 | 1200 | 884 | 316 |
| clip_l14__dollarstreet__en3 | audited | L3 | 114 | 1471 | 1255 | 216 |
| clip_l14__dollarstreet__en3 | audited | dev | 49 | 667 | 613 | 54 |
| clip_l14__dollarstreet__en3 | audited | calib | 48 | 682 | 626 | 56 |

## RQ1 · AUROC_f gap (pooled, both variants)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | msp | auroc_f | 0.791 | 0.915 | -0.125 | -0.173 … -0.071 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | entropy | auroc_f | 0.788 | 0.919 | -0.131 | -0.182 … -0.074 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | margin | auroc_f | 0.788 | 0.906 | -0.118 | -0.167 … -0.064 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | agreement | auroc_f | 0.562 | 0.590 | -0.028 | -0.089 … +0.027 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | pid | auroc_f | 0.760 | 0.867 | -0.107 | -0.168 … -0.040 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | msp | auroc_f | 0.829 | 0.915 | -0.086 | -0.130 … -0.046 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | entropy | auroc_f | 0.834 | 0.919 | -0.085 | -0.127 … -0.044 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | margin | auroc_f | 0.815 | 0.906 | -0.091 | -0.135 … -0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | agreement | auroc_f | 0.558 | 0.590 | -0.031 | -0.089 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | pid | auroc_f | 0.778 | 0.867 | -0.090 | -0.138 … -0.044 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | msp | auroc_f | 0.890 | 0.915 | -0.025 | -0.063 … +0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | entropy | auroc_f | 0.890 | 0.919 | -0.028 | -0.065 … +0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | margin | auroc_f | 0.880 | 0.906 | -0.026 | -0.064 … +0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | agreement | auroc_f | 0.590 | 0.590 | -0.000 | -0.060 … +0.056 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | pid | auroc_f | 0.823 | 0.867 | -0.045 | -0.094 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.789 | 0.935 | -0.146 | -0.192 … -0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.786 | 0.939 | -0.153 | -0.200 … -0.103 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.786 | 0.923 | -0.137 | -0.185 … -0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.564 | 0.602 | -0.038 | -0.104 … +0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.760 | 0.886 | -0.126 | -0.183 … -0.063 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.831 | 0.935 | -0.104 | -0.141 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.836 | 0.939 | -0.103 | -0.137 … -0.068 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.818 | 0.923 | -0.106 | -0.146 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.558 | 0.602 | -0.043 | -0.109 … +0.016 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.779 | 0.886 | -0.107 | -0.149 … -0.061 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.895 | 0.935 | -0.040 | -0.071 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.896 | 0.939 | -0.043 | -0.075 … -0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.923 | -0.039 | -0.073 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.586 | 0.602 | -0.016 | -0.083 … +0.049 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.834 | 0.886 | -0.052 | -0.095 … -0.005 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | msp | auroc_f | 0.825 | 0.940 | -0.115 | -0.161 … -0.073 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | entropy | auroc_f | 0.827 | 0.929 | -0.102 | -0.150 … -0.059 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | margin | auroc_f | 0.813 | 0.939 | -0.126 | -0.172 … -0.083 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | agreement | auroc_f | 0.581 | 0.611 | -0.030 | -0.100 … +0.035 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | pid | auroc_f | 0.780 | 0.871 | -0.091 | -0.145 … -0.041 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | msp | auroc_f | 0.825 | 0.940 | -0.114 | -0.148 … -0.085 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | entropy | auroc_f | 0.828 | 0.929 | -0.101 | -0.137 … -0.068 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | margin | auroc_f | 0.810 | 0.939 | -0.129 | -0.162 … -0.099 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | agreement | auroc_f | 0.568 | 0.611 | -0.043 | -0.105 … +0.011 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | pid | auroc_f | 0.762 | 0.871 | -0.109 | -0.152 … -0.065 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | msp | auroc_f | 0.890 | 0.940 | -0.050 | -0.078 … -0.023 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | entropy | auroc_f | 0.884 | 0.929 | -0.045 | -0.077 … -0.014 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | margin | auroc_f | 0.879 | 0.939 | -0.060 | -0.088 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | agreement | auroc_f | 0.596 | 0.611 | -0.015 | -0.081 … +0.048 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | pid | auroc_f | 0.823 | 0.871 | -0.048 | -0.090 … -0.009 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.827 | 0.949 | -0.122 | -0.169 … -0.079 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.828 | 0.938 | -0.110 | -0.157 … -0.065 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.815 | 0.947 | -0.132 | -0.179 … -0.087 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.581 | 0.621 | -0.040 | -0.110 … +0.030 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.781 | 0.874 | -0.093 | -0.148 … -0.038 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.827 | 0.949 | -0.122 | -0.155 … -0.093 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.829 | 0.938 | -0.108 | -0.143 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.169 … -0.106 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.568 | 0.621 | -0.053 | -0.117 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.763 | 0.874 | -0.111 | -0.155 … -0.069 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.896 | 0.949 | -0.053 | -0.078 … -0.029 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.891 | 0.938 | -0.047 | -0.076 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.088 … -0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.600 | 0.621 | -0.021 | -0.092 … +0.044 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.830 | 0.874 | -0.044 | -0.084 … -0.005 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.420 | 0.792 | -0.372 | -0.424 … -0.321 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.185 | 0.011 | +0.174 | +0.114 … +0.231 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.177 | 0.491 | -0.314 | -0.370 … -0.259 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.027 | 0.000 | +0.027 | +0.000 … +0.066 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.976 | 0.999 | -0.023 | -0.038 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.433 | 0.073 | +0.359 | +0.310 … +0.407 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.415 | 0.790 | -0.375 | -0.425 … -0.325 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.175 | 0.011 | +0.164 | +0.107 … +0.220 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.172 | 0.496 | -0.323 | -0.380 … -0.269 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.000 … +0.068 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.956 | 0.999 | -0.042 | -0.062 … -0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.426 | 0.073 | +0.353 | +0.302 … +0.403 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.468 | 0.810 | -0.341 | -0.394 … -0.289 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.207 | 0.015 | +0.192 | +0.135 … +0.248 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.199 | 0.485 | -0.286 | -0.342 … -0.231 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.049 | 0.000 | +0.049 | +0.011 … +0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.012 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.439 | 0.073 | +0.366 | +0.317 … +0.412 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.442 | 0.073 | +0.368 | +0.319 … +0.416 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.374 | 0.769 | -0.396 | -0.454 … -0.334 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.175 | 0.019 | +0.156 | +0.094 … +0.215 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.172 | 0.494 | -0.322 | -0.376 … -0.266 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.070 | 0.000 | +0.070 | +0.014 … +0.139 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.993 | 0.999 | -0.006 | -0.015 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.438 | 0.073 | +0.364 | +0.315 … +0.413 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.544 | 0.792 | -0.248 | -0.291 … -0.202 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.069 | 0.011 | +0.058 | +0.035 … +0.084 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.491 | -0.257 | -0.306 … -0.208 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.983 | 0.999 | -0.015 | -0.022 … -0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.250 | 0.073 | +0.177 | +0.143 … +0.211 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.539 | 0.790 | -0.251 | -0.296 … -0.205 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.065 | 0.011 | +0.054 | +0.032 … +0.077 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.236 | 0.496 | -0.260 | -0.308 … -0.211 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.977 | 0.999 | -0.022 | -0.030 … -0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.245 | 0.073 | +0.171 | +0.138 … +0.206 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.575 | 0.810 | -0.235 | -0.277 … -0.192 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.084 | 0.015 | +0.069 | +0.045 … +0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.238 | 0.485 | -0.247 | -0.293 … -0.200 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.010 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.008 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.257 | 0.073 | +0.184 | +0.150 … +0.219 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.256 | 0.073 | +0.183 | +0.150 … +0.218 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.530 | 0.769 | -0.239 | -0.287 … -0.191 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.099 | 0.019 | +0.080 | +0.053 … +0.106 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.244 | 0.494 | -0.250 | -0.301 … -0.200 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.020 | 0.000 | +0.020 | +0.004 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.999 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.257 | 0.073 | +0.184 | +0.151 … +0.219 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.685 | 0.792 | -0.107 | -0.146 … -0.065 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.023 | 0.011 | +0.011 | -0.001 … +0.025 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.358 | 0.491 | -0.133 | -0.182 … -0.084 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.998 | 0.999 | -0.001 | -0.004 … +0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.129 | 0.073 | +0.056 | +0.029 … +0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.683 | 0.790 | -0.108 | -0.150 … -0.066 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.020 | 0.011 | +0.009 | -0.004 … +0.021 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.360 | 0.496 | -0.136 | -0.184 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 0.999 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.127 | 0.073 | +0.054 | +0.028 … +0.080 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.707 | 0.810 | -0.103 | -0.142 … -0.064 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.030 | 0.015 | +0.015 | +0.001 … +0.030 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.357 | 0.485 | -0.128 | -0.175 … -0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.006 | 0.000 | +0.006 | +0.000 … +0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.130 | 0.073 | +0.057 | +0.030 … +0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.131 | 0.073 | +0.057 | +0.031 … +0.083 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.689 | 0.769 | -0.081 | -0.123 … -0.033 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.047 | 0.019 | +0.028 | +0.010 … +0.046 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.364 | 0.494 | -0.130 | -0.180 … -0.077 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.002 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.999 | -0.005 | -0.009 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.131 | 0.073 | +0.057 | +0.031 … +0.083 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.442 | 0.792 | -0.350 | -0.407 … -0.288 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.148 | 0.008 | +0.141 | +0.093 … +0.187 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.165 | 0.496 | -0.330 | -0.383 … -0.273 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.954 | 0.991 | -0.037 | -0.058 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.417 | 0.071 | +0.346 | +0.296 … +0.396 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.425 | 0.781 | -0.357 | -0.413 … -0.294 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.149 | 0.006 | +0.143 | +0.094 … +0.191 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.165 | 0.493 | -0.327 | -0.380 … -0.270 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.978 | 0.996 | -0.017 | -0.039 … -0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.427 | 0.072 | +0.355 | +0.305 … +0.402 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.507 | 0.790 | -0.283 | -0.339 … -0.225 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.196 | 0.008 | +0.189 | +0.133 … +0.244 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.194 | 0.518 | -0.324 | -0.370 … -0.271 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.998 | 0.999 | -0.001 | -0.007 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.428 | 0.072 | +0.356 | +0.307 … +0.404 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.007 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.431 | 0.073 | +0.357 | +0.308 … +0.406 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.490 | 0.778 | -0.288 | -0.353 … -0.224 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.203 | 0.025 | +0.178 | +0.121 … +0.234 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.240 | 0.481 | -0.240 | -0.293 … -0.181 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.081 | 0.003 | +0.078 | +0.034 … +0.125 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.990 | 1.000 | -0.010 | -0.020 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.426 | 0.073 | +0.353 | +0.303 … +0.403 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.536 | 0.792 | -0.256 | -0.295 … -0.219 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.073 | 0.008 | +0.066 | +0.045 … +0.089 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.176 | 0.496 | -0.320 | -0.373 … -0.265 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.000 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.978 | 0.991 | -0.014 | -0.025 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.071 | +0.184 | +0.149 … +0.219 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.516 | 0.781 | -0.266 | -0.307 … -0.226 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.068 | 0.006 | +0.062 | +0.040 … +0.086 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.178 | 0.493 | -0.314 | -0.365 … -0.259 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.019 | 0.000 | +0.019 | +0.004 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.991 | 0.996 | -0.005 | -0.011 … +0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.259 | 0.072 | +0.187 | +0.153 … +0.222 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.568 | 0.790 | -0.223 | -0.264 … -0.184 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.090 | 0.008 | +0.082 | +0.060 … +0.106 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.200 | 0.518 | -0.318 | -0.363 … -0.272 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.999 | -0.000 | -0.004 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.264 | 0.072 | +0.192 | +0.157 … +0.227 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.263 | 0.073 | +0.190 | +0.156 … +0.225 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.599 | 0.778 | -0.179 | -0.225 … -0.132 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.025 | +0.106 | +0.076 … +0.136 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.242 | 0.481 | -0.238 | -0.288 … -0.189 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.065 | 0.003 | +0.062 | +0.035 … +0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.012 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.263 | 0.073 | +0.190 | +0.156 … +0.225 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.661 | 0.792 | -0.130 | -0.166 … -0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.022 | 0.008 | +0.014 | +0.003 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.286 | 0.496 | -0.209 | -0.265 … -0.151 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.989 | 0.991 | -0.002 | -0.011 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.140 | 0.071 | +0.069 | +0.042 … +0.095 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.638 | 0.781 | -0.144 | -0.178 … -0.106 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.018 | 0.006 | +0.012 | +0.002 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.288 | 0.493 | -0.205 | -0.259 … -0.148 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.997 | 0.996 | +0.001 | -0.004 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.145 | 0.072 | +0.072 | +0.045 … +0.099 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.676 | 0.790 | -0.114 | -0.153 … -0.074 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.029 | 0.008 | +0.022 | +0.008 … +0.035 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.311 | 0.518 | -0.207 | -0.254 … -0.158 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.999 | +0.000 | -0.003 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.147 | 0.072 | +0.075 | +0.049 … +0.102 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.147 | 0.073 | +0.074 | +0.046 … +0.100 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.675 | 0.778 | -0.103 | -0.142 … -0.060 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.050 | 0.025 | +0.025 | +0.008 … +0.043 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.345 | 0.481 | -0.136 | -0.185 … -0.084 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.016 | 0.003 | +0.013 | +0.001 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.146 | 0.073 | +0.072 | +0.045 … +0.099 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.789 | 0.932 | -0.142 | -0.189 … -0.094 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.686 | 0.921 | -0.235 | -0.356 … -0.130 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.786 | 0.936 | -0.150 | -0.198 … -0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.686 | 0.932 | -0.246 | -0.365 … -0.140 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.786 | 0.920 | -0.133 | -0.183 … -0.084 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.659 | 0.893 | -0.234 | -0.362 … -0.120 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.564 | 0.601 | -0.037 | -0.103 … +0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.540 | 0.587 | -0.047 | -0.152 … +0.049 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.760 | 0.881 | -0.121 | -0.178 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.651 | 0.854 | -0.204 | -0.341 … -0.071 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.831 | 0.935 | -0.104 | -0.141 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.844 | 0.899 | -0.055 | -0.106 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.836 | 0.939 | -0.103 | -0.138 … -0.068 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.851 | 0.910 | -0.059 | -0.113 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.817 | 0.923 | -0.106 | -0.146 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.828 | 0.876 | -0.048 | -0.102 … +0.005 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.558 | 0.602 | -0.043 | -0.109 … +0.016 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.584 | 0.567 | +0.017 | -0.055 … +0.080 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.779 | 0.886 | -0.107 | -0.150 … -0.061 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.778 | 0.843 | -0.065 | -0.129 … +0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.894 | 0.935 | -0.040 | -0.072 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.880 | 0.902 | -0.022 | -0.071 … +0.025 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.896 | 0.939 | -0.043 | -0.075 … -0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.883 | 0.914 | -0.031 | -0.079 … +0.017 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.884 | 0.923 | -0.039 | -0.073 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.864 | 0.878 | -0.014 | -0.068 … +0.038 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.586 | 0.602 | -0.016 | -0.083 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.592 | 0.567 | +0.026 | -0.036 … +0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.834 | 0.886 | -0.052 | -0.095 … -0.006 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.790 | 0.846 | -0.057 | -0.124 … +0.013 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.827 | 0.947 | -0.120 | -0.167 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.796 | 0.942 | -0.146 | -0.270 … -0.055 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.828 | 0.935 | -0.107 | -0.155 … -0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.815 | 0.935 | -0.120 | -0.243 … -0.030 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.815 | 0.945 | -0.130 | -0.177 … -0.084 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.778 | 0.945 | -0.167 | -0.295 … -0.085 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.581 | 0.620 | -0.039 | -0.109 … +0.031 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.589 | 0.639 | -0.050 | -0.146 … +0.040 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.781 | 0.870 | -0.089 | -0.144 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.782 | 0.860 | -0.078 | -0.196 … +0.020 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.827 | 0.949 | -0.122 | -0.155 … -0.093 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.800 | 0.919 | -0.120 | -0.174 … -0.069 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.830 | 0.938 | -0.108 | -0.143 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.799 | 0.914 | -0.116 | -0.172 … -0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.169 … -0.106 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.791 | 0.922 | -0.131 | -0.187 … -0.078 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.568 | 0.621 | -0.053 | -0.118 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.561 | 0.633 | -0.071 | -0.150 … +0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.763 | 0.874 | -0.111 | -0.155 … -0.069 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.730 | 0.850 | -0.120 | -0.193 … -0.051 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.896 | 0.949 | -0.053 | -0.078 … -0.029 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.886 | 0.917 | -0.030 | -0.070 … +0.009 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.891 | 0.938 | -0.047 | -0.076 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.887 | 0.912 | -0.024 | -0.067 … +0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.089 … -0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.872 | 0.921 | -0.049 | -0.090 … -0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.600 | 0.621 | -0.021 | -0.092 … +0.044 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.615 | 0.637 | -0.022 | -0.109 … +0.056 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.830 | 0.874 | -0.044 | -0.084 … -0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.837 | 0.844 | -0.007 | -0.068 … +0.050 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
