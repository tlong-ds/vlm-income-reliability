# E1 · Synthesis report

**Selective reliability of zero-shot VLMs when moving from high-income (L4) to low-income (L1) households on Dollar Street**

> **Status 02/12/2026.** Synthesis of the three RQ reports, plus the continuous-income analysis
> and the label audit (VLM screening, human decision). [IEEE paper](../../paper/e1-ieee/main.pdf) ·
> [Supplement with attachments](../../paper/e1-ieee/supplement.pdf). E1 numbers come from the Kaggle v4 run on snapshot
> `c9bdfa100011`, protocol Draft 2, variant `all` unless stated otherwise. Source reports:
> [RQ1](../2026-11-29__exploratory__e1-rq1/report.md) ·
> [RQ2](../2026-12-01__exploratory__e1-rq4/analysis/report.md) (folder named `rq4`) ·
> [RQ3](../2026-11-30__exploratory__e1-rq3/report.md) ·
> [Continuous income](../2026-12-01__exploratory__e1-income-continuous/) ·
> [Label audit](../2026-12-01__exploratory__e1-label-audit/report.md) ·
> [Refitted CIs](../2026-12-02__exploratory__e1-calibration-bootstrap/report.md) ·
> [E-AURC](../2026-12-02__exploratory__e1-eaurc/report.md) ·
> concept-frequency pilot: [ImageNet](../2026-12-01__exploratory__concept-frequency-pilot/report.md),
> [Let It Wag!](../2026-12-02__exploratory__concept-frequency-liw/report.md),
> [proxy on the E1 checkpoints](../2026-12-02__exploratory__concept-frequency-proxy/report.md).

## Summary

On the same 5,171 Dollar Street images and two checkpoints (CLIP ViT-L/14, SigLIP 2 B/16):

- **Accuracy** falls by about 35–37 percentage points from L4-test to L1.
- **Error ranking (RQ1).** MSP's AUROC_f is lower on L1: −0.115 with CLIP and −0.125 with SigLIP 2. Both 95% household CIs are below 0.
- **Threshold transfer (RQ2).** The threshold chosen on L4-calib for 80% coverage keeps only 43–46% of L1 images. The risk among those kept rises from about 1% to 16–18%.
- **Robustness (RQ3).** The pooled gap stays negative after the metadata filter, the restriction to the 15 shared classes and the label audit. With the label audit and class standardisation combined, each model keeps 6 classes. The CI contains 0 for CLIP and is below 0 for SigLIP 2.
- **Continuous income.** The confidence × log2(income) interaction is positive for both models: +0.163 [0.106, 0.225] with CLIP
  and +0.153 [0.091, 0.218] with SigLIP 2. When income doubles, the slope between standardised MSP and the log-odds of a correct prediction rises by these coefficients.
- **Labels.** Two VLMs screened 1,101 images and a person decided all 326 flagged images. The reviewer excluded 22% of L1 images against 3%
  of L4-test images. After the audit the AUROC_f gap is still −0.104 [−0.154, −0.054] (CLIP) and
  −0.141 [−0.193, −0.089] (SigLIP 2).
- **Scope.** The results are exploratory. Draft 2 inherits the income cut-offs, image source and class map from Gate A, which already covered all 38 L1 households.
- **After the course (concept frequency).** The pilot on ImageNet and Let It Wag! shows no incremental predictive value of LAION-400M counts beyond per-class accuracy in the settings tried. This question should not become a main study (section 9).

## 1. Research questions

From [proposal v3](../../docs/proposal/v3.md):

- **RQ1 · Error ranking.** Is the AUROC_f of confidence lower on L1 households than on L4? How much of the gap
  remains after the label audit, class control and household-cluster inference? Is the result consistent across
  checkpoints?
- **RQ2 · Threshold transfer.** Does an abstention threshold chosen on L4 keep its risk and coverage on L1?
- **RQ3 · Robustness.** How much do the estimates change after label filtering and class-composition control?
  How far do the confidence intervals allow conclusions?

## 2. Data and protocol

| Component | Setting |
|---|---|
| Data | Dollar Street `images_v2.csv` (sha256 `8ad3e162…`), original images from HF `iamshnoo/dollarstreet` @ `57026cad` |
| Classes | 19 topics mapped to 17 classes by the Gate A class map ([CHANGELOG](../../protocol/CHANGELOG.md)). Reviewed again on 02/12: 18 mappings correct, `boat` has no L1/L4-test image ([label-audit report](../2026-12-01__exploratory__e1-label-audit/report.md), section 5) |
| Income levels | Estimated monthly consumption per adult equivalent, in purchasing-power-adjusted USD. The cut-offs 60 / 240 / 960 split L1–L4, with L4 ≥ 960. [Dollar Street, §4.2](https://proceedings.neurips.cc/paper_files/paper/2022/file/5474d9d43c0519aa176276ff2c1ca528-Paper-Datasets_and_Benchmarks.pdf#page=5) |
| L4 roles | Split by household into dev (temperature fit), calib (threshold choice) and test (comparison), stratified by region, seed 20261124 |
| Cohort | 5,210 IDs / 396 households → **5,171 images** after content deduplication (12 copies with the same household and label dropped, and 27 IDs in 13 groups with conflicting labels) |
| Models | `openai/clip-vit-large-patch14` @ `32bd6428`; `google/siglip2-base-patch16-224` @ `75de2d55` |
| Prompts | Ensemble of three English templates: "a photo of a {label}.", "a picture of a {label}.", "an image of a {label}." |
| Score | MSP = max softmax(logits / T), T fitted on L4-dev: 1.0 (CLIP) and 0.75 (SigLIP 2) |
| Threshold | 80% target coverage on L4-calib, separately for each checkpoint |
| Inference | L1 − L4-test gap, 95% CI from a 2,000-draw household bootstrap, seed 0. CIs are conditional on the fitted T and threshold |

### Data composition of the two main groups

| Group | Images | Households | Countries | Classes | Images before deduplication | `multi_topic` flags | Errors (CLIP / SigLIP 2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| L1 | 415 | 38 | 15 | 15 | 415 | 3 | 179 / 185 |
| L4-test | 678 | 48 | 23 | 16 | 686 | 10 | 53 / 54 |

L2 has 31 countries, L3 37, L4-dev 23 and L4-calib 27. The two countries with households in both L1 and L4-test are
India (3 households / 38 images against 8 households / 113 images) and Tanzania (1 household in each group). This
support is only enough for description. See the [class composition by group](../2026-11-30__exploratory__e1-rq3/analysis/06_class_support_long.csv)
and the [CIs by group](../../outputs/e1-audit/human/analysis/summary.csv).

L1 loses no image in deduplication. The class `car` appears only in L4-test. Details for L2, L3, L4-dev and L4-calib
are in the RQ3 report, sections 2.2–2.3.

## 3. RQ1 · Accuracy and error ranking

| Model | Metric | L4-test | L1 | L1 − L4-test | 95% CI |
|---|---|---:|---:|---:|---:|
| CLIP ViT-L/14 | Accuracy | 92.2% | 56.9% | −35.3 pp | [−40.2, −30.3] |
| CLIP ViT-L/14 | AUROC_f | 0.940 | 0.825 | −0.115 | [−0.161, −0.073] |
| SigLIP 2 B/16 | Accuracy | 92.0% | 55.4% | −36.6 pp | [−41.5, −31.6] |
| SigLIP 2 B/16 | AUROC_f | 0.915 | 0.791 | −0.125 | [−0.173, −0.071] |

L4-test: 678 images, 48 households, 625 correct / 53 incorrect (CLIP) and 624 / 54 (SigLIP 2). L1: 415 images, 38
households, 236 / 179 (CLIP) and 230 / 185 (SigLIP 2). Every gap has 2,000/2,000 valid bootstrap draws.

**Interpretation.** Accuracy and error ranking are separate measures. Accuracy falls sharply on L1. In addition, MSP
separates correct from incorrect predictions less well on L1: a correct prediction has higher confidence than an
incorrect one with probability about 0.79–0.83 on L1, against 0.92–0.94 on L4-test. Both CIs exclude 0 and values
near 0, so the data show an **error-ranking degradation** on the households studied. The two checkpoints share the
images and households. Leaving out one L1 or L4-test household at a time keeps the AUROC_f gap between −0.120 and
−0.107 (CLIP) and −0.137 and −0.114 (SigLIP 2), with the fitted temperature held fixed.

**AUGRC and other scores** (variant `all`, pooled classes; numbers from the `gaps.csv` of the joint analysis):

| Score | ΔAUROC_f CLIP | ΔAUROC_f SigLIP 2 | ΔAUGRC CLIP | ΔAUGRC SigLIP 2 |
|---|---|---|---|---|
| MSP (main) | −0.115 [−0.161, −0.073] | −0.125 [−0.173, −0.071] | +0.129 [0.105, 0.152] | +0.142 [0.118, 0.164] |
| Entropy | −0.102 [−0.150, −0.059] | −0.131 [−0.182, −0.074] | +0.127 [0.104, 0.150] | +0.143 [0.119, 0.165] |
| Margin (cosine top-1 − top-2) | −0.126 [−0.172, −0.083] | −0.118 [−0.167, −0.064] | +0.131 [0.108, 0.155] | +0.142 [0.118, 0.165] |
| PID (inverse of disagreement between templates) | −0.091 [−0.145, −0.041] | −0.107 [−0.168, −0.040] | +0.135 [0.111, 0.158] | +0.146 [0.120, 0.169] |
| Agreement (share of templates matching the ensemble) | −0.030 [−0.100, 0.035] | −0.028 [−0.089, 0.027] | +0.165 [0.138, 0.191] | +0.174 [0.151, 0.197] |

MSP's AUGRC: 0.007 → 0.136 (CLIP) and 0.009 → 0.151 (SigLIP 2) from L4-test to L1. For agreement the CI contains 0,
so there is **not enough evidence** either way about a gap; this score has only four values (three templates) and
ranks errors poorly in every group (AUROC_f 0.56–0.61, L4 included).

## 4. RQ2 · Abstention threshold transfer

MSP threshold chosen on L4-calib for 80% target coverage: **0.8473** (CLIP) and **0.9215** (SigLIP 2).

| Model | Coverage L4-test → L1 | Δ coverage [95% CI] | Risk L4-test → L1 | Δ risk [95% CI] |
|---|---|---:|---|---:|
| CLIP ViT-L/14 | 0.798 → 0.460 | −0.338 [−0.396, −0.275] | 0.011 → 0.157 | +0.146 [0.094, 0.198] |
| SigLIP 2 B/16 | 0.796 → 0.434 | −0.363 [−0.413, −0.307] | 0.015 → 0.178 | +0.163 [0.107, 0.217] |

Risk at matched coverage (achieved coverage off by at most 0.001):

| Model | Coverage | L4-test risk | L1 risk |
|---|---:|---:|---:|
| CLIP ViT-L/14 | 0.5 / 0.7 / 0.9 | 0.000 / 0.004 / 0.028 | 0.179 / 0.293 / 0.399 |
| SigLIP 2 B/16 | 0.5 / 0.7 / 0.9 | 0.003 / 0.002 / 0.041 | 0.213 / 0.334 / 0.402 |

![Risk by coverage, MSP, all/pooled](../2026-12-01__exploratory__e1-rq4/analysis/risk_coverage_grid.png)

**Interpretation.** At the same source threshold, L1 coverage falls by almost half and the error rate among the
predictions kept is about 12–14 times higher. The base error rate rises from about 8% to 43–45%. The fall in
AUROC_f is separate evidence about error ranking. At about 50% coverage, L1 risk is 18–21% and L4-test risk near 0.

**All three thresholds fixed in the protocol, applied to every income level** (risk, coverage in brackets; variant `all`, MSP):

| Rule (threshold) | L4-test | L3 | L2 | L1 |
|---|---|---|---|---|
| CLIP · coverage 80% (0.847) | 0.011 (0.80) | 0.026 (0.67) | 0.083 (0.56) | 0.157 (0.46) |
| CLIP · coverage 50% (0.987) | 0.000 (0.50) | 0.000 (0.29) | 0.009 (0.18) | 0.015 (0.16) |
| CLIP · risk 20% (0.316) | 0.076 (0.99) | 0.144 (0.99) | 0.256 (0.98) | 0.419 (0.95) |
| SigLIP 2 · coverage 80% (0.922) | 0.015 (0.80) | 0.026 (0.70) | 0.074 (0.57) | 0.178 (0.43) |
| SigLIP 2 · coverage 50% (0.997) | 0.003 (0.49) | 0.006 (0.36) | 0.031 (0.24) | 0.039 (0.18) |
| SigLIP 2 · risk 20% (0.305) | 0.080 (1.00) | 0.134 (1.00) | 0.251 (0.98) | 0.437 (0.98) |

- The strict threshold (coverage 50%) keeps L1 risk at 1.5–3.9% but answers only 16–18% of L1 images.
- The rule that picks the threshold with empirical risk ≤ 20% on L4-calib keeps 95–98% of L1 images, with an observed
  risk of 42–44%.
- Risk at the main threshold rises steadily across income levels for both models.
- **Descriptive decomposition with E-AURC.** The rise in E-AURC is 40% [34%, 46%] of the total rise in AURC with CLIP
  and 45% [37%, 52%] with SigLIP 2. The rest is the rise of AURC under a perfect ordering. E-AURC changes with both the
  error rate and the ranking quality ([report](../2026-12-02__exploratory__e1-eaurc/report.md)).
- Pooling all 3,805 evaluation images (L1–L3 and L4-test), the main threshold keeps 63–65% of the images with a risk of
  only 4.9% (CLIP) and 4.8% (SigLIP 2): the pooled figure hides the 16–18% on L1, so risk must be reported per group.

**Errors by class on L1** (variant `all`): CLIP is right on 7% of `light_fixture`, 11% of `plate_of_food`, 18% of
`spices`, 23% of `light_switch` and 34% of `stove`. Every `stove` image CLIP gets wrong is predicted as `cooking_pot`
(23 images); `light_fixture` is often predicted as `stove` (18), `plate_of_food` as `cooking_pot` (14). Errors with
MSP ≥ 0.9: L1 has 21 (CLIP) and 39 (SigLIP 2) among 415 images, L4-test 3 and 11 among 678 images, about 6–11 times
more per image.

## 5. RQ3 · Robustness to label filtering and class composition

L1 − L4-test AUROC_f gap, MSP:

| Setting | CLIP ViT-L/14 | SigLIP 2 B/16 |
|---|---:|---:|
| `all` / pooled | −0.115 [−0.161, −0.073] | −0.125 [−0.173, −0.071] |
| Metadata filter / pooled | −0.122 [−0.169, −0.079] | −0.146 [−0.192, −0.098] |
| Metadata filter / 15 shared classes | −0.120 [−0.167, −0.077] | −0.142 [−0.189, −0.094] |
| Metadata filter / class standardisation | −0.146 [−0.270, −0.055], 8 classes | −0.235 [−0.356, −0.130], 7 classes |
| Metadata filter + label audit (human decision) / pooled | −0.104 [−0.154, −0.054] | −0.141 [−0.193, −0.089] |
| Metadata filter + label audit / class standardisation | −0.115 [−0.252, +0.001], 6 classes | −0.193 [−0.346, −0.063], 6 classes |
| `all` / pooled, without class `light_fixture` (post hoc) | −0.113 [−0.157, −0.069] | −0.108 [−0.164, −0.051] |
| `all` / pooled, "light source" prompt (post hoc) | −0.110 [−0.157, −0.067] | −0.108 [−0.153, −0.057] |

- **The metadata filter** (`multi_topic` flag) removes 71 images (1.4%), of which L1 loses only 3. The removed
  L4-test images have a high error rate, so L4-test AUROC_f rises and the gap widens by 0.008 (CLIP) and 0.021
  (SigLIP 2). Direction and significance do not change.
- **Class composition.** Restricting to shared classes changes the gap by less than 0.004. Standardisation averages
  within-class AUROC_f weighted by the pooled image count of both groups, over classes with at least two correct and
  two incorrect predictions in each group. After the audit, the CLIP CI is compatible with both a gap near 0 and a
  large drop. The SigLIP 2 CI stays negative on the classes with enough support. When a class loses all its correct or
  all its incorrect predictions in a bootstrap draw, the weights are renormalised over the remaining classes. The two
  groups have different class sets in 739/2,000 CLIP draws and 723/2,000 SigLIP 2 draws. This is a sensitivity
  analysis on narrow support.
- **L1 errors concentrate in a few classes.** The four classes with the most errors account for 64% of CLIP's L1
  errors (`light_fixture`, `spices`, `stove`, `plate_of_food`) and 59% of SigLIP 2's. The errors spread over many
  households: for example, 34/35 L1 households with `light_fixture` images have a CLIP error.
- **By income level**, the gap shrinks from L1 to L3 (SigLIP 2 after filtering: −0.146 / −0.104 / −0.040). For CLIP,
  L1 and L2 are equal (−0.122). The conclusion for SigLIP 2 on L3 depends on the filter, since the CI of the `all`
  variant contains 0.
- **Leaving out one class at a time** (post hoc): the gap lies in [−0.150, −0.083] for CLIP and [−0.167, −0.094] for
  SigLIP 2, and every CI excludes 0.
- **Continuous income.** On the 299 evaluation households, the interaction of standardised MSP × log2(income) is
  +0.163 [0.106, 0.225] (CLIP) and +0.153 [0.091, 0.218] (SigLIP 2). An exploratory analysis on all 396 households with
  the cosine margin also gives positive coefficients (+0.321 and +0.273). AUROC_f over five income groups tends to rise,
  with some movement between adjacent groups. [Details](../2026-12-01__exploratory__e1-income-continuous/report.md)

The RQ3 appendix recomputes AUROC_f from the embeddings with `softmax(logits / T)`: all 16 values of the two models
match `gaps.csv` to 4 digits.

## 6. Label audit: double screening and adjudication

Details: [label-audit report](../2026-12-01__exploratory__e1-label-audit/report.md). The result is **not** written to
`protocol/dollarstreet/label_audit.csv`; the `audited` variant in the RQ reports is still only the metadata filter.

- **Screening:** Qwen2.5-VL-7B and InternVL3-8B, from families other than CLIP and SigLIP, rated all 1,101 L1 and
  L4-test images with the 5-flag rubric. The models saw the image, the candidate label and the original topic, but not
  the income group or the E1 predictions.
- **Decision:** Long reviewed all 326 images flagged by at least one model (218 L1, 108 L4-test) on the offline review
  page. The page shows neither the group nor the model flags, the order is shuffled, and the class name comes with its
  topic definition. The reviewer's flag is final. The 773 images both models rated `ok` were kept.
- **Result:** 91/415 L1 images (22%) and 20/678 L4-test images (3%) excluded. The reviewer rejected 215/326 model flags,
  mostly because the models judged by the class name, for example oil lamps under the label "light fixture".
- **Consistency:** 21 images overlap with the 60-image sample reviewed earlier; the two reviews agree on 16/21. In the
  60-image sample, the reviewer flagged 2/12 L1 images and 0/27 L4-test images among those both models passed.
- **Sensitivity to labels.** The images excluded after adjudication hold 40% / 36% of CLIP's / SigLIP 2's L1 errors.
  Of those, 4 and 6 errors have MSP ≥ 0.9, against 17 and 33 on the remaining L1 images. With both the metadata filter
  and the audit, 323 L1 images and 648 L4-test images remain. The accuracy gap narrows while the pooled ranking gap
  stays negative. This comparison depends on which images the audit procedure detects and excludes.
- **Effect:** ΔAUROC_f −0.104 [−0.154, −0.054] (CLIP) and −0.141 [−0.193, −0.089] (SigLIP 2), against −0.122 and −0.146
  with the metadata filter only. ΔAccuracy becomes −0.270 and −0.307. Risk at the L4-calib threshold still rises by
  +0.120 [0.070, 0.170] and +0.151 [0.094, 0.206] in the analysis refitted after the metadata filter. Keeping the
  original temperature and threshold, the risk gap after the audit is still +12.6 [7.2, 18.1] and +14.5 [9.0, 19.8]
  percentage points. [Results with the threshold kept](../../paper/e1-ieee/supplement_checks.json)
- **The "light fixture" class:** prompting with the topic name "light source" keeps the gap at −0.110 and −0.108 (CI
  below 0), but lowers L4-test accuracy by 3 and 7 points because ceiling lamps are predicted as "light switch".

## 7. Limitations

1. **Observational design.** Country, region and photographic style change with income. India and Tanzania are the two
   countries with households in both L1 and L4-test, with low support in both groups. The gap describes the income
   groups studied.
2. **Uncertainty of the fitting step (checked).** The main CIs keep the temperature and threshold fixed. Refitting both
   in each bootstrap draw widens the CIs of the main comparisons by at most 17% and changes no conclusion
   ([report](../2026-12-02__exploratory__e1-calibration-bootstrap/report.md)).
3. **Few households.** L1 has only 38 households, so the AUROC_f CIs are about ±0.05.
4. **Narrow scope.** Two checkpoints and one English prompt set; all scores are computed post hoc from the same
   zero-shot logits.
5. **Labels.** Labels are Dollar Street topics mapped to 17 classes; a class map designed for low-income households
   could change the estimates.
6. **Origin of the design.** The income cut-offs, image source and class map come from the Gate A pilot on the same
   images; protocol Draft 2 is not frozen. The results are therefore exploratory.

## 8. Reproduction and provenance

- **Original run:** Kaggle v4, embeddings and analysis tables on Drive
  `vlm-data/results/e1/c9bdfa100011/kaggle-v4/` (detailed paths in the RQ1 report, section Provenance); the copy in the
  repository is `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/`.
- **CPU reproduction:**
  - 29/11, commit `722d8b1`: every main number matches within `1e-10`, at most 1.9e-4 off at one secondary CI bound.
  - 01/12, commit `c1c8dae`: `vlm-probe analyze` rerun from the Drive embeddings matches 1,080/1,080 rows of `gaps.csv`. About 1 minute on an M1 Pro.
  - 02/12: the same check repeated with `e1_cpu_verify.py`. Identical result: 246 cells off by more than `1e-10`, the
    largest 0.0001896, none in the main L1–L4 comparison. Results in `outputs/e1-cpu-verification/`.
- **Table and figure scripts:** `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py` (RQ2),
  `experiments/e1_core/workflows/sensitivity_analysis.py` (RQ3). The whole paper is recomputed by
  `bash scripts/run_all.sh paper`.

## 9. After the course: the concept-frequency pilot

The advisor asked for a feasibility pilot before choosing concept frequency as the main research direction after the
course. The question: **does how often a concept appears in the pretraining data help predict within-class AUROC_f once
the class's accuracy is known?** The IEEE paper summarises the result. Section S3 of the
[supplement](../../paper/e1-ieee/supplement.pdf) gives the pilot's data, result tables and sensitivity analyses.

**Design.** The checkpoint whose concepts Udandarao et al. counted: OpenCLIP ViT-B/32 trained on LAION-400M. For the
two E1 checkpoints, the team uses LAION-400M counts as a proxy in a sensitivity analysis. Each class's images are split
in two: one half to estimate accuracy, the other to compute AUROC_f. The accuracy-only model is then compared out of
sample (10-fold CV by class) with the model that adds `log1p(count)`. Each dataset's configuration was fixed before
inference.

| Advisor's requirement | ImageNet-1k val (50 images/class) | Let It Wag! (450 images/class) |
|---|---|---|
| 1. Published data and counts | Accuracy 60.24% reproduced (published 60.238%); counts matched for 1,000/1,000 classes | 32.904% reproduced (published 32.888%); counts matched for 284/290 classes, 6 conflicting or missing classes dropped |
| 2. Enough correct/incorrect predictions per frequency group | 7,090–8,140 correct, 4,360–5,610 incorrect per group. 978 classes usable, split-half AUROC_f correlation 0.61 | 8,267–12,028 correct, 19,922–23,874 incorrect per group. 272 classes usable, correlation 0.89 |
| 3. Confounders | Accuracy on a separate half of the images as a partial stand-in for class difficulty. Further checks with acc², another estimator and a corpus-matched checkpoint | The same checks plus a comparison across datasets. At the same accuracy, AUROC_f is about 0.03 below ImageNet |
| **Incremental predictive value of the count** | ΔMSE −0.000007 [−0.000075, 0.000056] | ΔMSE −0.000132 [−0.000319, 0.000061] |

**Reading the results.**
- The CIs of both main analyses contain 0 and no sensitivity setting shows incremental predictive value. When predicting
  from ImageNet to Let It Wag!, adding the count increases the prediction error.
- The accuracy baseline explains 56% of the out-of-sample variance on Let It Wag!. The pilot only assesses the
  improvement from adding `log1p(count)` to that model.
- **Link with E1.** The L1 errors lie *within* classes: a stove that is an open fire with a pot on it, a light source
  that is an oil lamp. A class-level count cannot tell these visual variants apart, as the advisor noted in saying that
  Dollar Street should only be a case study.

**Check on the two E1 checkpoints themselves** ([proxy report](../2026-12-02__exploratory__concept-frequency-proxy/report.md)).
The training data of OpenAI CLIP (WIT) and SigLIP 2 (WebLI) are not public, so LAION-400M counts can only serve as a
proxy. The result holds: no CI lies above 0 (ImageNet: CLIP −0.000077 [−0.000115, −0.000038], SigLIP 2 −0.000002
[−0.000140, 0.000142]; Let It Wag!: CLIP −0.000067 [−0.000141, −0.000001], SigLIP 2 +0.000106 [−0.000328, 0.000496]).
SigLIP 2 needs the text normalisation of the official SigLIP code (lower case, `_` and punctuation removed); without it,
accuracy on Let It Wag! drops to 15%.

**Decision.** The data are enough to run the pilot. The current evidence shows no incremental predictive value of the
count in the settings tried, so this question is not a priority as a main study.

## 10. Conclusion

On the Dollar Street cohort studied, both zero-shot VLMs have lower accuracy and AUROC_f on L1 than on L4-test. The
threshold chosen on L4-calib gives lower coverage and higher selective risk on L1. The pooled ranking gap stays negative
after the metadata filter and the label audit (−0.104 and −0.141). With the label audit and class standardisation
together, the evidence for CLIP is not clear enough, while SigLIP 2 keeps a negative gap on the six classes with enough
support. The results are exploratory and rest on the same households. Broader confirmation needs new households and
better geographic overlap.
