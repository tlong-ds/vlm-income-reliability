# Proposal v3 · Short version

**When Does Confidence Fail? Socioeconomic Shifts in Zero-Shot VLMs**

Computer Vision project · Topic 14 · Long, Trang, Hoà, Tuấn

## Research questions

An image recognition system can keep the predictions with enough confidence and abstain on the
rest. When living conditions and the look of objects change between household groups, a threshold
chosen on one group can keep a different share of predictions, or make more errors, on another. The
study splits this into three questions.

1. **Error ranking.** How well does confidence separate correct from incorrect predictions on L1
   compared with L4-test? Estimate the AUROC_f gap, with accuracy and household-level confidence
   intervals.
2. **Threshold transfer.** When the threshold chosen on L4-calib is applied to both L4-test and L1,
   how much do risk and coverage change? Also compare risk at matched coverage.
3. **Sensitivity.** How do the estimates change after removing images with several candidate
   classes, auditing labels and controlling class composition? Continuous income complements the
   group comparison.

## E1 design

- **Data.** Dollar Street; Draft 2 selects 5,210 IDs from the metadata and keeps 5,171 images after
  deduplication, from 396 households. L1 has 38 households. L4 households are split into L4-dev to
  fit confidence parameters when needed, L4-calib to choose thresholds and L4-test to evaluate.
  L2–L3 describe the trend.
- **Models.** CLIP ViT-L/14 and SigLIP 2 B/16 with frozen pretrained weights, the same images, the
  same candidate classes and the same prompt pool. The main measure uses the maximum softmax
  probability (MSP). The source threshold targets 80% coverage on L4-calib.
- **Inference.** Report the L1 − L4-test gap with a 95% household bootstrap CI and the counts of
  correct and incorrect predictions. Check the result on the shared classes and pool within-class
  AUROC_f where both kinds of prediction exist.

## Results and scope of the claims

The submission has tables of accuracy, AUROC_f, risk and coverage, a risk–coverage figure, a data
composition table and a description of the label audit actually done. Gate A already covered all 38
L1 households. E1 on Draft 2 is presented as exploratory. The number of L1 households, geographic
differences and label uncertainty limit the interpretation. If a confidence interval is compatible
with both a large drop and a value near 0, the conclusion is that the evidence is not enough to fix
the size of the drop.

E1 ran both checkpoints. The CI of the pooled AUROC_f gap is below 0 for both. With the label audit
and class standardisation together, both keep only six classes with enough data: the CLIP CI
contains 0 and the SigLIP 2 CI is below 0. The continuous-income analysis used MSP on the 299
evaluation households and the cosine margin on all 396 households of the cohort.

The concept-frequency pilot for the work after the course ran on ImageNet-1k and Let It Wag!. Both
have enough data for within-class AUROC_f. In the settings tried, the count adds no predictive value
beyond per-class accuracy.

[Full proposal v3 and references](v3.md) ·
[E1 design and how to run it](../../experiments/e1_core/README.md) ·
[Concept-frequency pilot plan](concept_frequency_feasibility.md)
