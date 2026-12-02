# Feasibility of the concept-frequency question

> Does pretraining concept frequency predict confidence-based failure detection beyond its association with zero-shot classification accuracy?

This is the paper track after the CV course. The first E1 run was handed to the team before the
pilot ran. The method and checkpoint of Udandarao et al. (NeurIPS 2024) are the starting point for
the link with accuracy. Whether frequency adds predictive value is the team's next question.
[Paper](https://arxiv.org/abs/2404.04125).

## Inventory before inference

Data checked at commit `11ef009f9d0d9c0d190b4ede58e07d378ef79d32` of the authors' repository. The
configuration `backboneViT-B-32_pretrainedlaion400m` is OpenCLIP ViT-B/32, `laion400m_e32`. The
tables use lemmatised captions and the RAM++ image tagger to estimate concept counts on LAION-400M.
A 0 means the counting method found no instance of the concept. The two E1 checkpoints are OpenAI
CLIP and Google SigLIP 2; LAION-400M counts are only a proxy for them.
[Checkpoint selection code](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/src/zero_shot_eval.py).

| Dataset | Verified | Still missing |
|---|---|---|
| ImageNet-1k validation | The LAION-400M integrated, lemmatised, `i0.7` count table matches 1,000/1,000 classes by name with the published accuracy. The metadata has 184 zero counts. | Confirm access to the validation images, match WNIDs with the published names and run inference that saves per-image scores. |
| Let It Wag! | The dataset card lists 290 classes, 130,500 images, about 4.91 GB to download. The script balances 450 images per class. From the authors' count tables with the same estimator and corpus, normalising case, spaces and underscores gives a first match of 288/290 accuracy names with a consistent integrated count. | Validate the concept ID ↔ label ID match of the HF copy, including suffixes such as `_bird` or `_aircraft`. With the integrated estimator, `stratified_texture` has no match and `Shih_Tzu` has two counts (121 and 2,708). |

Sources of the inventory: [ImageNet counts](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts/imagenet_laion400m_integrated_tlemmatized_i0.7_search_counts.json),
[the original count tables](https://github.com/bethgelab/frequency_determines_performance/tree/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts),
[ImageNet accuracy](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/zero_shot_evaluations/imagenet_ensemble_results.json),
[ImageNet validation images](https://www.image-net.org/challenges/LSVRC/2012/2012-downloads.php),
[Let It Wag! dataset card](https://huggingface.co/datasets/bethgelab/let-it-wag),
[Let It Wag! accuracy](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/let_it_wag_datasets/evaluations/let_it_wag_ensemble_results.json)
and [the balancing script](https://github.com/bethgelab/frequency_determines_performance/blob/11ef009f9d0d9c0d190b4ede58e07d378ef79d32/let_it_wag_datasets/class_balance_let_it_wag_datasets.py).

### Correct and incorrect support from the published results

ImageNet-1k validation has 50 images per class. The checkpoint's per-class accuracy converts to
counts of correct and incorrect images. Classes are split into four groups near the count quartiles,
with tied counts kept in the same group. This is the expected support for the whole validation
split.

| Estimated count | Classes | Correct | Incorrect | Classes with both |
|---|---:|---:|---:|---:|
| 0–5 | 254 | 7,088 | 5,612 | 249 |
| 6–358 | 246 | 7,099 | 5,201 | 245 |
| 362–4,256 | 250 | 7,791 | 4,709 | 247 |
| 4,308–500,147 | 250 | 8,141 | 4,359 | 249 |

For Let It Wag!, the published accuracy over 290 classes fits a denominator of 450 images per class.
That gives 42,919 correct and 87,581 incorrect predictions over the benchmark. Of the 288 classes
matched with the integrated estimator, **224 have count = 0**, so four frequency groups would lose
resolution at the low end. The image-tag-only estimator (`rampp0.7`) gives 284 consistently matched
classes and 75 zero counts. The two first matches give the support below. This difference makes the
choice of estimator and the validation of the mapping the core of the Let It Wag! pilot.

| Estimator, count | Classes | Correct | Incorrect |
|---|---:|---:|---:|
| Integrated, 0 | 224 | 29,683 | 71,117 |
| Integrated, >0 | 64 | 12,766 | 16,034 |
| Image-only, 0 | 75 | 9,869 | 23,881 |
| Image-only, >0 | 209 | 31,833 | 62,217 |

The published accuracy of both datasets gives the overall and per-class scores. AUROC_f and its CI
need a score with a correct/incorrect flag for each image. The inventory step ran no inference and
estimated no AUROC_f.

## Pilot design

1. **One dataset and one checkpoint first.** Prefer ImageNet validation if access is granted, since
   the name join with the count table is complete. Use all 1,000 candidate classes in every
   frequency group, even when images are sampled from only some classes. If Let It Wag! comes first,
   finish matching label IDs to concept labels, keep all 290 candidate classes and report the number
   of classes with a valid count.
2. **Fix the measurement.** Pin the checkpoint, preprocessing, prompts and count estimator. Save
   `dataset, image_id, true_class, predicted_class, correct, confidence`. Choose one score in advance,
   such as the margin, and use `log1p(count)` as a continuous variable. Count groups serve to report
   support, pooled AUROC_f and first CIs. Also report the number of classes with enough correct and
   incorrect predictions for within-class AUROC_f. Check zero counts and the sensitivity to another
   count estimator on the same corpus.
3. **Test information beyond accuracy.** Compare two models that predict **within-class** AUROC_f on
   classes held out from the fit. The baseline uses class accuracy estimated on a separate image set,
   plus a difficulty covariate if available. The second model adds `log1p(count)`. Evaluate by
   out-of-sample prediction error with a concept-level bootstrap CI, using the same folds for both
   models. Report the classes dropped for a missing outcome and their frequency distribution. Pooled
   AUROC_f per group is descriptive, because the score scale can differ between classes.
4. **Read the results per dataset.** Compare within each benchmark with the same candidate labels.
   Let It Wag! is a check on a curated long-tail set, with its own difficulty, image sources and
   candidate label space. If the checkpoint changes, check the corpus and revision of the count table
   again before pooling or comparing results. Accuracy is a predictor, so the analysis speaks of a
   conditional association. Remaining difficulty and error in measuring frequency can affect the
   result.

**Decision after E1.** Go ahead with the study if (a) per-image scores exist with a traceable mapping
and corpus, (b) there are enough classes and both outcomes in every frequency group, with CIs narrow
enough for the effect size the team wants to detect, and (c) the two prediction models can be
compared out of sample on the same classes. Fix the target CI width and the images per class of the
pilot once the dataset is chosen. The pilot informs the design and resource decision. If the support
after splitting images by class is too low to predict AUROC_f out of sample, prefer a dataset with
more images per class or narrow the question before committing to a paper. Dollar Street can serve
as a supplement describing how objects look under different living conditions, with separate
evidence for each class and household group.

## Pilot results (02/12/2026)

| Advisor's requirement | ImageNet-1k val | Let It Wag! |
|---|---|---|
| Data and published counts | Accuracy 60.24% against 60.238% published; counts matched for 1,000/1,000 classes | Accuracy 32.904% against 32.888%; counts matched for 284/290 classes (`rampp0.7`) |
| Correct/incorrect support per frequency group | 7,090–8,140 correct and 4,360–5,610 incorrect per group. 978 classes usable; split-half AUROC_f correlation 0.61 | 8,267–12,028 correct and 19,922–23,874 incorrect per group. 272 classes usable; correlation 0.89 |
| Incremental predictive value of the count | ΔMSE −0.000007 [−0.000075, 0.000056] | ΔMSE −0.000132 [−0.000319, 0.000061] |
| Class difficulty and dataset differences | Accuracy on a separate half of the images partly stands for difficulty. acc² and another estimator also checked | At the same accuracy, AUROC_f is about 0.03 lower. Adding the count raises the prediction error from ImageNet to Let It Wag! |

A sensitivity analysis on the two E1 checkpoints (OpenAI CLIP L/14, SigLIP 2 B/16) uses LAION-400M
counts as a proxy, since WIT and WebLI are not public. It also shows no incremental predictive value
([proxy report](../../reports/2026-12-02__exploratory__concept-frequency-proxy/report.md)).

**Decision.** The data are enough to run the pilot. The 95% CIs of both main analyses contain 0. The
upper bound is about 0.4% of the baseline model's mean squared error in the two main settings. This
question is not a priority as a main study under the current design. Source reports:
[ImageNet](../../reports/2026-12-01__exploratory__concept-frequency-pilot/report.md) ·
[Let It Wag!](../../reports/2026-12-02__exploratory__concept-frequency-liw/report.md).
