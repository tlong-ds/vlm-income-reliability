# E1 report

Protocol/git: `657eea1-dirty`. Variant `audited` unless noted. Gap = target − L4 (source = test households only). CI: 95% household cluster bootstrap; `n` = resamples where the statistic is defined. Wide CIs are not evidence of no difference; risk rising at a fixed threshold is not evidence of worse ranking.

## Groups

| Run | Variant | Group | Households | Images | Correct | Wrong |
|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | all | L4 | 48 | 678 | 579 | 99 |
| siglip2_b16__dollarstreet__en3 | all | L1 | 38 | 415 | 234 | 181 |
| siglip2_b16__dollarstreet__en3 | all | L2 | 99 | 1214 | 887 | 327 |
| siglip2_b16__dollarstreet__en3 | all | L3 | 114 | 1498 | 1218 | 280 |
| siglip2_b16__dollarstreet__en3 | all | dev | 49 | 673 | 580 | 93 |
| siglip2_b16__dollarstreet__en3 | all | calib | 48 | 693 | 589 | 104 |
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 668 | 574 | 94 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 412 | 234 | 178 |
| siglip2_b16__dollarstreet__en3 | audited | L2 | 99 | 1200 | 878 | 322 |
| siglip2_b16__dollarstreet__en3 | audited | L3 | 114 | 1471 | 1202 | 269 |
| siglip2_b16__dollarstreet__en3 | audited | dev | 49 | 667 | 575 | 92 |
| siglip2_b16__dollarstreet__en3 | audited | calib | 48 | 682 | 583 | 99 |
| clip_l14__dollarstreet__en3 | all | L4 | 48 | 678 | 605 | 73 |
| clip_l14__dollarstreet__en3 | all | L1 | 38 | 415 | 241 | 174 |
| clip_l14__dollarstreet__en3 | all | L2 | 99 | 1214 | 898 | 316 |
| clip_l14__dollarstreet__en3 | all | L3 | 114 | 1498 | 1230 | 268 |
| clip_l14__dollarstreet__en3 | all | dev | 49 | 673 | 603 | 70 |
| clip_l14__dollarstreet__en3 | all | calib | 48 | 693 | 615 | 78 |
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 668 | 599 | 69 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 412 | 240 | 172 |
| clip_l14__dollarstreet__en3 | audited | L2 | 99 | 1200 | 889 | 311 |
| clip_l14__dollarstreet__en3 | audited | L3 | 114 | 1471 | 1213 | 258 |
| clip_l14__dollarstreet__en3 | audited | dev | 49 | 667 | 601 | 66 |
| clip_l14__dollarstreet__en3 | audited | calib | 48 | 682 | 610 | 72 |

## RQ1 · AUROC_f gap (pooled, both variants)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | msp | auroc_f | 0.785 | 0.893 | -0.108 | -0.153 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | entropy | auroc_f | 0.772 | 0.903 | -0.131 | -0.179 … -0.077 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | margin | auroc_f | 0.787 | 0.874 | -0.087 | -0.132 … -0.037 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | agreement | auroc_f | 0.563 | 0.564 | -0.002 | -0.049 … +0.043 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L1 | pid | auroc_f | 0.744 | 0.840 | -0.096 | -0.154 … -0.032 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | msp | auroc_f | 0.816 | 0.893 | -0.077 | -0.116 … -0.037 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | entropy | auroc_f | 0.813 | 0.903 | -0.090 | -0.127 … -0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | margin | auroc_f | 0.798 | 0.874 | -0.076 | -0.118 … -0.034 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | agreement | auroc_f | 0.574 | 0.564 | +0.009 | -0.033 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L2 | pid | auroc_f | 0.760 | 0.840 | -0.079 | -0.119 … -0.037 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | msp | auroc_f | 0.876 | 0.893 | -0.017 | -0.052 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | entropy | auroc_f | 0.866 | 0.903 | -0.037 | -0.071 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | margin | auroc_f | 0.864 | 0.874 | -0.010 | -0.046 … +0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | agreement | auroc_f | 0.584 | 0.564 | +0.019 | -0.024 … +0.060 | 2000 |
| siglip2_b16__dollarstreet__en3 | all | pooled | L3 | pid | auroc_f | 0.796 | 0.840 | -0.044 | -0.083 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.783 | 0.906 | -0.122 | -0.165 … -0.075 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.770 | 0.915 | -0.145 | -0.190 … -0.094 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.786 | 0.885 | -0.100 | -0.143 … -0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.564 | 0.570 | -0.006 | -0.055 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.743 | 0.849 | -0.106 | -0.159 … -0.044 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.818 | 0.906 | -0.087 | -0.126 … -0.050 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.815 | 0.915 | -0.100 | -0.137 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.801 | 0.885 | -0.084 | -0.127 … -0.042 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.574 | 0.570 | +0.004 | -0.041 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.762 | 0.849 | -0.087 | -0.128 … -0.045 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.880 | 0.906 | -0.026 | -0.059 … +0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.871 | 0.915 | -0.044 | -0.076 … -0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.868 | 0.885 | -0.017 | -0.053 … +0.017 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.581 | 0.570 | +0.010 | -0.034 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.804 | 0.849 | -0.045 | -0.084 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | msp | auroc_f | 0.817 | 0.927 | -0.110 | -0.157 … -0.067 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | entropy | auroc_f | 0.819 | 0.912 | -0.093 | -0.140 … -0.050 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | margin | auroc_f | 0.803 | 0.927 | -0.125 | -0.170 … -0.080 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | agreement | auroc_f | 0.576 | 0.628 | -0.052 | -0.119 … +0.013 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L1 | pid | auroc_f | 0.767 | 0.829 | -0.062 | -0.120 … -0.007 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | msp | auroc_f | 0.805 | 0.927 | -0.121 | -0.157 … -0.090 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | entropy | auroc_f | 0.807 | 0.912 | -0.105 | -0.143 … -0.070 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | margin | auroc_f | 0.790 | 0.927 | -0.137 | -0.172 … -0.106 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | agreement | auroc_f | 0.563 | 0.628 | -0.065 | -0.124 … -0.012 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L2 | pid | auroc_f | 0.721 | 0.829 | -0.107 | -0.154 … -0.063 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | msp | auroc_f | 0.880 | 0.927 | -0.047 | -0.074 … -0.021 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | entropy | auroc_f | 0.873 | 0.912 | -0.039 | -0.069 … -0.010 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | margin | auroc_f | 0.867 | 0.927 | -0.060 | -0.086 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | agreement | auroc_f | 0.594 | 0.628 | -0.034 | -0.095 … +0.022 | 2000 |
| clip_l14__dollarstreet__en3 | all | pooled | L3 | pid | auroc_f | 0.785 | 0.829 | -0.043 | -0.088 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.818 | 0.934 | -0.116 | -0.165 … -0.072 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.820 | 0.919 | -0.099 | -0.147 … -0.056 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.805 | 0.935 | -0.130 | -0.179 … -0.085 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.576 | 0.636 | -0.060 | -0.134 … +0.009 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.764 | 0.833 | -0.070 | -0.129 … -0.012 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.807 | 0.934 | -0.128 | -0.164 … -0.098 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.808 | 0.919 | -0.111 | -0.148 … -0.079 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.791 | 0.935 | -0.143 | -0.180 … -0.113 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.563 | 0.636 | -0.073 | -0.140 … -0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.711 | 0.833 | -0.122 | -0.168 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.886 | 0.934 | -0.049 | -0.075 … -0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.879 | 0.919 | -0.040 | -0.068 … -0.014 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.873 | 0.935 | -0.061 | -0.089 … -0.036 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.597 | 0.636 | -0.039 | -0.108 … +0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.790 | 0.833 | -0.043 | -0.085 … -0.001 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.495 | 0.802 | -0.307 | -0.357 … -0.256 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.216 | 0.054 | +0.162 | +0.105 … +0.216 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.228 | 0.499 | -0.270 | -0.325 … -0.217 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.064 | 0.003 | +0.061 | +0.019 … +0.106 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.012 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.429 | 0.141 | +0.289 | +0.237 … +0.338 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.466 | 0.789 | -0.323 | -0.376 … -0.268 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.219 | 0.040 | +0.179 | +0.119 … +0.237 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.218 | 0.504 | -0.286 | -0.340 … -0.233 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.067 | 0.003 | +0.064 | +0.020 … +0.111 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.432 | 0.141 | +0.291 | +0.238 … +0.341 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.578 | 0.814 | -0.237 | -0.286 … -0.184 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.256 | 0.066 | +0.190 | +0.133 … +0.246 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.240 | 0.501 | -0.261 | -0.315 … -0.209 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.101 | 0.003 | +0.098 | +0.042 … +0.159 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.012 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.429 | 0.141 | +0.289 | +0.237 … +0.337 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.432 | 0.141 | +0.291 | +0.238 … +0.341 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.439 | 0.790 | -0.351 | -0.407 … -0.293 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.215 | 0.070 | +0.145 | +0.081 … +0.204 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.204 | 0.469 | -0.265 | -0.317 … -0.211 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.095 | 0.010 | +0.086 | +0.029 … +0.152 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.993 | 0.999 | -0.006 | -0.015 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.428 | 0.141 | +0.287 | +0.234 … +0.337 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.625 | 0.802 | -0.177 | -0.217 … -0.138 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.104 | 0.054 | +0.050 | +0.020 … +0.080 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.274 | 0.499 | -0.224 | -0.269 … -0.180 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.033 | 0.003 | +0.030 | +0.010 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.997 | 1.000 | -0.003 | -0.007 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.266 | 0.141 | +0.125 | +0.092 … +0.161 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.602 | 0.789 | -0.187 | -0.229 … -0.145 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.104 | 0.040 | +0.064 | +0.041 … +0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.277 | 0.504 | -0.228 | -0.272 … -0.183 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.033 | 0.003 | +0.030 | +0.009 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.266 | 0.141 | +0.126 | +0.091 … +0.162 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.662 | 0.814 | -0.152 | -0.190 … -0.115 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.128 | 0.066 | +0.062 | +0.030 … +0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.296 | 0.501 | -0.206 | -0.245 … -0.163 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.042 | 0.003 | +0.039 | +0.017 … +0.064 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.995 | 1.000 | -0.005 | -0.009 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.267 | 0.141 | +0.126 | +0.093 … +0.162 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.267 | 0.141 | +0.127 | +0.093 … +0.163 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.573 | 0.790 | -0.218 | -0.264 … -0.171 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.070 | +0.061 | +0.033 … +0.090 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.258 | 0.469 | -0.211 | -0.257 … -0.165 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.032 | 0.010 | +0.023 | +0.001 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.999 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.268 | 0.141 | +0.127 | +0.093 … +0.164 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.710 | 0.802 | -0.092 | -0.126 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.059 | 0.054 | +0.005 | -0.019 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.374 | 0.499 | -0.125 | -0.168 … -0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.005 | 0.003 | +0.002 | -0.007 … +0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.183 | 0.141 | +0.042 | +0.012 … +0.072 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.705 | 0.789 | -0.084 | -0.119 … -0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.062 | 0.040 | +0.022 | +0.002 … +0.042 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.374 | 0.504 | -0.131 | -0.174 … -0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.005 | 0.003 | +0.002 | -0.006 … +0.011 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.183 | 0.141 | +0.042 | +0.012 … +0.072 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.738 | 0.814 | -0.077 | -0.110 … -0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.073 | 0.066 | +0.007 | -0.019 … +0.034 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.382 | 0.501 | -0.119 | -0.162 … -0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.012 | 0.003 | +0.009 | -0.001 … +0.020 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.182 | 0.141 | +0.042 | +0.011 … +0.071 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.183 | 0.141 | +0.042 | +0.012 … +0.072 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.731 | 0.790 | -0.059 | -0.098 … -0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.099 | 0.070 | +0.029 | +0.004 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.360 | 0.469 | -0.109 | -0.153 … -0.061 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.011 | 0.010 | +0.002 | -0.012 … +0.015 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.999 | -0.005 | -0.009 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.183 | 0.141 | +0.042 | +0.012 … +0.073 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.568 | 0.798 | -0.230 | -0.285 … -0.174 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.226 | 0.017 | +0.210 | +0.157 … +0.261 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.223 | 0.507 | -0.284 | -0.336 … -0.230 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.022 | 0.000 | +0.022 | +0.000 … +0.054 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.981 | 0.993 | -0.012 | -0.026 … +0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.411 | 0.098 | +0.313 | +0.262 … +0.361 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.519 | 0.784 | -0.265 | -0.328 … -0.204 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.192 | 0.019 | +0.173 | +0.124 … +0.224 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.223 | 0.504 | -0.281 | -0.330 … -0.229 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.022 | 0.000 | +0.022 | +0.000 … +0.054 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.966 | 0.993 | -0.026 | -0.052 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.407 | 0.098 | +0.309 | +0.258 … +0.360 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.607 | 0.802 | -0.196 | -0.251 … -0.140 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.244 | 0.022 | +0.222 | +0.172 … +0.271 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.209 | 0.503 | -0.294 | -0.342 … -0.243 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.012 | 0.000 | +0.012 | +0.000 … +0.036 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.998 | 0.999 | -0.001 | -0.007 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.416 | 0.102 | +0.314 | +0.263 … +0.363 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.007 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.418 | 0.103 | +0.315 | +0.263 … +0.364 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.597 | 0.790 | -0.193 | -0.248 … -0.137 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.272 | 0.055 | +0.217 | +0.161 … +0.274 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.279 | 0.469 | -0.189 | -0.246 … -0.129 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.122 | 0.006 | +0.115 | +0.057 … +0.173 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.016 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.418 | 0.103 | +0.315 | +0.262 … +0.363 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.637 | 0.798 | -0.161 | -0.203 … -0.122 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.126 | 0.017 | +0.109 | +0.083 … +0.136 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.507 | -0.273 | -0.315 … -0.231 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.021 | 0.000 | +0.021 | +0.007 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.991 | 0.993 | -0.002 | -0.010 … +0.006 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.098 | +0.157 | +0.120 … +0.193 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.605 | 0.784 | -0.179 | -0.223 … -0.140 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.110 | 0.019 | +0.091 | +0.067 … +0.118 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.232 | 0.504 | -0.273 | -0.314 … -0.231 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.022 | 0.000 | +0.022 | +0.007 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.989 | 0.993 | -0.003 | -0.012 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.254 | 0.098 | +0.156 | +0.119 … +0.192 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.673 | 0.802 | -0.129 | -0.168 … -0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.142 | 0.022 | +0.120 | +0.093 … +0.149 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.235 | 0.503 | -0.268 | -0.313 … -0.222 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.014 | 0.000 | +0.014 | +0.003 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.999 | -0.001 | -0.005 … +0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.259 | 0.102 | +0.157 | +0.121 … +0.193 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.259 | 0.103 | +0.156 | +0.120 … +0.192 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.649 | 0.790 | -0.141 | -0.187 … -0.097 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.167 | 0.055 | +0.112 | +0.080 … +0.145 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.279 | 0.469 | -0.189 | -0.234 … -0.143 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.084 | 0.006 | +0.077 | +0.048 … +0.109 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.013 … -0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.259 | 0.103 | +0.156 | +0.120 … +0.192 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.709 | 0.798 | -0.089 | -0.127 … -0.053 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.051 | 0.017 | +0.034 | +0.017 … +0.051 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.341 | 0.507 | -0.166 | -0.208 … -0.122 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.993 | 0.993 | +0.000 | -0.008 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.171 | 0.098 | +0.073 | +0.042 … +0.104 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.689 | 0.784 | -0.096 | -0.135 … -0.058 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.047 | 0.019 | +0.028 | +0.012 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.332 | 0.504 | -0.172 | -0.213 … -0.130 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 0.993 | +0.001 | -0.007 … +0.011 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.172 | 0.098 | +0.074 | +0.044 … +0.103 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.724 | 0.802 | -0.078 | -0.115 … -0.043 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.064 | 0.022 | +0.041 | +0.021 … +0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.335 | 0.503 | -0.168 | -0.212 … -0.122 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.999 | +0.000 | -0.003 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.175 | 0.102 | +0.073 | +0.042 … +0.104 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.176 | 0.103 | +0.072 | +0.041 … +0.102 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.704 | 0.790 | -0.087 | -0.128 … -0.044 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.098 | 0.055 | +0.043 | +0.015 … +0.070 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.363 | 0.469 | -0.106 | -0.147 … -0.060 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.021 | 0.006 | +0.014 | -0.000 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.174 | 0.103 | +0.071 | +0.041 … +0.102 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.783 | 0.901 | -0.117 | -0.161 … -0.070 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.703 | 0.840 | -0.137 | -0.245 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.770 | 0.910 | -0.141 | -0.187 … -0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.708 | 0.856 | -0.148 | -0.244 … -0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.786 | 0.880 | -0.094 | -0.138 … -0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.691 | 0.805 | -0.114 | -0.228 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.564 | 0.570 | -0.005 | -0.054 … +0.042 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.549 | 0.572 | -0.023 | -0.128 … +0.076 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.743 | 0.842 | -0.098 | -0.152 … -0.037 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.631 | 0.784 | -0.153 | -0.278 … -0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.818 | 0.906 | -0.088 | -0.126 … -0.050 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.810 | 0.828 | -0.018 | -0.074 … +0.043 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.814 | 0.915 | -0.100 | -0.137 … -0.067 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.815 | 0.835 | -0.020 | -0.076 … +0.038 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.801 | 0.885 | -0.085 | -0.127 … -0.043 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.789 | 0.802 | -0.012 | -0.070 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.574 | 0.570 | +0.004 | -0.041 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.594 | 0.556 | +0.037 | -0.034 … +0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.761 | 0.849 | -0.088 | -0.129 … -0.046 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.738 | 0.777 | -0.040 | -0.104 … +0.030 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.880 | 0.906 | -0.026 | -0.059 … +0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.846 | 0.831 | +0.015 | -0.035 … +0.071 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.871 | 0.915 | -0.044 | -0.076 … -0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.829 | 0.838 | -0.009 | -0.063 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.868 | 0.885 | -0.018 | -0.053 … +0.017 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.831 | 0.804 | +0.028 | -0.025 … +0.085 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.581 | 0.570 | +0.010 | -0.034 … +0.054 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.578 | 0.555 | +0.023 | -0.031 … +0.079 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.803 | 0.849 | -0.046 | -0.084 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.734 | 0.780 | -0.046 | -0.113 … +0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.818 | 0.931 | -0.113 | -0.162 … -0.068 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.734 | 0.908 | -0.174 | -0.290 … -0.083 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.820 | 0.915 | -0.095 | -0.143 … -0.052 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.754 | 0.890 | -0.137 | -0.239 … -0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.805 | 0.932 | -0.127 | -0.176 … -0.081 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.699 | 0.913 | -0.214 | -0.333 … -0.119 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.576 | 0.635 | -0.059 | -0.133 … +0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.550 | 0.605 | -0.054 | -0.155 … +0.030 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.764 | 0.827 | -0.064 | -0.123 … -0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.659 | 0.774 | -0.114 | -0.215 … -0.006 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.806 | 0.934 | -0.128 | -0.164 … -0.098 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.772 | 0.892 | -0.120 | -0.178 … -0.068 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.808 | 0.919 | -0.111 | -0.148 … -0.079 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.774 | 0.879 | -0.105 | -0.165 … -0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.791 | 0.935 | -0.144 | -0.180 … -0.113 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.756 | 0.896 | -0.140 | -0.197 … -0.084 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.563 | 0.636 | -0.073 | -0.140 … -0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.543 | 0.605 | -0.061 | -0.129 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.712 | 0.833 | -0.122 | -0.168 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.626 | 0.782 | -0.156 | -0.225 … -0.082 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.885 | 0.934 | -0.049 | -0.076 … -0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.859 | 0.887 | -0.028 | -0.071 … +0.017 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.879 | 0.919 | -0.040 | -0.068 … -0.014 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.855 | 0.873 | -0.018 | -0.067 … +0.032 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.873 | 0.935 | -0.061 | -0.089 … -0.036 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.843 | 0.892 | -0.049 | -0.092 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.597 | 0.636 | -0.039 | -0.108 … +0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.603 | 0.606 | -0.003 | -0.073 … +0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.789 | 0.833 | -0.044 | -0.086 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.754 | 0.767 | -0.013 | -0.078 … +0.056 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
