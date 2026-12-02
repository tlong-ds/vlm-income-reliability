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
| siglip2_b16__dollarstreet__en3 | audited | L4 | 48 | 648 | 610 | 38 |
| siglip2_b16__dollarstreet__en3 | audited | L1 | 38 | 323 | 205 | 118 |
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
| clip_l14__dollarstreet__en3 | audited | L4 | 48 | 648 | 608 | 40 |
| clip_l14__dollarstreet__en3 | audited | L1 | 38 | 323 | 216 | 107 |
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
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.804 | 0.945 | -0.141 | -0.193 … -0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.802 | 0.944 | -0.142 | -0.191 … -0.094 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.800 | 0.943 | -0.143 | -0.197 … -0.089 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.536 | 0.635 | -0.099 | -0.179 … -0.023 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.765 | 0.885 | -0.120 | -0.180 … -0.057 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.831 | 0.945 | -0.114 | -0.150 … -0.077 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.836 | 0.944 | -0.108 | -0.144 … -0.073 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.818 | 0.943 | -0.125 | -0.162 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.558 | 0.635 | -0.076 | -0.155 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.779 | 0.885 | -0.106 | -0.152 … -0.056 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.895 | 0.945 | -0.050 | -0.083 … -0.019 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.896 | 0.944 | -0.048 | -0.080 … -0.017 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.943 | -0.058 | -0.092 … -0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.586 | 0.635 | -0.049 | -0.127 … +0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.834 | 0.885 | -0.051 | -0.098 … -0.000 | 2000 |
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
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | auroc_f | 0.844 | 0.948 | -0.104 | -0.154 … -0.054 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | auroc_f | 0.835 | 0.938 | -0.103 | -0.157 … -0.052 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | auroc_f | 0.842 | 0.946 | -0.104 | -0.153 … -0.057 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | auroc_f | 0.582 | 0.615 | -0.032 | -0.116 … +0.044 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | auroc_f | 0.764 | 0.874 | -0.111 | -0.178 … -0.042 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | auroc_f | 0.827 | 0.948 | -0.121 | -0.156 … -0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | auroc_f | 0.829 | 0.938 | -0.109 | -0.144 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | auroc_f | 0.811 | 0.946 | -0.135 | -0.170 … -0.104 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | auroc_f | 0.568 | 0.615 | -0.046 | -0.117 … +0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | auroc_f | 0.763 | 0.874 | -0.111 | -0.158 … -0.066 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | auroc_f | 0.896 | 0.948 | -0.051 | -0.078 … -0.024 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | auroc_f | 0.891 | 0.938 | -0.047 | -0.076 … -0.018 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | auroc_f | 0.885 | 0.946 | -0.061 | -0.088 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | auroc_f | 0.600 | 0.615 | -0.015 | -0.091 … +0.057 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | auroc_f | 0.830 | 0.874 | -0.044 | -0.087 … -0.001 | 2000 |

## RQ2 · source threshold transfer

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.508 | 0.806 | -0.298 | -0.350 … -0.247 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.159 | 0.008 | +0.151 | +0.094 … +0.206 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.217 | 0.506 | -0.289 | -0.351 … -0.228 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.015 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.361 | 0.059 | +0.303 | +0.247 … +0.355 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.502 | 0.806 | -0.304 | -0.354 … -0.253 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.148 | 0.008 | +0.140 | +0.088 … +0.191 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.211 | 0.511 | -0.300 | -0.361 … -0.242 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.988 | 0.998 | -0.011 | -0.024 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.357 | 0.059 | +0.299 | +0.242 … +0.352 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.551 | 0.819 | -0.268 | -0.326 … -0.214 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.180 | 0.006 | +0.174 | +0.119 … +0.228 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.241 | 0.500 | -0.259 | -0.318 … -0.198 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.044 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.365 | 0.059 | +0.307 | +0.250 … +0.359 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.365 | 0.059 | +0.307 | +0.250 … +0.359 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.452 | 0.789 | -0.337 | -0.399 … -0.274 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.151 | 0.018 | +0.133 | +0.078 … +0.189 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.217 | 0.509 | -0.293 | -0.350 … -0.235 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.057 | 0.000 | +0.057 | +0.014 … +0.113 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.014 … +0.003 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.361 | 0.059 | +0.303 | +0.247 … +0.355 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.544 | 0.806 | -0.261 | -0.305 … -0.218 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.069 | 0.008 | +0.061 | +0.039 … +0.087 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.234 | 0.506 | -0.272 | -0.321 … -0.224 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.983 | 0.998 | -0.015 | -0.022 … -0.008 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.250 | 0.059 | +0.191 | +0.158 … +0.224 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.539 | 0.806 | -0.266 | -0.312 … -0.221 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.065 | 0.008 | +0.057 | +0.036 … +0.081 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.236 | 0.511 | -0.275 | -0.323 … -0.228 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.025 | 0.000 | +0.025 | +0.007 … +0.047 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.977 | 0.998 | -0.022 | -0.030 … -0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.245 | 0.059 | +0.186 | +0.152 … +0.220 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.575 | 0.819 | -0.244 | -0.287 … -0.200 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.084 | 0.006 | +0.078 | +0.056 … +0.104 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.238 | 0.500 | -0.262 | -0.308 … -0.215 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.028 | 0.000 | +0.028 | +0.010 … +0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.996 | 1.000 | -0.004 | -0.008 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.257 | 0.059 | +0.198 | +0.165 … +0.231 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.006 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.256 | 0.059 | +0.198 | +0.164 … +0.231 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.530 | 0.789 | -0.259 | -0.303 … -0.212 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.099 | 0.018 | +0.081 | +0.055 … +0.107 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.244 | 0.509 | -0.265 | -0.316 … -0.216 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.020 | 0.000 | +0.020 | +0.004 … +0.041 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.004 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.257 | 0.059 | +0.199 | +0.165 … +0.232 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.685 | 0.806 | -0.120 | -0.159 … -0.080 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.023 | 0.008 | +0.015 | +0.004 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.358 | 0.506 | -0.148 | -0.196 … -0.099 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.998 | 0.998 | -0.000 | -0.004 … +0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.129 | 0.059 | +0.071 | +0.045 … +0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.683 | 0.806 | -0.123 | -0.163 … -0.082 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.020 | 0.008 | +0.012 | +0.001 … +0.024 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.360 | 0.511 | -0.151 | -0.200 … -0.102 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.004 | 0.000 | +0.004 | +0.000 … +0.010 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.127 | 0.059 | +0.068 | +0.043 … +0.093 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.707 | 0.819 | -0.112 | -0.151 … -0.073 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.030 | 0.006 | +0.024 | +0.012 … +0.037 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.357 | 0.500 | -0.143 | -0.190 … -0.097 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.006 | 0.000 | +0.006 | +0.000 … +0.013 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.130 | 0.059 | +0.071 | +0.046 … +0.096 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.131 | 0.059 | +0.072 | +0.046 … +0.097 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.689 | 0.789 | -0.100 | -0.142 … -0.053 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.047 | 0.018 | +0.030 | +0.012 … +0.048 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.364 | 0.509 | -0.145 | -0.195 … -0.093 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.002 … +0.018 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.994 | 0.998 | -0.005 | -0.009 … +0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.131 | 0.059 | +0.072 | +0.046 … +0.097 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_coverage | 0.536 | 0.812 | -0.276 | -0.330 … -0.219 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.8_risk | 0.127 | 0.008 | +0.120 | +0.070 … +0.170 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_coverage | 0.207 | 0.509 | -0.302 | -0.360 … -0.240 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_coverage | 0.975 | 0.997 | -0.022 | -0.041 … -0.006 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | msp | risk_0.2_risk | 0.327 | 0.062 | +0.265 | +0.210 … +0.319 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_coverage | 0.520 | 0.801 | -0.281 | -0.336 … -0.223 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.8_risk | 0.125 | 0.006 | +0.119 | +0.069 … +0.172 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_coverage | 0.207 | 0.506 | -0.299 | -0.355 … -0.237 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | coverage_0.5_risk | 0.015 | 0.000 | +0.015 | +0.000 … +0.045 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_coverage | 0.991 | 1.000 | -0.009 | -0.025 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | entropy | risk_0.2_risk | 0.334 | 0.062 | +0.273 | +0.219 … +0.326 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_coverage | 0.594 | 0.804 | -0.210 | -0.264 … -0.156 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.8_risk | 0.151 | 0.008 | +0.143 | +0.091 … +0.197 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_coverage | 0.245 | 0.532 | -0.288 | -0.337 … -0.233 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_coverage | 0.997 | 0.998 | -0.002 | -0.009 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | margin | risk_0.2_risk | 0.329 | 0.060 | +0.269 | +0.214 … +0.323 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | agreement | risk_0.2_risk | 0.331 | 0.062 | +0.270 | +0.216 … +0.323 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_coverage | 0.598 | 0.795 | -0.197 | -0.255 … -0.139 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.8_risk | 0.181 | 0.021 | +0.160 | +0.105 … +0.216 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_coverage | 0.300 | 0.494 | -0.194 | -0.249 … -0.133 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | coverage_0.5_risk | 0.082 | 0.003 | +0.079 | +0.035 … +0.128 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_coverage | 0.994 | 1.000 | -0.006 | -0.016 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L1 | pid | risk_0.2_risk | 0.330 | 0.062 | +0.268 | +0.215 … +0.322 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_coverage | 0.536 | 0.812 | -0.276 | -0.315 … -0.238 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.8_risk | 0.073 | 0.008 | +0.065 | +0.045 … +0.089 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_coverage | 0.176 | 0.509 | -0.333 | -0.387 … -0.279 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | coverage_0.5_risk | 0.009 | 0.000 | +0.009 | +0.000 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_coverage | 0.978 | 0.997 | -0.019 | -0.029 … -0.010 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | msp | risk_0.2_risk | 0.255 | 0.062 | +0.193 | +0.159 … +0.228 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_coverage | 0.516 | 0.801 | -0.285 | -0.326 … -0.245 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.8_risk | 0.068 | 0.006 | +0.062 | +0.040 … +0.086 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_coverage | 0.178 | 0.506 | -0.328 | -0.378 … -0.272 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | coverage_0.5_risk | 0.019 | 0.000 | +0.019 | +0.004 … +0.039 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_coverage | 0.991 | 1.000 | -0.009 | -0.014 … -0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | entropy | risk_0.2_risk | 0.259 | 0.062 | +0.197 | +0.164 … +0.232 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_coverage | 0.568 | 0.804 | -0.237 | -0.276 … -0.198 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.8_risk | 0.090 | 0.008 | +0.082 | +0.060 … +0.105 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_coverage | 0.200 | 0.532 | -0.332 | -0.377 … -0.286 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | coverage_0.5_risk | 0.013 | 0.000 | +0.013 | +0.000 … +0.027 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_coverage | 0.998 | 0.998 | -0.000 | -0.004 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | margin | risk_0.2_risk | 0.264 | 0.060 | +0.203 | +0.169 … +0.238 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_coverage | 1.000 | 1.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | agreement | risk_0.2_risk | 0.263 | 0.062 | +0.202 | +0.168 … +0.236 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_coverage | 0.599 | 0.795 | -0.196 | -0.239 … -0.150 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.8_risk | 0.131 | 0.021 | +0.109 | +0.079 … +0.140 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_coverage | 0.242 | 0.494 | -0.251 | -0.300 … -0.202 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | coverage_0.5_risk | 0.065 | 0.003 | +0.062 | +0.035 … +0.094 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_coverage | 0.993 | 1.000 | -0.007 | -0.012 … -0.002 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L2 | pid | risk_0.2_risk | 0.263 | 0.062 | +0.202 | +0.168 … +0.237 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_coverage | 0.661 | 0.812 | -0.150 | -0.186 … -0.115 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.8_risk | 0.022 | 0.008 | +0.014 | +0.003 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_coverage | 0.286 | 0.509 | -0.223 | -0.281 … -0.165 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | coverage_0.5_risk | 0.000 | 0.000 | +0.000 | +0.000 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_coverage | 0.989 | 0.997 | -0.008 | -0.015 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | msp | risk_0.2_risk | 0.140 | 0.062 | +0.078 | +0.052 … +0.103 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_coverage | 0.638 | 0.801 | -0.163 | -0.198 … -0.127 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.8_risk | 0.018 | 0.006 | +0.012 | +0.002 … +0.023 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_coverage | 0.288 | 0.506 | -0.219 | -0.274 … -0.160 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_coverage | 0.997 | 1.000 | -0.003 | -0.007 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | entropy | risk_0.2_risk | 0.145 | 0.062 | +0.083 | +0.056 … +0.108 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_coverage | 0.676 | 0.804 | -0.128 | -0.167 … -0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.8_risk | 0.029 | 0.008 | +0.021 | +0.008 … +0.035 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_coverage | 0.311 | 0.532 | -0.221 | -0.270 … -0.172 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | coverage_0.5_risk | 0.002 | 0.000 | +0.002 | +0.000 … +0.007 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_coverage | 0.999 | 0.998 | +0.000 | -0.003 … +0.004 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | margin | risk_0.2_risk | 0.147 | 0.060 | +0.087 | +0.060 … +0.112 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.8_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_coverage | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | coverage_0.5_risk | – | – | – | – … – | 0 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_coverage | 0.999 | 1.000 | -0.001 | -0.002 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | agreement | risk_0.2_risk | 0.147 | 0.062 | +0.085 | +0.058 … +0.111 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_coverage | 0.675 | 0.795 | -0.120 | -0.159 … -0.080 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.8_risk | 0.050 | 0.021 | +0.029 | +0.011 … +0.046 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_coverage | 0.345 | 0.494 | -0.149 | -0.198 … -0.098 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | coverage_0.5_risk | 0.016 | 0.003 | +0.013 | +0.001 … +0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_coverage | 0.998 | 1.000 | -0.002 | -0.005 … +0.000 | 2000 |
| clip_l14__dollarstreet__en3 | audited | pooled | L3 | pid | risk_0.2_risk | 0.146 | 0.062 | +0.084 | +0.057 … +0.110 | 2000 |

## RQ3 · class control (AUROC_f)

| Run | Variant | Analysis | Target | Score | Metric | Target | L4 | Δ | 95% CI | n |
|---|---|---|---|---|---|---|---|---|---|---|
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.804 | 0.942 | -0.138 | -0.191 … -0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.735 | 0.928 | -0.193 | -0.346 … -0.063 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.802 | 0.941 | -0.139 | -0.189 … -0.090 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.740 | 0.930 | -0.189 | -0.338 … -0.061 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.800 | 0.940 | -0.140 | -0.195 … -0.086 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.717 | 0.926 | -0.209 | -0.361 … -0.069 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.536 | 0.634 | -0.098 | -0.179 … -0.022 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.540 | 0.674 | -0.134 | -0.282 … +0.016 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.765 | 0.880 | -0.115 | -0.174 … -0.051 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.711 | 0.838 | -0.127 | -0.297 … +0.032 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.831 | 0.945 | -0.114 | -0.151 … -0.078 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.855 | 0.899 | -0.044 | -0.102 … +0.012 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.836 | 0.944 | -0.108 | -0.144 … -0.073 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.860 | 0.904 | -0.044 | -0.106 … +0.015 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.817 | 0.943 | -0.125 | -0.163 … -0.088 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.841 | 0.895 | -0.054 | -0.112 … +0.002 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.558 | 0.635 | -0.076 | -0.155 … -0.004 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.592 | 0.623 | -0.031 | -0.139 … +0.073 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.779 | 0.885 | -0.106 | -0.153 … -0.056 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.784 | 0.827 | -0.044 | -0.116 … +0.046 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.894 | 0.945 | -0.050 | -0.083 … -0.019 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.877 | 0.903 | -0.026 | -0.081 … +0.030 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.896 | 0.944 | -0.048 | -0.081 … -0.017 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.880 | 0.908 | -0.028 | -0.086 … +0.028 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.884 | 0.943 | -0.058 | -0.092 … -0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.899 | -0.038 | -0.093 … +0.019 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.586 | 0.635 | -0.049 | -0.127 … +0.026 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.596 | 0.625 | -0.029 | -0.131 … +0.074 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.834 | 0.885 | -0.051 | -0.098 … -0.001 | 2000 |
| siglip2_b16__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.793 | 0.830 | -0.037 | -0.115 … +0.050 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | msp | auroc_f | 0.844 | 0.945 | -0.102 | -0.152 … -0.052 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | msp | auroc_f | 0.808 | 0.923 | -0.115 | -0.252 … +0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | entropy | auroc_f | 0.835 | 0.935 | -0.100 | -0.155 … -0.049 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | entropy | auroc_f | 0.831 | 0.921 | -0.091 | -0.212 … +0.008 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | margin | auroc_f | 0.842 | 0.944 | -0.102 | -0.151 … -0.054 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | margin | auroc_f | 0.790 | 0.924 | -0.133 | -0.275 … -0.016 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | agreement | auroc_f | 0.582 | 0.614 | -0.032 | -0.115 … +0.044 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | agreement | auroc_f | 0.628 | 0.593 | +0.035 | -0.100 … +0.177 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L1 | pid | auroc_f | 0.764 | 0.871 | -0.107 | -0.174 … -0.038 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L1 | pid | auroc_f | 0.731 | 0.807 | -0.076 | -0.247 … +0.081 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | msp | auroc_f | 0.827 | 0.948 | -0.121 | -0.156 … -0.090 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | msp | auroc_f | 0.785 | 0.896 | -0.111 | -0.181 … -0.041 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | entropy | auroc_f | 0.830 | 0.938 | -0.108 | -0.144 … -0.077 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | entropy | auroc_f | 0.788 | 0.894 | -0.106 | -0.178 … -0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | margin | auroc_f | 0.811 | 0.946 | -0.135 | -0.170 … -0.104 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | margin | auroc_f | 0.780 | 0.898 | -0.118 | -0.190 … -0.047 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | agreement | auroc_f | 0.568 | 0.615 | -0.046 | -0.117 … +0.019 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | agreement | auroc_f | 0.549 | 0.599 | -0.050 | -0.140 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L2 | pid | auroc_f | 0.763 | 0.874 | -0.111 | -0.157 … -0.066 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L2 | pid | auroc_f | 0.685 | 0.811 | -0.126 | -0.220 … -0.033 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | msp | auroc_f | 0.896 | 0.948 | -0.051 | -0.078 … -0.025 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | msp | auroc_f | 0.871 | 0.889 | -0.018 | -0.075 … +0.037 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | entropy | auroc_f | 0.891 | 0.938 | -0.047 | -0.077 … -0.018 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | entropy | auroc_f | 0.873 | 0.887 | -0.014 | -0.073 … +0.043 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | margin | auroc_f | 0.885 | 0.946 | -0.061 | -0.089 … -0.034 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | margin | auroc_f | 0.861 | 0.893 | -0.032 | -0.089 … +0.028 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | agreement | auroc_f | 0.600 | 0.615 | -0.015 | -0.091 … +0.057 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | agreement | auroc_f | 0.612 | 0.600 | +0.012 | -0.088 … +0.103 | 2000 |
| clip_l14__dollarstreet__en3 | audited | common_classes | L3 | pid | auroc_f | 0.830 | 0.874 | -0.044 | -0.088 … -0.001 | 2000 |
| clip_l14__dollarstreet__en3 | audited | class_standardized | L3 | pid | auroc_f | 0.809 | 0.796 | +0.014 | -0.065 … +0.096 | 2000 |

Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: `exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`.
