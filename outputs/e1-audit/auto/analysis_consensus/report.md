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
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 623 | 590 | 33 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 248 | 181 | 67 |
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
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 623 | 590 | 33 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 248 | 193 | 55 |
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
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.865 | 0.948 | -0.083 | -0.134 … -0.034 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.868 | 0.949 | -0.081 | -0.130 … -0.035 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.861 | 0.943 | -0.082 | -0.138 … -0.029 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.553 | 0.629 | -0.076 | -0.170 … +0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.811 | 0.887 | -0.076 | -0.148 … -0.007 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.831 | 0.948 | -0.117 | -0.153 … -0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.836 | 0.949 | -0.113 | -0.148 … -0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.818 | 0.943 | -0.126 | -0.164 … -0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.558 | 0.629 | -0.070 | -0.159 … +0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.779 | 0.887 | -0.108 | -0.156 … -0.058 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.895 | 0.948 | -0.054 | -0.086 … -0.022 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.896 | 0.949 | -0.053 | -0.085 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.943 | -0.059 | -0.092 … -0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.586 | 0.629 | -0.043 | -0.131 … +0.039 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.834 | 0.887 | -0.053 | -0.102 … -0.002 | 2000 |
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
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.880 | 0.947 | -0.068 | -0.116 … -0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.865 | 0.939 | -0.073 | -0.126 … -0.026 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.888 | 0.947 | -0.059 | -0.103 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.603 | 0.628 | -0.026 | -0.118 … +0.066 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.781 | 0.872 | -0.092 | -0.164 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.827 | 0.947 | -0.121 | -0.157 … -0.087 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.829 | 0.939 | -0.109 | -0.147 … -0.075 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.172 … -0.102 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.568 | 0.628 | -0.060 | -0.138 … +0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.763 | 0.872 | -0.109 | -0.158 … -0.059 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.896 | 0.947 | -0.051 | -0.079 … -0.021 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.891 | 0.939 | -0.048 | -0.078 … -0.017 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.090 … -0.033 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.600 | 0.628 | -0.029 | -0.113 … +0.053 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.830 | 0.872 | -0.042 | -0.087 … +0.008 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.605 | 0.823 | -0.219 | -0.274 … -0.164 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.087 | 0.008 | +0.079 | +0.036 … +0.125 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.278 | 0.520 | -0.242 | -0.317 … -0.170 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.992 | 0.998 | -0.006 | -0.025 … +0.005 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.264 | 0.053 | +0.211 | +0.157 … +0.261 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.601 | 0.823 | -0.223 | -0.278 … -0.167 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.087 | 0.008 | +0.079 | +0.037 … +0.126 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.270 | 0.525 | -0.255 | -0.329 … -0.187 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 1.000 | 0.998 | +0.002 | +0.000 … +0.005 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.270 | 0.053 | +0.217 | +0.162 … +0.268 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.653 | 0.835 | -0.181 | -0.243 … -0.120 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.105 | 0.008 | +0.097 | +0.057 … +0.137 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.306 | 0.514 | -0.207 | -0.285 … -0.137 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.270 | 0.053 | +0.217 | +0.162 … +0.268 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.270 | 0.053 | +0.217 | +0.162 … +0.268 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.556 | 0.807 | -0.251 | -0.324 … -0.182 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.101 | 0.018 | +0.084 | +0.038 … +0.129 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.278 | 0.522 | -0.243 | -0.310 … -0.175 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.058 | 0.000 | +0.058 | +0.014 … +0.116 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.992 | 0.998 | -0.006 | -0.019 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.264 | 0.053 | +0.211 | +0.158 … +0.262 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.544 | 0.823 | -0.279 | -0.322 … -0.236 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.069 | 0.008 | +0.061 | +0.038 … +0.087 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.520 | -0.286 | -0.336 … -0.238 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.983 | 0.998 | -0.015 | -0.022 … -0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.250 | 0.053 | +0.197 | +0.165 … +0.230 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.539 | 0.823 | -0.284 | -0.329 … -0.239 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.065 | 0.008 | +0.057 | +0.036 … +0.080 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.236 | 0.525 | -0.289 | -0.337 … -0.241 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.977 | 0.998 | -0.022 | -0.030 … -0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.245 | 0.053 | +0.192 | +0.160 … +0.225 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.575 | 0.835 | -0.260 | -0.300 … -0.217 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.084 | 0.008 | +0.076 | +0.053 … +0.103 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.238 | 0.514 | -0.275 | -0.323 … -0.230 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.010 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.008 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.257 | 0.053 | +0.204 | +0.172 … +0.236 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.256 | 0.053 | +0.204 | +0.171 … +0.236 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.530 | 0.807 | -0.277 | -0.322 … -0.231 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.099 | 0.018 | +0.081 | +0.055 … +0.107 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.244 | 0.522 | -0.278 | -0.331 … -0.228 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.020 | 0.000 | +0.020 | +0.004 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.257 | 0.053 | +0.204 | +0.172 … +0.237 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.685 | 0.823 | -0.138 | -0.177 … -0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.023 | 0.008 | +0.015 | +0.002 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.358 | 0.520 | -0.162 | -0.211 … -0.113 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.998 | 0.998 | -0.000 | -0.004 … +0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.129 | 0.053 | +0.076 | +0.052 … +0.101 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.683 | 0.823 | -0.141 | -0.181 … -0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.020 | 0.008 | +0.012 | +0.000 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.360 | 0.525 | -0.165 | -0.214 … -0.117 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.127 | 0.053 | +0.074 | +0.050 … +0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.707 | 0.835 | -0.128 | -0.166 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.030 | 0.008 | +0.022 | +0.009 … +0.036 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.357 | 0.514 | -0.157 | -0.204 … -0.110 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.006 | 0.000 | +0.006 | +0.000 … +0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.130 | 0.053 | +0.077 | +0.053 … +0.101 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.131 | 0.053 | +0.078 | +0.054 … +0.102 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.689 | 0.807 | -0.119 | -0.159 … -0.072 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.047 | 0.018 | +0.029 | +0.011 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.364 | 0.522 | -0.157 | -0.210 … -0.103 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.002 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.131 | 0.053 | +0.078 | +0.054 … +0.102 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.633 | 0.827 | -0.194 | -0.255 … -0.132 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.070 | 0.008 | +0.062 | +0.030 … +0.096 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.270 | 0.528 | -0.258 | -0.321 … -0.189 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.992 | 0.997 | -0.005 | -0.018 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.220 | 0.053 | +0.166 | +0.112 … +0.223 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.629 | 0.817 | -0.188 | -0.251 … -0.126 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.071 | 0.006 | +0.065 | +0.033 … +0.099 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.270 | 0.525 | -0.255 | -0.319 … -0.185 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.013 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.223 | 0.053 | +0.170 | +0.114 … +0.228 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.669 | 0.820 | -0.151 | -0.218 … -0.086 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.066 | 0.008 | +0.058 | +0.026 … +0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.319 | 0.547 | -0.229 | -0.286 … -0.166 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.996 | 0.998 | -0.002 | -0.012 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.219 | 0.051 | +0.167 | +0.109 … +0.226 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.222 | 0.053 | +0.169 | +0.113 … +0.227 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.685 | 0.809 | -0.124 | -0.185 … -0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.118 | 0.020 | +0.098 | +0.056 … +0.143 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.371 | 0.506 | -0.135 | -0.199 … -0.065 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.043 | 0.003 | +0.040 | +0.006 … +0.082 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.988 | 1.000 | -0.012 | -0.026 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.216 | 0.053 | +0.163 | +0.107 … +0.222 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.536 | 0.827 | -0.291 | -0.330 … -0.252 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.073 | 0.008 | +0.065 | +0.045 … +0.089 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.176 | 0.528 | -0.352 | -0.405 … -0.300 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.000 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.978 | 0.997 | -0.019 | -0.029 … -0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.053 | +0.202 | +0.167 … +0.237 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.516 | 0.817 | -0.301 | -0.342 … -0.261 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.068 | 0.006 | +0.062 | +0.040 … +0.086 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.178 | 0.525 | -0.347 | -0.398 … -0.292 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.019 | 0.000 | +0.019 | +0.004 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.991 | 1.000 | -0.009 | -0.014 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.259 | 0.053 | +0.206 | +0.171 … +0.241 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.568 | 0.820 | -0.253 | -0.292 … -0.213 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.090 | 0.008 | +0.082 | +0.060 … +0.105 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.200 | 0.547 | -0.347 | -0.392 … -0.302 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.998 | -0.000 | -0.004 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.264 | 0.051 | +0.212 | +0.179 … +0.247 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.263 | 0.053 | +0.210 | +0.176 … +0.244 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.599 | 0.809 | -0.210 | -0.255 … -0.163 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.020 | +0.111 | +0.081 … +0.142 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.242 | 0.506 | -0.263 | -0.313 … -0.213 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.065 | 0.003 | +0.062 | +0.035 … +0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.012 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.263 | 0.053 | +0.210 | +0.176 … +0.245 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.661 | 0.827 | -0.165 | -0.202 … -0.128 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.022 | 0.008 | +0.014 | +0.002 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.286 | 0.528 | -0.242 | -0.298 … -0.185 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.989 | 0.997 | -0.008 | -0.015 … -0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.140 | 0.053 | +0.087 | +0.062 … +0.112 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.638 | 0.817 | -0.179 | -0.216 … -0.142 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.018 | 0.006 | +0.012 | +0.001 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.288 | 0.525 | -0.237 | -0.292 … -0.180 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.997 | 1.000 | -0.003 | -0.007 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.145 | 0.053 | +0.092 | +0.066 … +0.117 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.676 | 0.820 | -0.144 | -0.183 … -0.104 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.029 | 0.008 | +0.021 | +0.007 … +0.035 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.311 | 0.547 | -0.236 | -0.284 … -0.188 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.998 | +0.000 | -0.003 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.147 | 0.051 | +0.096 | +0.070 … +0.121 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.147 | 0.053 | +0.094 | +0.068 … +0.119 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.675 | 0.809 | -0.134 | -0.173 … -0.093 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.050 | 0.020 | +0.031 | +0.013 … +0.047 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.345 | 0.506 | -0.161 | -0.210 … -0.110 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.016 | 0.003 | +0.013 | +0.001 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.146 | 0.053 | +0.093 | +0.066 … +0.118 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.865 | 0.946 | -0.081 | -0.133 … -0.031 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.896 | 0.924 | -0.028 | -0.200 … +0.073 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.868 | 0.946 | -0.079 | -0.128 … -0.031 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.886 | 0.927 | -0.042 | -0.199 … +0.065 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.861 | 0.940 | -0.080 | -0.135 … -0.027 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.854 | 0.896 | -0.043 | -0.251 … +0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.553 | 0.628 | -0.075 | -0.169 … +0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.563 | 0.624 | -0.061 | -0.242 … +0.091 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.811 | 0.882 | -0.071 | -0.143 … -0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.883 | 0.829 | +0.054 | -0.102 … +0.202 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.831 | 0.948 | -0.118 | -0.154 … -0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.857 | 0.910 | -0.053 | -0.107 … +0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.836 | 0.949 | -0.113 | -0.149 … -0.079 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.861 | 0.913 | -0.052 | -0.109 … +0.007 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.817 | 0.943 | -0.126 | -0.165 … -0.087 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.843 | 0.888 | -0.045 | -0.113 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.558 | 0.629 | -0.070 | -0.159 … +0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.592 | 0.611 | -0.018 | -0.127 … +0.069 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.779 | 0.887 | -0.108 | -0.157 … -0.058 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.787 | 0.845 | -0.059 | -0.130 … +0.025 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.894 | 0.948 | -0.054 | -0.086 … -0.022 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.878 | 0.915 | -0.037 | -0.091 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.896 | 0.949 | -0.053 | -0.085 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.880 | 0.918 | -0.038 | -0.093 … +0.020 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.884 | 0.943 | -0.059 | -0.092 … -0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.892 | -0.031 | -0.096 … +0.046 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.586 | 0.629 | -0.043 | -0.131 … +0.039 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.596 | 0.611 | -0.014 | -0.125 … +0.075 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.834 | 0.887 | -0.053 | -0.102 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.795 | 0.850 | -0.055 | -0.128 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.880 | 0.945 | -0.066 | -0.114 … -0.020 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.910 | 0.956 | -0.046 | -0.204 … +0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.865 | 0.936 | -0.071 | -0.124 … -0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.895 | 0.959 | -0.064 | -0.159 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.888 | 0.945 | -0.056 | -0.101 … -0.013 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.923 | 0.953 | -0.030 | -0.173 … +0.060 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.603 | 0.628 | -0.025 | -0.117 … +0.066 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.608 | 0.599 | +0.009 | -0.195 … +0.222 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.781 | 0.869 | -0.088 | -0.160 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.665 | 0.895 | -0.230 | -0.487 … +0.011 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.827 | 0.947 | -0.121 | -0.157 … -0.088 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.775 | 0.892 | -0.118 | -0.191 … -0.042 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.830 | 0.939 | -0.109 | -0.146 … -0.075 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.778 | 0.893 | -0.115 | -0.194 … -0.040 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.811 | 0.947 | -0.136 | -0.172 … -0.102 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.770 | 0.895 | -0.125 | -0.200 … -0.048 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.568 | 0.628 | -0.060 | -0.138 … +0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.553 | 0.622 | -0.068 | -0.175 … +0.029 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.763 | 0.872 | -0.109 | -0.159 … -0.059 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.667 | 0.801 | -0.134 | -0.232 … -0.040 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.896 | 0.947 | -0.051 | -0.079 … -0.021 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.871 | 0.892 | -0.021 | -0.078 … +0.041 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.891 | 0.939 | -0.048 | -0.078 … -0.017 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.873 | 0.893 | -0.020 | -0.083 … +0.046 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.885 | 0.947 | -0.062 | -0.091 … -0.033 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.897 | -0.035 | -0.091 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.600 | 0.628 | -0.029 | -0.113 … +0.053 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.613 | 0.620 | -0.008 | -0.121 … +0.098 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.830 | 0.872 | -0.042 | -0.087 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.810 | 0.795 | +0.014 | -0.065 … +0.095 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
