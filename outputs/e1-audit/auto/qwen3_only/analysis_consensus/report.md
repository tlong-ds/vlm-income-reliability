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
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 644 | 608 | 36 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 331 | 212 | 119 |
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
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 644 | 607 | 37 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 331 | 220 | 111 |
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
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.798 | 0.948 | -0.150 | -0.204 … -0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.796 | 0.948 | -0.152 | -0.203 … -0.102 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.797 | 0.944 | -0.147 | -0.203 … -0.093 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.547 | 0.644 | -0.097 | -0.179 … -0.019 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.757 | 0.886 | -0.129 | -0.190 … -0.063 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.831 | 0.948 | -0.117 | -0.153 … -0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.836 | 0.948 | -0.112 | -0.147 … -0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.818 | 0.944 | -0.127 | -0.165 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.558 | 0.644 | -0.085 | -0.170 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.779 | 0.886 | -0.106 | -0.154 … -0.053 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.895 | 0.948 | -0.054 | -0.085 … -0.022 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.896 | 0.948 | -0.053 | -0.084 … -0.021 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.944 | -0.059 | -0.092 … -0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.586 | 0.644 | -0.058 | -0.142 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.834 | 0.886 | -0.051 | -0.100 … +0.001 | 2000 |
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
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.848 | 0.952 | -0.104 | -0.145 … -0.064 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.841 | 0.940 | -0.099 | -0.143 … -0.058 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.845 | 0.952 | -0.107 | -0.149 … -0.066 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.570 | 0.626 | -0.057 | -0.138 … +0.022 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.770 | 0.871 | -0.101 | -0.160 … -0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.827 | 0.952 | -0.125 | -0.160 … -0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.829 | 0.940 | -0.111 | -0.147 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.811 | 0.952 | -0.140 | -0.174 … -0.108 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.568 | 0.626 | -0.058 | -0.130 … +0.011 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.763 | 0.871 | -0.108 | -0.156 … -0.059 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.896 | 0.952 | -0.056 | -0.083 … -0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.891 | 0.940 | -0.049 | -0.080 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.952 | -0.066 | -0.094 … -0.038 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.600 | 0.626 | -0.027 | -0.104 … +0.049 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.830 | 0.871 | -0.041 | -0.084 … +0.006 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.483 | 0.814 | -0.330 | -0.377 … -0.284 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.144 | 0.008 | +0.136 | +0.079 … +0.193 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.208 | 0.508 | -0.299 | -0.358 … -0.242 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.982 | 1.000 | -0.018 | -0.035 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.351 | 0.056 | +0.295 | +0.243 … +0.347 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.480 | 0.812 | -0.332 | -0.375 … -0.288 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.138 | 0.008 | +0.131 | +0.078 … +0.184 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.202 | 0.512 | -0.310 | -0.368 … -0.253 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.985 | 1.000 | -0.015 | -0.028 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.350 | 0.056 | +0.294 | +0.241 … +0.349 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.532 | 0.825 | -0.293 | -0.346 … -0.244 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.165 | 0.006 | +0.159 | +0.105 … +0.213 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.233 | 0.502 | -0.269 | -0.328 … -0.212 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.044 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.360 | 0.056 | +0.304 | +0.250 … +0.357 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.360 | 0.056 | +0.304 | +0.250 … +0.357 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.441 | 0.792 | -0.351 | -0.408 … -0.293 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.151 | 0.018 | +0.133 | +0.074 … +0.192 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.211 | 0.509 | -0.298 | -0.355 … -0.242 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.057 | 0.000 | +0.057 | +0.014 … +0.113 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.014 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.356 | 0.056 | +0.300 | +0.246 … +0.354 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.544 | 0.814 | -0.269 | -0.312 … -0.227 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.069 | 0.008 | +0.061 | +0.039 … +0.087 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.508 | -0.274 | -0.321 … -0.227 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.983 | 1.000 | -0.017 | -0.023 … -0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.250 | 0.056 | +0.194 | +0.162 … +0.227 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.539 | 0.812 | -0.273 | -0.317 … -0.229 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.065 | 0.008 | +0.057 | +0.036 … +0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.236 | 0.512 | -0.277 | -0.323 … -0.229 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.977 | 1.000 | -0.023 | -0.031 … -0.015 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.245 | 0.056 | +0.189 | +0.156 … +0.222 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.575 | 0.825 | -0.250 | -0.291 … -0.207 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.084 | 0.006 | +0.078 | +0.055 … +0.105 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.238 | 0.502 | -0.263 | -0.309 … -0.218 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.010 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.008 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.257 | 0.056 | +0.201 | +0.168 … +0.234 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.256 | 0.056 | +0.201 | +0.168 … +0.234 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.530 | 0.792 | -0.262 | -0.306 … -0.216 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.099 | 0.018 | +0.081 | +0.056 … +0.108 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.244 | 0.509 | -0.265 | -0.317 … -0.217 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.020 | 0.000 | +0.020 | +0.004 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.257 | 0.056 | +0.201 | +0.169 … +0.235 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.685 | 0.814 | -0.128 | -0.167 … -0.090 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.023 | 0.008 | +0.015 | +0.004 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.358 | 0.508 | -0.150 | -0.198 … -0.101 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.129 | 0.056 | +0.074 | +0.049 … +0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.683 | 0.812 | -0.130 | -0.170 … -0.090 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.020 | 0.008 | +0.012 | +0.001 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.360 | 0.512 | -0.153 | -0.201 … -0.105 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 1.000 | -0.006 | -0.010 … -0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.127 | 0.056 | +0.071 | +0.047 … +0.095 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.707 | 0.825 | -0.118 | -0.156 … -0.079 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.030 | 0.006 | +0.024 | +0.012 … +0.038 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.357 | 0.502 | -0.145 | -0.191 … -0.099 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.006 | 0.000 | +0.006 | +0.000 … +0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.130 | 0.056 | +0.074 | +0.049 … +0.098 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.131 | 0.056 | +0.075 | +0.050 … +0.099 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.689 | 0.792 | -0.103 | -0.144 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.047 | 0.018 | +0.030 | +0.011 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.364 | 0.509 | -0.145 | -0.196 … -0.093 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.002 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.131 | 0.056 | +0.075 | +0.050 … +0.099 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.508 | 0.812 | -0.305 | -0.358 … -0.246 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.095 | 0.006 | +0.090 | +0.050 … +0.130 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.205 | 0.512 | -0.307 | -0.363 … -0.246 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.976 | 0.995 | -0.020 | -0.038 … -0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.328 | 0.058 | +0.270 | +0.223 … +0.319 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.489 | 0.801 | -0.312 | -0.371 … -0.252 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.099 | 0.004 | +0.095 | +0.055 … +0.135 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.205 | 0.509 | -0.304 | -0.359 … -0.243 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.988 | 0.998 | -0.011 | -0.023 … -0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.333 | 0.058 | +0.276 | +0.229 … +0.324 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.571 | 0.809 | -0.238 | -0.295 … -0.181 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.132 | 0.008 | +0.125 | +0.076 … +0.175 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.236 | 0.534 | -0.299 | -0.347 … -0.244 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.997 | 0.998 | -0.001 | -0.009 … +0.005 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.333 | 0.056 | +0.277 | +0.230 … +0.326 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 0.997 | 1.000 | -0.003 | -0.009 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.336 | 0.057 | +0.279 | +0.232 … +0.327 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.574 | 0.797 | -0.223 | -0.288 … -0.161 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.168 | 0.021 | +0.147 | +0.092 … +0.199 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.287 | 0.495 | -0.208 | -0.264 … -0.149 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.063 | 0.003 | +0.060 | +0.019 … +0.106 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.991 | 1.000 | -0.009 | -0.021 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.332 | 0.057 | +0.275 | +0.226 … +0.326 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.536 | 0.812 | -0.276 | -0.314 … -0.239 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.073 | 0.006 | +0.067 | +0.047 … +0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.176 | 0.512 | -0.337 | -0.389 … -0.282 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.000 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.978 | 0.995 | -0.018 | -0.028 … -0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.058 | +0.197 | +0.163 … +0.233 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.516 | 0.801 | -0.285 | -0.326 … -0.245 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.068 | 0.004 | +0.064 | +0.042 … +0.088 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.178 | 0.509 | -0.331 | -0.382 … -0.277 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.019 | 0.000 | +0.019 | +0.004 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.991 | 0.998 | -0.008 | -0.013 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.259 | 0.058 | +0.201 | +0.168 … +0.236 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.568 | 0.809 | -0.242 | -0.280 … -0.203 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.090 | 0.008 | +0.082 | +0.060 … +0.105 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.200 | 0.534 | -0.334 | -0.379 … -0.288 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.998 | -0.000 | -0.004 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.264 | 0.056 | +0.208 | +0.175 … +0.242 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.263 | 0.057 | +0.206 | +0.173 … +0.240 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.599 | 0.797 | -0.197 | -0.243 … -0.152 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.021 | +0.109 | +0.079 … +0.140 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.242 | 0.495 | -0.253 | -0.303 … -0.204 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.065 | 0.003 | +0.062 | +0.035 … +0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.012 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.263 | 0.057 | +0.206 | +0.173 … +0.240 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.661 | 0.812 | -0.151 | -0.185 … -0.116 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.022 | 0.006 | +0.016 | +0.005 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.286 | 0.512 | -0.226 | -0.283 … -0.167 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.989 | 0.995 | -0.006 | -0.014 … +0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.140 | 0.058 | +0.082 | +0.057 … +0.107 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.638 | 0.801 | -0.164 | -0.198 … -0.128 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.018 | 0.004 | +0.014 | +0.004 … +0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.288 | 0.509 | -0.222 | -0.277 … -0.164 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.997 | 0.998 | -0.002 | -0.006 … +0.003 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.145 | 0.058 | +0.087 | +0.061 … +0.112 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.676 | 0.809 | -0.133 | -0.170 … -0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.029 | 0.008 | +0.021 | +0.008 … +0.035 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.311 | 0.534 | -0.223 | -0.270 … -0.175 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.998 | +0.000 | -0.003 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.147 | 0.056 | +0.091 | +0.066 … +0.116 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.147 | 0.057 | +0.089 | +0.064 … +0.115 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.675 | 0.797 | -0.122 | -0.160 … -0.081 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.050 | 0.021 | +0.029 | +0.011 … +0.046 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.345 | 0.495 | -0.151 | -0.199 … -0.101 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.016 | 0.003 | +0.013 | +0.001 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.146 | 0.057 | +0.088 | +0.062 … +0.114 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.798 | 0.946 | -0.148 | -0.202 … -0.095 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.712 | 0.920 | -0.207 | -0.357 … -0.097 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.796 | 0.946 | -0.149 | -0.200 … -0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.706 | 0.924 | -0.218 | -0.364 … -0.100 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.797 | 0.941 | -0.145 | -0.201 … -0.090 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.689 | 0.903 | -0.214 | -0.363 … -0.087 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.547 | 0.644 | -0.097 | -0.178 … -0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.564 | 0.656 | -0.092 | -0.235 … +0.033 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.757 | 0.881 | -0.123 | -0.185 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.670 | 0.826 | -0.156 | -0.334 … +0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.831 | 0.948 | -0.118 | -0.154 … -0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.856 | 0.909 | -0.053 | -0.106 … +0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.836 | 0.948 | -0.113 | -0.148 … -0.079 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.861 | 0.916 | -0.055 | -0.114 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.817 | 0.944 | -0.127 | -0.165 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.842 | 0.892 | -0.050 | -0.112 … +0.020 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.558 | 0.644 | -0.086 | -0.170 … -0.009 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.592 | 0.596 | -0.004 | -0.103 … +0.077 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.779 | 0.886 | -0.107 | -0.154 … -0.053 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.785 | 0.825 | -0.040 | -0.119 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.894 | 0.948 | -0.054 | -0.086 … -0.022 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.878 | 0.913 | -0.036 | -0.087 … +0.020 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.896 | 0.948 | -0.053 | -0.084 … -0.021 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.880 | 0.919 | -0.039 | -0.093 … +0.020 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.884 | 0.944 | -0.060 | -0.093 … -0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.895 | -0.034 | -0.098 … +0.038 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.586 | 0.644 | -0.058 | -0.142 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.596 | 0.596 | -0.000 | -0.093 … +0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.834 | 0.886 | -0.052 | -0.100 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.795 | 0.829 | -0.035 | -0.116 … +0.054 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.848 | 0.950 | -0.102 | -0.143 … -0.062 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.877 | 0.941 | -0.063 | -0.160 … +0.020 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.841 | 0.937 | -0.096 | -0.141 … -0.055 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.892 | 0.937 | -0.044 | -0.132 … +0.031 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.845 | 0.949 | -0.105 | -0.148 … -0.063 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.849 | 0.943 | -0.094 | -0.192 … -0.014 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.570 | 0.626 | -0.056 | -0.138 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.615 | 0.598 | +0.017 | -0.108 … +0.146 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.770 | 0.867 | -0.097 | -0.156 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.794 | 0.832 | -0.038 | -0.179 … +0.098 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.827 | 0.952 | -0.126 | -0.160 … -0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.782 | 0.917 | -0.134 | -0.197 … -0.065 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.830 | 0.940 | -0.111 | -0.147 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.780 | 0.912 | -0.131 | -0.200 … -0.065 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.811 | 0.952 | -0.141 | -0.175 … -0.108 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.780 | 0.920 | -0.141 | -0.203 … -0.072 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.568 | 0.626 | -0.058 | -0.130 … +0.011 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.554 | 0.607 | -0.053 | -0.136 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.763 | 0.871 | -0.108 | -0.156 … -0.059 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.695 | 0.828 | -0.133 | -0.216 … -0.047 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.896 | 0.952 | -0.056 | -0.083 … -0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.870 | 0.912 | -0.042 | -0.092 … +0.015 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.891 | 0.940 | -0.049 | -0.080 … -0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.869 | 0.907 | -0.038 | -0.096 … +0.021 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.885 | 0.952 | -0.066 | -0.094 … -0.038 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.917 | -0.056 | -0.106 … +0.006 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.600 | 0.626 | -0.027 | -0.104 … +0.049 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.611 | 0.609 | +0.002 | -0.086 … +0.087 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.830 | 0.871 | -0.041 | -0.084 … +0.006 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.814 | 0.816 | -0.002 | -0.072 … +0.076 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
