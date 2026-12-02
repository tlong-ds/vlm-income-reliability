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
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 562 | 539 | 23 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 197 | 153 | 44 |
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
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 562 | 541 | 21 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 197 | 169 | 28 |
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
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.920 | 0.962 | -0.043 | -0.081 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.916 | 0.962 | -0.046 | -0.087 … -0.006 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.915 | 0.962 | -0.047 | -0.089 … -0.007 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.552 | 0.689 | -0.137 | -0.273 … -0.014 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.840 | 0.890 | -0.050 | -0.134 … +0.032 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.831 | 0.962 | -0.131 | -0.168 … -0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.836 | 0.962 | -0.126 | -0.161 … -0.092 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.818 | 0.962 | -0.145 | -0.183 … -0.107 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.558 | 0.689 | -0.131 | -0.262 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.779 | 0.890 | -0.111 | -0.167 … -0.050 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.895 | 0.962 | -0.068 | -0.100 … -0.036 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.896 | 0.962 | -0.066 | -0.098 … -0.035 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.962 | -0.078 | -0.109 … -0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.586 | 0.689 | -0.104 | -0.233 … +0.006 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.834 | 0.890 | -0.056 | -0.114 … +0.006 | 2000 |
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
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.910 | 0.948 | -0.038 | -0.102 … +0.018 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.900 | 0.941 | -0.041 | -0.109 … +0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.913 | 0.947 | -0.034 | -0.086 … +0.017 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.607 | 0.636 | -0.029 | -0.147 … +0.096 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.805 | 0.865 | -0.060 | -0.149 … +0.038 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.827 | 0.948 | -0.121 | -0.161 … -0.082 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.829 | 0.941 | -0.112 | -0.152 … -0.071 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.175 … -0.099 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.568 | 0.636 | -0.068 | -0.171 … +0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.763 | 0.865 | -0.102 | -0.160 … -0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.896 | 0.948 | -0.052 | -0.084 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.891 | 0.941 | -0.050 | -0.084 … -0.012 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.095 … -0.029 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.600 | 0.636 | -0.036 | -0.143 … +0.056 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.830 | 0.865 | -0.035 | -0.088 … +0.027 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.665 | 0.838 | -0.173 | -0.235 … -0.112 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.046 | 0.002 | +0.044 | +0.015 … +0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.330 | 0.553 | -0.223 | -0.308 … -0.140 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.016 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.219 | 0.041 | +0.178 | +0.126 … +0.229 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.660 | 0.840 | -0.180 | -0.241 … -0.116 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.046 | 0.002 | +0.044 | +0.015 … +0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.320 | 0.560 | -0.241 | -0.323 … -0.162 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.223 | 0.041 | +0.182 | +0.128 … +0.232 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.706 | 0.843 | -0.138 | -0.205 … -0.075 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.065 | 0.002 | +0.063 | +0.028 … +0.097 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.365 | 0.543 | -0.177 | -0.268 … -0.094 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.223 | 0.041 | +0.182 | +0.128 … +0.232 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.223 | 0.041 | +0.182 | +0.128 … +0.232 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.599 | 0.827 | -0.228 | -0.300 … -0.154 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.059 | 0.013 | +0.046 | +0.009 … +0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.325 | 0.552 | -0.227 | -0.306 … -0.148 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.031 | 0.000 | +0.031 | +0.000 … +0.072 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.990 | 0.998 | -0.008 | -0.024 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.215 | 0.041 | +0.174 | +0.124 … +0.223 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.544 | 0.838 | -0.294 | -0.338 … -0.252 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.069 | 0.002 | +0.067 | +0.045 … +0.092 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.553 | -0.319 | -0.371 … -0.269 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.983 | 1.000 | -0.017 | -0.023 … -0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.250 | 0.041 | +0.209 | +0.179 … +0.241 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.539 | 0.840 | -0.301 | -0.347 … -0.256 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.065 | 0.002 | +0.063 | +0.043 … +0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.236 | 0.560 | -0.325 | -0.375 … -0.274 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.977 | 1.000 | -0.023 | -0.031 … -0.015 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.245 | 0.041 | +0.204 | +0.173 … +0.236 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.575 | 0.843 | -0.268 | -0.311 … -0.226 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.084 | 0.002 | +0.082 | +0.059 … +0.107 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.238 | 0.543 | -0.304 | -0.353 … -0.256 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.010 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.008 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.257 | 0.041 | +0.216 | +0.185 … +0.249 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.256 | 0.041 | +0.216 | +0.184 … +0.248 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.530 | 0.827 | -0.297 | -0.342 … -0.251 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.099 | 0.013 | +0.086 | +0.060 … +0.113 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.244 | 0.552 | -0.307 | -0.360 … -0.256 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.020 | 0.000 | +0.020 | +0.004 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.009 … +0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.257 | 0.041 | +0.216 | +0.185 … +0.250 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.685 | 0.838 | -0.153 | -0.191 … -0.114 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.023 | 0.002 | +0.021 | +0.011 … +0.032 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.358 | 0.553 | -0.195 | -0.248 … -0.143 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.129 | 0.041 | +0.089 | +0.064 … +0.111 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.683 | 0.840 | -0.157 | -0.197 … -0.118 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.020 | 0.002 | +0.018 | +0.008 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.360 | 0.560 | -0.201 | -0.252 … -0.150 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 1.000 | -0.006 | -0.010 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.127 | 0.041 | +0.086 | +0.062 … +0.109 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.707 | 0.843 | -0.136 | -0.175 … -0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.030 | 0.002 | +0.028 | +0.016 … +0.040 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.357 | 0.543 | -0.186 | -0.236 … -0.138 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.006 | 0.000 | +0.006 | +0.000 … +0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.130 | 0.041 | +0.089 | +0.064 … +0.111 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.131 | 0.041 | +0.090 | +0.065 … +0.112 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.689 | 0.827 | -0.139 | -0.180 … -0.093 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.047 | 0.013 | +0.034 | +0.017 … +0.052 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.364 | 0.552 | -0.187 | -0.239 … -0.131 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.002 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.131 | 0.041 | +0.090 | +0.065 … +0.112 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.685 | 0.852 | -0.167 | -0.243 … -0.095 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.022 | 0.006 | +0.016 | -0.006 … +0.043 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.315 | 0.560 | -0.246 | -0.326 … -0.160 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.016 | 0.000 | +0.016 | +0.000 … +0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.995 | 0.998 | -0.003 | -0.015 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.143 | 0.037 | +0.105 | +0.056 … +0.153 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.680 | 0.845 | -0.165 | -0.239 … -0.095 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.022 | 0.004 | +0.018 | -0.004 … +0.046 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.320 | 0.557 | -0.237 | -0.319 … -0.150 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.016 | 0.000 | +0.016 | +0.000 … +0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.016 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.143 | 0.037 | +0.105 | +0.056 … +0.153 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.716 | 0.843 | -0.128 | -0.199 … -0.058 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.021 | 0.008 | +0.013 | -0.009 … +0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.365 | 0.580 | -0.215 | -0.287 … -0.142 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.995 | 0.998 | -0.003 | -0.015 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.138 | 0.036 | +0.102 | +0.054 … +0.152 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.142 | 0.037 | +0.105 | +0.056 … +0.152 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.721 | 0.829 | -0.108 | -0.170 … -0.049 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.063 | 0.015 | +0.048 | +0.010 … +0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.431 | 0.536 | -0.104 | -0.182 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.012 | 0.003 | +0.008 | -0.010 … +0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.016 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.143 | 0.037 | +0.105 | +0.056 … +0.153 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.536 | 0.852 | -0.316 | -0.356 … -0.278 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.073 | 0.006 | +0.067 | +0.046 … +0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.176 | 0.560 | -0.385 | -0.442 … -0.326 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.000 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.978 | 0.998 | -0.021 | -0.030 … -0.012 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.037 | +0.217 | +0.185 … +0.252 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.516 | 0.845 | -0.329 | -0.370 … -0.290 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.068 | 0.004 | +0.064 | +0.042 … +0.088 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.178 | 0.557 | -0.379 | -0.433 … -0.319 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.019 | 0.000 | +0.019 | +0.004 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.991 | 1.000 | -0.009 | -0.014 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.259 | 0.037 | +0.222 | +0.189 … +0.257 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.568 | 0.843 | -0.276 | -0.315 … -0.236 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.090 | 0.008 | +0.081 | +0.059 … +0.105 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.200 | 0.580 | -0.380 | -0.429 … -0.331 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.998 | +0.000 | -0.004 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.264 | 0.036 | +0.228 | +0.194 … +0.262 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.263 | 0.037 | +0.226 | +0.193 … +0.260 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.599 | 0.829 | -0.230 | -0.273 … -0.187 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.015 | +0.116 | +0.087 … +0.147 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.242 | 0.536 | -0.293 | -0.348 … -0.239 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.065 | 0.003 | +0.062 | +0.034 … +0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.012 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.263 | 0.037 | +0.226 | +0.193 … +0.260 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.661 | 0.852 | -0.191 | -0.226 … -0.155 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.022 | 0.006 | +0.015 | +0.004 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.286 | 0.560 | -0.274 | -0.336 … -0.210 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.989 | 0.998 | -0.009 | -0.016 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.140 | 0.037 | +0.103 | +0.077 … +0.128 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.638 | 0.845 | -0.208 | -0.245 … -0.171 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.018 | 0.004 | +0.014 | +0.003 … +0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.288 | 0.557 | -0.269 | -0.327 … -0.206 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.997 | 1.000 | -0.003 | -0.007 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.145 | 0.037 | +0.107 | +0.081 … +0.132 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.676 | 0.843 | -0.167 | -0.205 … -0.129 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.029 | 0.008 | +0.021 | +0.006 … +0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.311 | 0.580 | -0.269 | -0.320 … -0.218 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.998 | +0.000 | -0.003 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.147 | 0.036 | +0.111 | +0.085 … +0.136 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.147 | 0.037 | +0.110 | +0.083 … +0.134 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.675 | 0.829 | -0.154 | -0.192 … -0.114 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.050 | 0.015 | +0.035 | +0.018 … +0.052 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.345 | 0.536 | -0.191 | -0.246 … -0.133 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.016 | 0.003 | +0.012 | +0.001 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.146 | 0.037 | +0.108 | +0.082 … +0.133 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.920 | 0.962 | -0.043 | -0.083 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.893 | 0.954 | -0.061 | -0.255 … +0.069 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.916 | 0.963 | -0.047 | -0.086 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.904 | 0.952 | -0.048 | -0.234 … +0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.915 | 0.962 | -0.047 | -0.090 … -0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.916 | 0.950 | -0.033 | -0.194 … +0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.552 | 0.683 | -0.131 | -0.278 … -0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.522 | 0.670 | -0.148 | -0.389 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.840 | 0.885 | -0.044 | -0.130 … +0.040 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.862 | 0.816 | +0.046 | -0.203 … +0.288 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.831 | 0.962 | -0.132 | -0.169 … -0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.887 | 0.906 | -0.019 | -0.094 … +0.060 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.836 | 0.962 | -0.126 | -0.162 … -0.092 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.893 | 0.914 | -0.021 | -0.105 … +0.066 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.817 | 0.962 | -0.145 | -0.183 … -0.108 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.869 | 0.905 | -0.036 | -0.110 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.558 | 0.689 | -0.131 | -0.262 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.584 | 0.702 | -0.118 | -0.269 … +0.021 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.779 | 0.890 | -0.111 | -0.168 … -0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.839 | 0.839 | -0.001 | -0.126 … +0.145 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.894 | 0.962 | -0.068 | -0.100 … -0.036 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.885 | 0.911 | -0.026 | -0.100 … +0.056 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.896 | 0.962 | -0.066 | -0.098 … -0.035 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.884 | 0.919 | -0.035 | -0.116 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.884 | 0.962 | -0.078 | -0.109 … -0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.865 | 0.911 | -0.046 | -0.120 … +0.036 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.586 | 0.689 | -0.104 | -0.233 … +0.006 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.615 | 0.707 | -0.092 | -0.250 … +0.061 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.834 | 0.890 | -0.056 | -0.115 … +0.006 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.815 | 0.845 | -0.030 | -0.156 … +0.105 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.910 | 0.940 | -0.030 | -0.094 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.928 | 0.958 | -0.031 | -0.169 … +0.070 | 1988 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.900 | 0.933 | -0.034 | -0.103 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.851 | 0.933 | -0.082 | -0.228 … +0.065 | 1988 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.913 | 0.939 | -0.026 | -0.078 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.958 | 0.958 | +0.000 | -0.124 … +0.078 | 1988 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.607 | 0.616 | -0.009 | -0.134 … +0.120 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.538 | 0.704 | -0.166 | -0.429 … +0.100 | 1988 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.805 | 0.844 | -0.039 | -0.130 … +0.058 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.696 | 0.900 | -0.204 | -0.502 … +0.053 | 1988 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.827 | 0.948 | -0.121 | -0.161 … -0.083 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.786 | 0.882 | -0.096 | -0.184 … -0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.830 | 0.941 | -0.112 | -0.152 … -0.070 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.782 | 0.885 | -0.103 | -0.195 … -0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.176 … -0.099 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.787 | 0.879 | -0.091 | -0.185 … +0.013 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.568 | 0.636 | -0.068 | -0.171 … +0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.565 | 0.626 | -0.061 | -0.177 … +0.051 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.763 | 0.865 | -0.102 | -0.160 … -0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.677 | 0.772 | -0.095 | -0.204 … +0.021 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.896 | 0.948 | -0.052 | -0.085 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.881 | 0.882 | -0.001 | -0.066 … +0.079 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.891 | 0.941 | -0.050 | -0.084 … -0.012 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.884 | 0.887 | -0.003 | -0.076 … +0.081 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.095 … -0.029 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.872 | 0.880 | -0.008 | -0.076 … +0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.600 | 0.636 | -0.036 | -0.143 … +0.056 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.624 | 0.623 | +0.001 | -0.120 … +0.122 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.830 | 0.865 | -0.035 | -0.088 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.820 | 0.767 | +0.052 | -0.039 … +0.154 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
