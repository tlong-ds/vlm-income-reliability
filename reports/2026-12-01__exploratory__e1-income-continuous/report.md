# E1 · Continuous income instead of levels L1–L4

> Plan: [Continuous income](../../experiments/e1_core/README.md#continuous-income).
> Script: `experiments/e1_core/workflows/e1_income_continuous.py`. Variant `all`, MSP with the temperature fitted on
> L4-dev, 2,000-draw household bootstrap CIs (seed 0).

## Main model (299 evaluation households: L1–L3 and L4-test; 3,805 images)

Logistic regression: `correct ~ conf + inc + conf × inc + class fixed effects`. `conf` is the standardised MSP;
`inc` is log2(monthly consumption per adult equivalent, in purchasing-power-adjusted USD), centred on the mean log2
of the evaluation households.

| Coefficient | CLIP ViT-L/14 | SigLIP 2 B/16 |
|---|---|---|
| conf (at mean income) | 1.287 [1.192, 1.413] | 1.162 [1.063, 1.284] |
| log2(income) | 0.420 [0.355, 0.495] | 0.382 [0.311, 0.459] |
| **conf × log2(income)** | **0.163 [0.106, 0.225]** | **0.153 [0.091, 0.218]** |
| log2(income), model without conf | 0.435 [0.379, 0.501] | 0.429 [0.368, 0.494] |

The interaction gives how much the slope between standardised MSP and the log-odds of a correct prediction changes
when income doubles, with class effects held fixed. It is further evidence on the link between score and
correctness in the evaluation cohort, using income as a continuous variable.

## Exploratory: every household (396 households, 5,171 images), cosine margin score

The interaction is +0.321 [0.233, 0.415] (CLIP) and +0.273 [0.157, 0.383] (SigLIP 2).

## Five income groups of equal household count (`bins.csv`, `income_bins.png`)

| Group | Monthly income (purchasing-power-adjusted USD per adult equivalent) | Households | Images | Accuracy CLIP / SigLIP 2 | AUROC_f CLIP / SigLIP 2 |
|---|---|---:|---:|---|---|
| 1 | 27–84 | 60 | 659 | 0.604 / 0.599 | 0.829 / 0.802 |
| 2 | 84–207 | 60 | 755 | 0.747 / 0.738 | 0.806 / 0.828 |
| 3 | 209–397 | 59 | 745 | 0.800 / 0.838 | 0.874 / 0.881 |
| 4 | 398–827 | 60 | 794 | 0.860 / 0.869 | 0.888 / 0.872 |
| 5 | 832–10,090 | 60 | 852 | 0.921 / 0.919 | 0.940 / 0.921 |

The regression uses a very weak L2 penalty (C = 1,000) so that class coefficients do not diverge when a resample has
a class with only correct or only incorrect predictions.

AUROC_f is generally higher in the higher-income groups, with some movement between adjacent groups. [Dollar Street variable definitions, §4.2](https://proceedings.neurips.cc/paper_files/paper/2022/file/5474d9d43c0519aa176276ff2c1ca528-Paper-Datasets_and_Benchmarks.pdf#page=5)
