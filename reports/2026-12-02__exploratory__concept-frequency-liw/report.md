# Concept-frequency pilot · Let It Wag! × OpenCLIP ViT-B/32 (LAION-400M)

> **Question** (as in the ImageNet arm): does concept frequency in pretraining help predict within-class AUROC_f
> **once per-class accuracy is known**? This arm answers the advisor's three pilot requirements:
> (1) check the data and counts of Udandarao et al. on Let It Wag!; (2) whether there are enough correct and
> incorrect predictions per frequency group; (3) confounders, in particular differences between datasets.
> Design fixed before inference: [`config_liw.json`](../../experiments/concept_frequency/config_liw.json) ·
> [README](../../experiments/concept_frequency/README.md) · ImageNet arm:
> [report](../2026-12-01__exploratory__concept-frequency-pilot/report.md).

## Summary

- **The published result is reproduced.** Accuracy 32.904% on 130,500 images, against 32.888% published. Per-class
  accuracy correlates 0.99995 with the published table, and 289/290 classes differ by less than 1 percentage point.
- **Support is enough.** Each frequency group has 8,300–12,000 correct and 19,900–23,900 incorrect predictions.
  272/290 classes are usable for within-class AUROC_f. With 225 images per half, AUROC_f is much more stable than on
  ImageNet: split-half reliability r = 0.89, against 0.61 on ImageNet.
- **No incremental predictive value of the count.** ΔMSE = −0.000132, 95% CI [−0.000319, 0.000061]. The upper bound
  is about 0.4% of the baseline MSE in the main analysis. The sensitivity analyses show no improvement either.
- **Differences between datasets.** At the same accuracy, the pooled model puts Let It Wag!'s AUROC_f about 0.03
  below ImageNet's. A model trained on ImageNet predicts Let It Wag! AUROC_f 0.039 above what is observed. Adding
  the count increases the cross-dataset prediction error.

## 1. Setting

| Item | Value |
|---|---|
| Data | `bethgelab/Let-It-Wag` @ `e052bb4`, 290 classes × 450 images = 130,500 images; the hash of the label list matches the configuration |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, `open_clip_torch==3.2.0`, float32, Kaggle T4 (`ltl1603/concept-frequency-pilot-let-it-wag`, version 1) |
| Class names and prompts | As the authors @ `11ef009`: folder names without the `_bird`/`_flowers`/`_aircraft`/`_food` suffix, underscores kept; the 80 `let_it_wag_combined` templates |
| Count | `rampp0.7` (main, since with integrated 224/288 classes have count = 0) and integrated (sensitivity); looked up in every LAION-400M table of the authors |
| Image split, compared models, inference | As the ImageNet arm: A/B 225/225 images per class (seed 0), OLS `auroc_B ~ acc_A` against `+ log1p(count)`, 10-fold CV by class, 2,000-draw class bootstrap |

**Mapping.** With `rampp0.7`: 284 valid classes, 75 of them with count = 0. Five classes have conflicting counts
across tables (`English_Setter`, `Japanese_Chin`, `Scottish_Terrier`, `Shih_Tzu`, `Staffordshire_Bull_Terrier`) and
`stratified_texture` has no count; these six are dropped. With integrated: 288 valid classes (224 with count = 0),
`Shih_Tzu` conflicting.

## 2. Support per count group (`rampp0.7`)

| Count | Classes | Correct | Incorrect | Accuracy | Classes usable in half B | Pooled AUROC_f [95% CI] | Mean within-class AUROC_f |
|---|---:|---:|---:|---:|---:|---|---:|
| 0 | 75 | 9,876 | 23,874 | 29.3% | 74 | 0.721 [0.671, 0.765] | 0.594 |
| 1–61 | 67 | 8,267 | 21,883 | 27.4% | 61 | 0.720 [0.671, 0.762] | 0.588 |
| 63–1,077 | 71 | 11,550 | 20,400 | 36.2% | 67 | 0.737 [0.689, 0.779] | 0.659 |
| 1,091–8,864 | 71 | 12,028 | 19,922 | 37.6% | 70 | 0.785 [0.738, 0.825] | 0.659 |

- Accuracy and AUROC_f edge up with the count. But the count correlates weakly with accuracy (Spearman 0.15), whereas
  accuracy correlates strongly with within-class AUROC_f (0.76). Pooled AUROC_f is only descriptive.
- Twelve classes are dropped because half B is all incorrect. 6 classes have accuracy 0 over all 450 images.

## 3. Incremental predictive value (main result)

| Setting | Classes | Baseline MSE | MSE with count | ΔMSE [95% CI] | `log1p(count)` coefficient [95% CI] |
|---|---:|---:|---:|---|---|
| **Main:** acc_A → half-B AUROC_f, `rampp0.7`, MSP | 272 | 0.016114 | 0.016245 | −0.000132 [−0.000319, 0.000061] | 0.0020 [−0.0026, 0.0067] |
| A/B roles swapped | 275 | 0.015842 | 0.015693 | +0.000149 [−0.000320, 0.000619] | 0.0047 [−0.0003, 0.0096] |
| Count integrated | 276 | 0.015850 | 0.015925 | −0.000075 [−0.000277, 0.000086] | 0.0051 [−0.0047, 0.0150] |
| Margin score | 272 | 0.017251 | 0.017382 | −0.000131 [−0.000221, −0.000036] | 0.0006 [−0.0043, 0.0056] |
| Baseline with acc_A² | 272 | 0.016137 | 0.016258 | −0.000121 [−0.000322, 0.000081] | 0.0021 [−0.0025, 0.0068] |

A positive ΔMSE means the count helps prediction. No setting has a CI above 0; with the margin score, adding the
count even makes prediction slightly worse.

**Out-of-sample variance.** The variance of half-B AUROC_f is 0.0363. The accuracy model explains 56% of the
out-of-sample variance. This value depends on how images are split to measure per-class accuracy and AUROC_f.

## 4. Differences between datasets (advisor's requirement 3)

| Analysis | Classes | ΔMSE [95% CI] | Notes |
|---|---:|---|---|
| ImageNet + Let It Wag! pooled, with a dataset indicator, `rampp0.7` | 1,250 | −0.000029 [−0.000054, −0.000004] | Dataset coefficient −0.030: at the same accuracy, Let It Wag!'s AUROC_f is 0.03 lower |
| Pooled, integrated count | 1,254 | −0.000013 [−0.000063, 0.000034] | Dataset coefficient −0.029 |
| Fit on ImageNet, evaluate on Let It Wag!, `rampp0.7` | 272 | −0.000657 [−0.000910, −0.000429] | The baseline overpredicts by 0.039 |
| Fit on ImageNet, evaluate on Let It Wag!, integrated | 276 | −0.000381 [−0.000534, −0.000236] | Overpredicts by 0.038 |

The relation between accuracy and AUROC_f does not carry over unchanged from one dataset to the other: Let It Wag!
(new images, rare concepts, many fine-grained classes) has a lower AUROC_f at the same accuracy. The count does not
make up for this difference and even worsens cross-dataset prediction.

## 5. The advisor's pilot requirements

| Requirement | Result |
|---|---|
| 1. Check the published data and counts (ImageNet, Let It Wag!) | Done for both. Accuracy matches the published values (60.24% against 60.238%; 32.904% against 32.888%). Count matching: ImageNet 1,000/1,000 classes; Let It Wag! 284/290 (`rampp0.7`), with the conflicting or missing classes listed |
| 2. Enough correct and incorrect predictions per frequency group for AUROC_f | Enough for both. Let It Wag!: more than 8,000 correct and 19,000 incorrect predictions per group, split-half reliability 0.89 |
| 3. Confounders | Accuracy on a separate half of the images as a partial stand-in for class difficulty, plus checks with acc² and two count estimators. OpenCLIP LAION-400M to match the corpus. A dataset indicator in the pooled model and a cross-dataset prediction check. For OpenAI CLIP and SigLIP 2, LAION-400M counts are a proxy. |

## 6. Recommendations

1. **This question is not a priority as a main study.** The CI of the main analysis contains 0 on both datasets. The
   result is exploratory out-of-sample evidence in the settings tried; it is not part of the E1 paper.
2. **What may still be worth a look.** The AUROC_f variance left after the accuracy model and the difference between
   datasets (−0.03 at the same accuracy) may point to explanatory variables other than class-level frequency, such as
   fine-grained difficulty or the distance between candidate classes.
3. **For Dollar Street:** as the advisor noted, a class-level count cannot explain differences in appearance *within*
   a class. E1 shows that the L1 errors lie in exactly such variants (open-fire stoves, oil lamps).

## Provenance

- Tables: [`analysis/01_class_table.csv`](analysis/01_class_table.csv),
  [`02_support_by_count_group.csv`](analysis/02_support_by_count_group.csv),
  [`03_incremental_value.csv`](analysis/03_incremental_value.csv),
  [`05_cross_dataset.csv`](analysis/05_cross_dataset.csv), [`summary.json`](analysis/summary.json).
- Per-image predictions, embeddings and `run.json`: output of Kaggle `ltl1603/concept-frequency-pilot-let-it-wag`
  version 1, local copy in `outputs/concept-frequency/liw-v1/` (with `mapping.csv` and `mapping_report.json`).
- No deviation from `config_liw.json`. The 300-image trial only checked the code and is not used in the analysis.
