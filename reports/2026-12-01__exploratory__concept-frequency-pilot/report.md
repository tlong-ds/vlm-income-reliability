# Concept-frequency pilot · ImageNet-1k × OpenCLIP ViT-B/32 (LAION-400M)

> **Question.** Does concept frequency in pretraining help predict how well confidence separates correct from
> incorrect predictions (within-class AUROC_f) **once per-class accuracy is known**?
> This is an exploratory pilot for the paper track after the course, not part of the E1 submission.
> Design fixed before the run: [`config.json`](../../experiments/concept_frequency/config.json) ·
> [README and deviations](../../experiments/concept_frequency/README.md).

## Summary

- **The authors' setting is reproduced.** Accuracy 60.24% on 50,000 images, against 60.238% published.
  Per-class accuracy correlates 0.9998 with the published table; 954/1,000 classes match exactly.
- **No incremental predictive value of frequency.** Adding `log1p(count)` to the accuracy-only model gives an
  out-of-sample ΔMSE of −0.000007, 95% CI [−0.000075, 0.000056]. All four sensitivity analyses also have CIs that
  contain 0.
- **Per-class accuracy is predictive.** The baseline model explains 39% of the out-of-sample variance. The split-half
  AUROC_f correlation is 0.61.
- **Decision.** The data and support are enough to run the pilot on ImageNet. The current results do not support
  extending the study with this design (section 5).

## 1. Setting

| Item | Value |
|---|---|
| Data | ImageNet-1k validation, 50,000 images, 50 per class, 1,000 candidate classes. Original ILSVRC2012 JPEGs from the Kaggle competition data |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, as in the authors' `zero_shot_eval.py` @ `11ef009` |
| Prompts | The 80 OpenAI templates, class names from the authors' list |
| Count | LAION-400M `integrated_tlemmatized_i0.7` (main, 184 classes with count = 0), `rampp0.7` (sensitivity, 33 classes with count = 0) |
| Score | MSP (main), cosine margin (sensitivity) |
| Image split | Per class: 25 images A to estimate accuracy, 25 images B for within-class AUROC_f, seed 0 |
| Compared models | OLS `auroc_B ~ acc_A` against `auroc_B ~ acc_A + log1p(count)`, 10-fold CV by class, same folds for both models |
| Inference | 2,000-draw class bootstrap CIs. For ΔMSE, the differences in error over the computed out-of-fold predictions are resampled. |
| Run | Kaggle T4, torch 2.11, open_clip 3.2.0 (`ltl1603/concept-frequency-pilot-imagenet`, version 5); analysis on a CPU |

## 2. Support per count group

Four groups near the count quartiles, with tied counts in the same group. The split matches the expected support
table of the proposal.

| Count | Classes | Correct | Incorrect | Accuracy | Classes with both (50 images) | Classes usable in half B | Pooled AUROC_f [95% CI] | Mean within-class AUROC_f |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 0–5 | 254 | 7,090 | 5,610 | 55.8% | 249 | 245 | 0.805 [0.786, 0.822] | 0.767 |
| 6–358 | 246 | 7,095 | 5,205 | 57.7% | 245 | 243 | 0.797 [0.778, 0.813] | 0.765 |
| 362–4,256 | 250 | 7,795 | 4,705 | 62.4% | 247 | 243 | 0.819 [0.803, 0.834] | 0.791 |
| 4,308–500,147 | 250 | 8,140 | 4,360 | 65.1% | 249 | 247 | 0.826 [0.812, 0.840] | 0.808 |

Accuracy and mean within-class AUROC_f both rise slightly with the count. Pooled AUROC_f is only descriptive,
because the score scale can differ between classes. The count correlates weakly with accuracy (Spearman 0.15),
whereas accuracy correlates strongly with within-class AUROC_f (0.72).

22 classes are left out of the main analysis because half B lacks either correct or incorrect predictions: 9 / 3 /
7 / 3 classes across the four count groups. Most are all correct (14) or all incorrect (8), and they are not
concentrated in any count group.

## 3. Incremental predictive value (main result)

| Setting | Classes | Baseline MSE | MSE with count | ΔMSE [95% CI] | `log1p(count)` coefficient [95% CI] |
|---|---:|---:|---:|---|---|
| **Main:** acc_A → half-B AUROC_f, integrated, MSP | 978 | 0.015849 | 0.015856 | −0.000007 [−0.000075, 0.000056] | −0.0011 [−0.0032, 0.0012] |
| A/B roles swapped | 974 | 0.015679 | 0.015689 | −0.000010 [−0.000088, 0.000065] | 0.0013 [−0.0009, 0.0034] |
| Count `rampp0.7` | 978 | 0.015849 | 0.015858 | −0.000009 [−0.000075, 0.000058] | −0.0012 [−0.0035, 0.0012] |
| Margin score | 978 | 0.016809 | 0.016828 | −0.000018 [−0.000049, 0.000013] | −0.0004 [−0.0026, 0.0020] |
| Baseline with acc_A² | 978 | 0.015709 | 0.015715 | −0.000006 [−0.000074, 0.000056] | −0.0011 [−0.0032, 0.0011] |

A positive ΔMSE means the count helps prediction. Every confidence interval contains 0 and is narrow: the upper bound
corresponds to an improvement of at most about 0.4% of the baseline MSE. The `log1p(count)` coefficient changes sign
between settings. An e-fold increase in count corresponds to a change in AUROC_f below 0.004.

**Prediction ceiling.** The variance of within-class AUROC_f in half B is 0.0261. Accuracy alone explains 39% of the
out-of-sample variance. The AUROC_f correlation between the two halves of the same class is 0.61 (Spearman 0.56). So
the predictable share of the variance is limited by the noise of having only 25 images per class, and accuracy
already takes about two thirds of it.

## 4. Reading the results

On ImageNet with OpenCLIP ViT-B/32 LAION-400M, there is no evidence that adding `log1p(count)` improves the
prediction of AUROC_f beyond the model with per-class accuracy. The upper CI bound is about 0.4% of the baseline MSE
over the computed out-of-fold predictions. The scope of this reading depends on the design.

- One checkpoint and one dataset only. ImageNet mostly has common concepts; only 18% of classes have count = 0 under
  the main estimator.
- The count enters as a linear `log1p` term in OLS. Thresholds or non-linear effects at very low counts are not
  tested separately.
- The baseline uses accuracy estimated on 25 images. Measurement error in accuracy can make variables correlated with
  it, the count included, look useful. Accuracy is also only a partial stand-in for class difficulty.
- The count is estimated from concept names. Counting error attenuates every association with the count.
- The QuickGELU activation mismatch is inherited from the authors' setting and kept so that accuracy matches the
  published table.

## 5. Recommendations

1. **ImageNet.** The out-of-sample evidence shows no incremental predictive value of the count under the current
   design.
2. **Let It Wag!** (done on 02/12, [report](../2026-12-02__exploratory__concept-frequency-liw/report.md): also
   negative, ΔMSE −0.000132 [−0.000319, 0.000061]) is the remaining meaningful test. There 224/288 classes have
   count = 0 under the integrated estimator, so the image-only estimator `rampp0.7` (75 classes with count = 0) has
   to be chosen and the mapping validated first. With 450 images per class, half B has more images, so the
   prediction ceiling is higher than on ImageNet.
3. **Change the question:** instead of AUROC_f, predict the gap between confidence and accuracy (calibration gap)
   from frequency. Or use frequency as a moderator of failure under distribution shift (Dollar Street).

## Provenance

- Tables: [`analysis/01_class_table.csv`](analysis/01_class_table.csv) (1,000 classes),
  [`02_support_by_count_group.csv`](analysis/02_support_by_count_group.csv),
  [`03_incremental_value.csv`](analysis/03_incremental_value.csv),
  [`04_excluded_by_group.csv`](analysis/04_excluded_by_group.csv), [`summary.json`](analysis/summary.json).
- Per-image predictions, embeddings and `run.json`: output of the Kaggle notebook
  `ltl1603/concept-frequency-pilot-imagenet` version 5, local copy in `outputs/concept-frequency/pilot-v1/`.
- Rerun the analysis: `uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py analyze --out outputs/concept-frequency/pilot-v1 --report <folder>`.
