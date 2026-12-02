# E1 · Abstention threshold transfer

This report is generated from `fit.json`, `gaps.csv`, `summary.csv` and `groups.csv` by `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py`. The analysis uses `variant=all`, `analysis=pooled` and the MSP score; the threshold is chosen on L4-calib and held fixed in the `coverage_0.8_*` rows.

## Threshold transfer

| Model | MSP threshold | L4-test coverage | L1 coverage | Δ coverage | 95% CI of Δ coverage | L4-test risk | L1 risk | Δ risk | 95% CI of Δ risk | bootstrap n |
|-|-:|-:|-:|-:|-|-:|-:|-:|-|-:|
| CLIP ViT-L/14 | 0.8473 | 0.798 | 0.460 | -0.338 | [-0.396, -0.275] | 0.011 | 0.157 | 0.146 | [0.094, 0.198] | 2000 |
| SigLIP 2 B/16 | 0.9215 | 0.796 | 0.434 | -0.363 | [-0.413, -0.307] | 0.015 | 0.178 | 0.163 | [0.107, 0.217] | 2000 |

Coverage drops sharply when the source threshold moves from L4-calib to L1: CLIP ViT-L/14 from 0.798 to 0.460 (Δ=-0.338, CI [-0.396, -0.275]); SigLIP 2 B/16 from 0.796 to 0.434 (Δ=-0.363, CI [-0.413, -0.307]).
Risk rises on L1 at the same threshold: CLIP ViT-L/14 from 0.011 to 0.157 (Δ=0.146, CI [0.094, 0.198]); SigLIP 2 B/16 from 0.015 to 0.178 (Δ=0.163, CI [0.107, 0.217]).

## Comparison at matched coverage

The table shows the achieved coverage (slightly off the target with small samples or ties) and the risk at the requested levels 0.5, 0.7 and 0.9.

| Model | Level | L4-test coverage | L4-test risk | L1 coverage | L1 risk |
|-|-:|-:|-:|-:|-:|
| CLIP ViT-L/14 | 0.5 | 0.500 | 0.000 | 0.499 | 0.179 |
| CLIP ViT-L/14 | 0.7 | 0.699 | 0.004 | 0.699 | 0.293 |
| CLIP ViT-L/14 | 0.9 | 0.900 | 0.028 | 0.899 | 0.399 |
| SigLIP 2 B/16 | 0.5 | 0.500 | 0.003 | 0.499 | 0.213 |
| SigLIP 2 B/16 | 0.7 | 0.699 | 0.002 | 0.699 | 0.334 |
| SigLIP 2 B/16 | 0.9 | 0.900 | 0.041 | 0.899 | 0.402 |

![Risk at each coverage level, MSP, all/pooled; bands are household 95% CIs](risk_coverage_grid.png)

## Accuracy and AUROC_f

In `all/pooled`, accuracy and AUROC_f both fall on L1 relative to L4-test. Keep this in mind when reading the rise in risk: a change in risk is not only a change in coverage.

| Model | Metric | L4-test | L1 | Δ L1 − L4-test | CI 95% |
|-|-|-:|-:|-:|-|
| CLIP ViT-L/14 | accuracy | 0.922 | 0.569 | -0.353 | [-0.402, -0.303] |
| CLIP ViT-L/14 | auroc_f | 0.940 | 0.825 | -0.115 | [-0.161, -0.073] |
| SigLIP 2 B/16 | accuracy | 0.920 | 0.554 | -0.366 | [-0.415, -0.316] |
| SigLIP 2 B/16 | auroc_f | 0.915 | 0.791 | -0.125 | [-0.173, -0.071] |

## Limits and figure sources

Image support of the main table: CLIP ViT-L/14: L1 415 images, L4-test 678 images; SigLIP 2 B/16: L1 415 images, L4-test 678 images. CIs are household bootstraps with the threshold held fixed; the uncertainty of choosing the threshold is not in the CI.

The source `risk_coverage.png` is the pipeline figure, with the `audited` variant (metadata filter) and the L4, L1, L2 and L3 cohorts. The main table above keeps `variant=all`.

![Source risk–coverage](risk_coverage_source.png)
