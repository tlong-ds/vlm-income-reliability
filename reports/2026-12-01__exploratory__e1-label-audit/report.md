# E1 · Label audit: double screening and adjudication

> Scope: the `draft2` set of 1,101 IDs (415 L1 images and 686 L4-test images, 8 of the IDs already removed by
> deduplication). Two VLMs screen everything. Every image flagged by at least one VLM is reviewed and decided by a
> person. Neither the reviewer nor the VLMs see the income group, household or CLIP/SigLIP predictions.
> Scripts: `experiments/e1_core/workflows/e1_auto_audit_kaggle.py`, `audit_human_adjudicate.py`,
> `e1_auto_audit_apply.sh`, `audit_auto_adjudicate.py`, `audit_spotcheck_compare.py`,
> `e1_class_dropout.py`, `e1_relabel_class.py`. Rerun the analysis after adjudication: `e1_human_audit_apply.sh`
> (results in `outputs/e1-audit/human/`); the "light source" prompt: `e1_light_source_rerun.sh` with
> [`class_map_light_source.csv`](class_map_light_source.csv) (results in `outputs/e1-relabel-light-source/`).

## Summary

- **The reviewer excluded 91/415 L1 images (22%) and 20/678 L4-test images (3%).** The exclusion rate is higher on L1 under this procedure.
- **Role in the paper.** The audit checks how sensitive the results are to images flagged for a mismatched or
  ambiguous label. Excluded images account for 40% (CLIP) and 36% (SigLIP 2) of the L1 errors, but most are
  **low-confidence** errors: only 4 and 6 errors have MSP ≥ 0.9, against 17 and 33 confident errors on the remaining
  L1 images. After the exclusion the accuracy gap narrows and the pooled AUROC_f gap stays negative.
- **After the audit the gap is still clear:** ΔAUROC_f CLIP −0.104 [−0.154, −0.054], SigLIP 2 −0.141 [−0.193, −0.089].
  Risk at the L4-calib threshold still rises by +0.120 and +0.151.
- **Audit combined with class standardisation.** Six classes with enough correct and incorrect predictions remain for
  each checkpoint. The CLIP CI contains 0. The SigLIP 2 CI stays below 0, on a narrow class set and sensitive to the
  support in the bootstrap.
- **Most VLM flags were rejected by the reviewer** (215/326), mainly because the VLMs judged by the class *name*
  rather than the topic definition, for example oil lamps under the label "light fixture". So pure VLM rules exclude
  too much: the consensus rule excludes 167 L1 images, against the 91 the reviewer excluded.
- **The class name "light fixture" does not fit the L1 images,** but it does not explain the gap. Dropping this class
  altogether, or prompting with the topic name "light source", leaves the gap negative with a CI that excludes 0.

## 1. Design

| Step | Who | Scope | Notes |
|---|---|---|---|
| Screening A | Qwen2.5-VL-7B-Instruct | 1,101 images | Class name and the 5-flag rubric |
| Screening B | InternVL3-8B | 1,101 images | Class name and the 5-flag rubric |
| **Decision** | **Person (Long)** | **326 images flagged by A or B** | Offline page, shuffled order (seed 20261203), class name shown **with the topic definition** |
| Kept as is | not reviewed | 773 images both A and B rated `ok` | `exclude=0` |
| Check sample | Person (Long) | 60 random images (seed 20261202) | Reviewed first, class name only; used to estimate what was missed |
| Reference | Qwen3-VL-8B-Instruct | 1,101 images | With class definitions; sensitivity only |

Two IDs flagged by A or B had been removed by deduplication and were not put in the review pack; they are outside the
analysis cohort. The final decisions are in `label_audit_human.csv` (columns `human_flag`, `exclude`). The original
review sheet is `human_review_flagged.csv`; the group key and the VLM flags are in `human_review_scope.csv`.
`protocol/dollarstreet/label_audit.csv` is **not** changed: the analysis runs on a copy of the protocol, so the
`audited` variant in the other reports still means only the metadata filter.

## 2. The reviewer's decisions

| Group | Reviewed | ok | mismatch | ambiguous | multi_topic | Excluded / group |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 218 | 127 | 50 | 38 | 3 | **91 / 415 (22%)** |
| L4-test | 108 | 88 | 3 | 8 | 9 | **20 / 678 (3%)** |

Classes with the most exclusions:
- **L1:** `light_fixture` 17/56, `spices` 14/24, `toothbrush` 12/16, `hand_soap` 11/29, `light_switch` 10/12,
  `front_door` 7/15, `toy` 7/13.
- **L4-test:** `light_fixture` 16/22, `hand_soap` 3/20.

**VLM flags rejected by the reviewer** (rated `ok`):
- L1: 127 images, most often `light_fixture` 39, `stove` 26, `hand_soap` 18.
- L4-test: 88 images.

Of the 212 images flagged by both A and B, the reviewer excluded 97. Of the 114 flagged by only one VLM, the reviewer
excluded 14.

**Consistency and misses:**
- 21 images appear both in the 60-image sample and in the 326-image pack. The two reviews agree on 16/21 images on
  whether the image is `ok`. All 5 changes go from flagged to `ok`: 3 `light_fixture`, 1 `stove`, 1 `light_switch`.
  The reason is that the 326-image pack shows the class definition.
- In the 60-image sample, the images both A and B rated `ok` are 12 from L1 and 27 from L4-test. The reviewer flagged
  2/12 L1 images (1 `stove` ambiguous, 1 `toothbrush` multi_topic) and 0/27 L4-test images. So some label noise may
  remain among the 197 L1 images the reviewer did not see.

## 3. Effect on the main comparisons

The variant applies the metadata filter and then excludes the audited images. Pooled classes, MSP; 95% CIs from a
2,000-draw household bootstrap.

| Filter | L1 / L4-test images | Model | ΔAccuracy | ΔAUROC_f | ΔCoverage | ΔRisk |
|---|---|---|---|---|---|---|
| Metadata filter only | 412 / 668 | CLIP | −0.356 [−0.404, −0.308] | −0.122 [−0.169, −0.079] | −0.350 [−0.407, −0.288] | +0.141 [0.093, 0.187] |
| | | SigLIP 2 | −0.368 [−0.416, −0.319] | −0.146 [−0.192, −0.098] | −0.372 [−0.424, −0.321] | +0.174 [0.114, 0.231] |
| **Label audit (reviewer's decision)** | **323 / 648** | CLIP | −0.270 [−0.323, −0.216] | **−0.104 [−0.154, −0.054]** | −0.276 [−0.330, −0.219] | +0.120 [0.070, 0.170] |
| | | SigLIP 2 | −0.307 [−0.359, −0.250] | **−0.141 [−0.193, −0.089]** | −0.298 [−0.350, −0.247] | +0.151 [0.094, 0.206] |

After the audit, L1 accuracy is 0.669 (CLIP) and 0.635 (SigLIP 2); on L4-test it is 0.938 and 0.941. On the 15 shared
classes, ΔAUROC_f is −0.102 and −0.138. Class standardisation keeps only 6 classes: CLIP −0.115 [−0.252, +0.001],
SigLIP 2 −0.193 [−0.346, −0.063].

The CLIP CI is compatible with both a large drop and a gap near 0. In 739/2,000 bootstrap draws for CLIP and
723/2,000 for SigLIP 2, the two groups use different class sets. When a class in a draw loses all its correct or all
its incorrect predictions, its AUROC_f is undefined and the weights are renormalised over the remaining classes of
each group. [Results by group and variant](../../outputs/e1-audit/human/analysis/gaps.csv)

**Reference: pure VLM rules, without a human decision.** These rules serve only for comparison; they are not the
audit result.

| Rule | L1 / L4-test images | ΔAUROC_f CLIP | ΔAUROC_f SigLIP 2 |
|---|---|---|---|
| A ∧ B (both flag) | 248 / 623 | −0.068 [−0.116, −0.023] | −0.083 [−0.134, −0.034] |
| A ∨ B (either flags) | 197 / 562 | −0.038 [−0.102, 0.018] | −0.043 [−0.081, −0.004] |
| C · Qwen3-VL with definitions | 331 / 644 | −0.104 [−0.145, −0.064] | −0.150 [−0.204, −0.098] |

The A ∧ B and A ∨ B rules exclude many L1 images that the reviewer kept, especially lamps and stoves, so they shrink
the gap compared with the human decision. Model C, with class definitions, comes closest to the reviewer.

## 4. The "light fixture" class (post hoc)

Dollar Street's three "Light source" topics are merged under the class name "light fixture". The L1 images of this
class are torches, oil lamps and open fires.

| Analysis (variant `all`) | CLIP | SigLIP 2 |
|---|---|---|
| Main result | −0.115 [−0.161, −0.071] | −0.125 [−0.177, −0.072] |
| `light_fixture` dropped | −0.113 [−0.157, −0.069] | −0.108 [−0.164, −0.051] |
| Prompt with the topic name "light source" | −0.110 [−0.157, −0.067] | −0.108 [−0.153, −0.057] |
| Range when dropping any one class | −0.083 (without `stove`) to −0.150 (without `cooking_pot`) | −0.094 (without `stove`) to −0.167 (without `cooking_pot`) |

The "light source" prompt reuses the image embeddings and re-encodes only 3 prompts. The model on this machine
reproduces the old text embeddings to within 5e-7. The new name helps L1 very little: correctly predicted L1 lamp
images rise from 13 to 18/56 with SigLIP 2. In exchange L4-test gets worse: ceiling lamps are predicted as "light
switch" (17 images with CLIP, 40 with SigLIP 2), so L4-test accuracy falls from 0.922 to 0.892 and from 0.920 to
0.854. The results are in `analysis_light_source/` and `class_dropout.csv`.

## 5. Topic → class mapping review

Long reviewed the 19 topic → class mappings on the `classmap_review_page.py` page: the class name used in the
prompt, image counts by income level and 6 random images for each of L1 and L4-test. The page shows no predictions.
Result (`classmap_review.csv`): 18 mappings are correct, including the three light topics merged into
`light_fixture`; the `Boat` topic has no L1 or L4-test image (only 5 images in L2, L3 and L4-dev), so it was not
judged and does not affect the main comparison. The class map was not changed.

## 6. Reading the results

- **The accuracy gap narrows** after the audit exclusions. ΔAccuracy moves from about −0.36 to −0.27 and −0.31.
- **The pooled error-ranking gap stays negative** after the audit, with CIs below 0 for both checkpoints. Images
  passed by both VLMs can still hold ambiguous labels. With class standardisation on top, the CLIP result is not
  clear enough.
- **Confidence of the excluded images.** On L1, CLIP is wrong on 71/91 excluded images and only 4 of those errors
  have MSP ≥ 0.9. The remaining 324 images have 17 such errors (SigLIP 2: 6 against 33). L1 AUROC_f rises only from
  0.825 to 0.845 (CLIP) and from 0.791 to 0.805 (SigLIP 2) without these images (variant `all`).
- **VLMs cannot replace a person in deciding labels:** they judge by the class name and exclude too much on L1. VLMs
  are suitable only as a screening step.
