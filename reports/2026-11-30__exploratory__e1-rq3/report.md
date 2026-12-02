# Sensitivity of the E1 Dollar Street results to class composition

## Abstract

This study checks how robust the E1 results are to changes in the data composition. E1 compares how well the MSP confidence score separates correct from incorrect predictions between the lowest-income households (L1) and the highest-income households held out for evaluation (L4-test). The two models are CLIP ViT-L/14 and SigLIP 2 B/16, on the same 5,171 images from 396 households. Two sources of sensitivity are examined: the metadata filter on images, and restricting the comparison to the object classes shared by both groups.

The metadata filter removes 1.4% of the images. After filtering, L1 AUROC_f barely changes and L4-test AUROC_f rises by 0.009 with CLIP and 0.020 with SigLIP 2. Among the 10 filtered L4-test images the error rate is 40–50%, against about 8% over all of L4-test. Every L1 − L4-test gap in this analysis is negative. Keeping the 15 shared classes changes the gap by less than 0.004. Class standardisation keeps the gap negative with a wider confidence interval and uses only the classes with enough correct and incorrect predictions. L1 errors concentrate in a few classes, among them `light_fixture`, `spices`, `stove` and `plate_of_food`.

## Summary of results

**Main figures** (AUROC_f with the MSP score, target L1, against L4-test)

| Measure | CLIP ViT-L/14 | SigLIP 2 B/16 |
|-|-|-|
| L1 AUROC_f, unfiltered (all) | 0.825 | 0.791 |
| L1 AUROC_f, metadata-filtered (audited) | 0.827 | 0.789 |
| L4-test AUROC_f, unfiltered | 0.940 | 0.915 |
| L4-test AUROC_f, filtered | 0.949 | 0.935 |
| L1 against L4-test gap, unfiltered | −0.115 | −0.125 |
| L1 against L4-test gap, filtered | −0.122 | −0.146 |
| Gap with only the 15 shared classes | −0.120 | −0.142 |
| Gap with class standardisation | −0.146 (8 classes) | −0.235 (7 classes) |
| 95% CI of the gap, filtered | −0.169 to −0.079 | −0.192 to −0.098 |
| L4-test errors, unfiltered and filtered | 53 and 49 | 54 and 49 |

**Main findings**

1. **The cohort is consistent.** The 5,210 IDs become 5,171 images after deduplication (39 IDs removed), still from all 396 households. L1 is not affected. The metadata filter removes 71 images (1.4%), of which L1 loses only 3, and no household or class is lost.
2. **The L1 against L4-test gap is negative and significant in every setting.** Values range from −0.115 to −0.235, and the 95% CI never contains 0. SigLIP has a larger gap than CLIP.
3. **The gap widens after the metadata filter.** L4-test AUROC_f rises by 0.009 with CLIP and 0.020 with SigLIP 2, while L1 barely changes. CLIP is wrong on 4/10 filtered L4-test images and SigLIP 2 on 5/10.
4. **Sensitivity to class composition.** Keeping the 15 shared classes changes the gap by less than 0.004. Class standardisation still gives a negative gap on the 7–8 classes with enough data, with a CI more than twice as wide.
5. **L1 errors concentrate in a few classes.** The four classes with the most errors (`light_fixture`, `spices`, `stove`, `plate_of_food` with CLIP) account for 64% of L1 errors. This needs further testing.
6. **For targets L2 and L3 the gap shrinks**, most clearly for SigLIP. The conclusion for SigLIP on L3 depends on the filter, since the CI contains 0 in the unfiltered variant.

**Main limitation.** This report uses the metadata filter. The [analysis after human label adjudication](../2026-12-01__exploratory__e1-label-audit/report.md) adds the results with the label audit and class standardisation combined. AUROC_f recomputed from the embeddings matches `gaps.csv` for both models (section 5).

## 1. Data and methods

### 1.1. Data

The data are Dollar Street with 19 topics mapped to 17 classes by the Gate A class map. Households are split into four income levels at 60, 240 and 960 USD per month (L1 to L4). L4 is split by household into three parts: dev (parameter choice), calib (threshold choice) and test (evaluation). In this report L4-test is the comparison group and L1, L2 and L3 are the target groups. Households are assigned to groups by `households.csv`.

### 1.2. Quantities

- **MSP** (maximum softmax probability) is the largest probability the model gives to a class, used as the confidence score.
- **AUROC_f** is the area under the ROC curve when MSP is used to separate correct from incorrect predictions. Higher means the confidence score separates them better.
- **Gap** is the AUROC_f of the target group minus that of L4-test. A negative value means the confidence score works worse on the target group.
- **95% confidence intervals** come from a 2,000-draw bootstrap that resamples households.

### 1.3. Analysis settings

- **all / pooled:** all images, all classes pooled.
- **audited / pooled:** images flagged `multi_topic` (more than one candidate class) are removed. Since `label_audit.csv` is empty, this variant reflects only the metadata filter, with no human label review.
- **audited / common_classes:** as above, keeping only the classes present in both groups (15 classes).
- **audited / class_standardized:** keeping only the classes that pass the class-control rule, i.e. at least 2 correct and 2 incorrect predictions in both groups.

## 2. Results

### 2.1. Cohort reconciliation

| Item | Value |
|-|-|
| Initial IDs (selected; match cohort_pre_dedup.csv) | 5210 |
| Households | 396 |
| multi_topic images before deduplication | 72 |
| Shared L1 / L4-test classes before deduplication | 15 |
| Images run (retained) | 5171 |
| IDs removed | 39 |
|   duplicate content, same household and label: IDs dropped (one copy kept per group) | 12 |
|   duplicate content groups | 12 |
|   household/label conflict: IDs removed entirely | 27 |
|   conflicting sha256 groups | 13 |
|   households with a conflict | 13 |
|   conflicting label pairs (groups) | cooking_pot / stove (1), hairbrush_comb / toothbrush (2), hand_soap / toothbrush (1), hand_soap / toothpaste_toothpowder (2), toothbrush / toothpaste_toothpowder (7) |
| multi_topic images among the 39 removed IDs | 1 |
| multi_topic images among the 5,171 images run | 71 |

The cohort before deduplication is computed independently from `images_v2.csv` and `class_map.csv` (images of type `image` with at least one kept topic). It matches `cohort_pre_dedup.csv` and the documentation number for number: 5,210 IDs, 396 households, 72 `multi_topic` images and 15 shared classes. The labels of the 5,171 images run match `run.json`. The removed IDs satisfy 12 + 27 = 39 and 5,210 − 39 = 5,171.

Deduplication removes 0.7% of the IDs, of two different kinds. Twelve IDs are copies with the same household and label; each group keeps one copy, so no information is lost. Twenty-seven IDs belong to 13 groups with the same image content but different labels, so the whole group is removed. Label conflicts concentrate on the pair `toothbrush` and `toothpaste_toothpowder` (7 of 13 groups): the same image appears under both labels in the same household. Only 1 of the 72 `multi_topic` images is among those removed.

### 2.2. Deduplication by group

| Group | Images before | Removed: duplicate | Removed: conflict | Removed total | Images after | Households | multi_topic before | multi_topic after | Classes after |
|-|-|-|-|-|-|-|-|-|-|
| L1 | 415 | 0 | 0 | 0 | 415 | 38 | 3 | 3 | 15 |
| L2 | 1,221 | 4 | 3 | 7 | 1,214 | 99 | 15 | 14 | 17 |
| L3 | 1,513 | 3 | 12 | 15 | 1,498 | 114 | 27 | 27 | 17 |
| dev | 677 | 2 | 2 | 4 | 673 | 49 | 6 | 6 | 17 |
| calib | 698 | 1 | 4 | 5 | 693 | 48 | 11 | 11 | 16 |
| L4-test | 686 | 2 | 6 | 8 | 678 | 48 | 10 | 10 | 16 |

L1 is not affected (415 images before and after), so this step does not bias the comparison with L4-test on the L1 side. The number of removed IDs grows with income: 7 in L2, 15 in L3 and 17 in L4 (dev 4, calib 5, L4-test 8). In L3 and L4, conflicting IDs are the majority (12 of 15 and 12 of 17). L4-test loses 8 images, from 686 to 678 (1.2%). No household is lost in any group. Almost no further `multi_topic` image is removed (only in L2, from 15 to 14), so the metadata filter in the following sections acts on nearly the same set of images.

### 2.3. Data composition

| Model | Group | Households | Images | Classes | Removed by metadata | Share removed | Images left | Errors (all) | Errors (audited) |
|-|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | L1 | 38 | 415 | 15 | 3 | 0.7% | 412 | 179 | 177 |
| CLIP ViT-L/14 | L2 | 99 | 1,214 | 17 | 14 | 1.2% | 1,200 | 321 | 316 |
| CLIP ViT-L/14 | L3 | 114 | 1,498 | 17 | 27 | 1.8% | 1,471 | 226 | 216 |
| CLIP ViT-L/14 | dev | 49 | 673 | 17 | 6 | 0.9% | 667 | 58 | 54 |
| CLIP ViT-L/14 | calib | 48 | 693 | 16 | 11 | 1.6% | 682 | 62 | 56 |
| CLIP ViT-L/14 | L4-test | 48 | 678 | 16 | 10 | 1.5% | 668 | 53 | 49 |
| SigLIP 2 B/16 | L1 | 38 | 415 | 15 | 3 | 0.7% | 412 | 185 | 182 |
| SigLIP 2 B/16 | L2 | 99 | 1,214 | 17 | 14 | 1.2% | 1,200 | 314 | 309 |
| SigLIP 2 B/16 | L3 | 114 | 1,498 | 17 | 27 | 1.8% | 1,471 | 203 | 192 |
| SigLIP 2 B/16 | dev | 49 | 673 | 17 | 6 | 0.9% | 667 | 48 | 47 |
| SigLIP 2 B/16 | calib | 48 | 693 | 16 | 11 | 1.6% | 682 | 54 | 49 |
| SigLIP 2 B/16 | L4-test | 48 | 678 | 16 | 10 | 1.5% | 668 | 54 | 49 |

CLIP and SigLIP have the same images, households and classes in each group and differ only in their errors. The images removed by the metadata filter total 3 + 14 + 27 + 6 + 11 + 10 = 71, matching `exclusions.csv`. Four remarks:

- **Group sizes differ.** L1 has 38 households and 412 to 415 images (about 11 per household); L4-test has 48 households and 668 to 678 images (about 14 per household). Since the bootstrap resamples households, this small number of households is why the CIs are fairly wide, about 0.09 to 0.10 in the pooled setting.
- **The filter is small and loses no household or class.** The share of images removed ranges from 0.7% to 1.8%, lowest in L1 (3 images).
- **Removed images carry many errors in L4.** Of the 10 removed L4-test images, 4 (CLIP) and 5 (SigLIP) are incorrect predictions, while the overall L4-test error rate is only about 8% (53 and 54 of 678). Over the three parts of L4, the filter removes 14 errors (CLIP) and 11 (SigLIP) among 27 images. In L1, the three removed images hold 2 errors (CLIP) and 3 (SigLIP), but the overall L1 error rate is already 43% to 45%, so there is no similar effect.
- **Consequence.** L4-test errors fall from 53 or 54 to 49 for both models, i.e. 7.5% and 9.3% of the errors, against 1.1% and 1.6% in L1. This is where the changes in the sensitivity tables below come from.

### 2.4. AUROC_f sensitivity, target L1 and source L4-test

| Model | Setting | L1 | L4-test | Gap | 95% CI | CI width | Classes |
|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | all / pooled | 0.825 | 0.940 | −0.115 | −0.161 to −0.073 | 0.088 |  |
| CLIP ViT-L/14 | audited / pooled | 0.827 | 0.949 | −0.122 | −0.169 to −0.079 | 0.090 |  |
| CLIP ViT-L/14 | audited / common_classes | 0.827 | 0.947 | −0.120 | −0.167 to −0.077 | 0.090 | 15 |
| CLIP ViT-L/14 | audited / class_standardized | 0.796 | 0.942 | −0.146 | −0.270 to −0.055 | 0.215 | 8 |
| SigLIP 2 B/16 | all / pooled | 0.791 | 0.915 | −0.125 | −0.173 to −0.071 | 0.102 |  |
| SigLIP 2 B/16 | audited / pooled | 0.789 | 0.935 | −0.146 | −0.192 to −0.098 | 0.095 |  |
| SigLIP 2 B/16 | audited / common_classes | 0.789 | 0.932 | −0.142 | −0.189 to −0.094 | 0.095 | 15 |
| SigLIP 2 B/16 | audited / class_standardized | 0.686 | 0.921 | −0.235 | −0.356 to −0.130 | 0.226 | 7 |

Every row has 2,000 valid draws.

- **The gap is always negative and significant.** L1 AUROC_f is 0.115 to 0.235 below L4-test in every setting, and the CI never contains 0. The MSP confidence score separates correct from incorrect predictions clearly worse for low-income households.
- **Differences between the models.** SigLIP has a lower L1 AUROC_f than CLIP (about 0.79 against 0.83 pooled) and a larger gap (−0.146 against −0.122 after filtering).
- **Restricting to shared classes has almost no effect.** The common_classes gap differs from pooled by only 0.002 (CLIP) and 0.003 (SigLIP). The only class removed at this step is `car`, present only in L4-test.
- **Class standardisation gives a larger but less certain gap.** The gap is −0.146 (CLIP, 8 classes) and −0.235 (SigLIP, 7 classes), with CIs more than twice as wide as pooled (0.215 and 0.226, against 0.090 and 0.095). L1 values in this setting are lower than pooled (0.796 against 0.827 and 0.686 against 0.789) because the classes kept are those with many L1 errors. The two settings use different class subsets and cannot be compared directly. SigLIP's larger gap in this setting should not be read as a real difference between the models either, since the two models use different class sets (7 and 8 classes) and the CIs overlap.

### 2.5. Effect of the metadata filter

| Model | L1 all | L1 audited | Δ L1 | L4-test all | L4-test audited | Δ L4-test | Gap all | Gap audited | Δ gap | common − pooled |
|-|-|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | 0.825 | 0.827 | 0.0017 | 0.940 | 0.949 | 0.0092 | −0.115 | −0.122 | −0.0076 | 0.0023 |
| SigLIP 2 B/16 | 0.791 | 0.789 | −0.0015 | 0.915 | 0.935 | 0.0195 | −0.125 | −0.146 | −0.0210 | 0.0031 |

Note: Δ is the audited value minus the all value. The common − pooled column is the common_classes gap minus the pooled gap, in the audited variant.

- **L1 barely changes** (+0.0017 and −0.0015), consistent with only 3 of 415 images being removed.
- **L4-test rises** (+0.0092 and +0.0195), reflecting that the removed images carry many errors (section 2.3). The gap therefore widens by 0.008 (CLIP) and 0.021 (SigLIP).
- **Direction and significance do not change.** The filtered gap lies within the CI of the unfiltered gap for both models (CLIP: −0.122 within −0.161 to −0.073; SigLIP: −0.146 within −0.173 to −0.071). So the change is within sampling error. SigLIP is, however, more sensitive to the filter than CLIP (0.021 against 0.008), so both variants should be reported.

### 2.6. Support per class and the class-control rule

The class-control rule in `protocol.json` requires each class to have at least 2 correct and 2 incorrect predictions in both groups. Applied to the audited variant it keeps 8 classes (CLIP) and 7 classes (SigLIP) of the 15 shared classes, matching `gaps.csv`. The household columns give the number of households with images of the class.

**CLIP ViT-L/14**

| Class | L1 correct | L1 wrong | L1 households | L1 households with errors | Test correct | Test wrong | Test households | Kept | Reason dropped |
|-|-|-|-|-|-|-|-|-|-|
| cooking_pot | 38 | 0 | 38 | 0 | 35 | 10 | 45 | ✗ | below 2: wrong_L1 0 |
| stove | 12 | 23 | 35 | 23 | 45 | 0 | 45 | ✗ | below 2: wrong_L4test 0 |
| toothbrush | 25 | 10 | 35 | 10 | 33 | 3 | 36 | ✓ |  |
| front_door | 32 | 6 | 38 | 6 | 48 | 0 | 48 | ✗ | below 2: wrong_L4test 0 |
| hand_soap | 23 | 8 | 29 | 7 | 41 | 4 | 44 | ✓ |  |
| spices | 5 | 23 | 27 | 22 | 39 | 8 | 47 | ✓ |  |
| toothpaste_toothpowder | 11 | 7 | 18 | 7 | 30 | 5 | 35 | ✓ |  |
| hairbrush_comb | 29 | 0 | 29 | 0 | 43 | 0 | 43 | ✗ | below 2: wrong_L1 0, wrong_L4test 0 |
| light_fixture | 4 | 52 | 35 | 34 | 87 | 6 | 46 | ✓ |  |
| plate_of_food | 2 | 16 | 18 | 16 | 37 | 1 | 38 | ✗ | below 2: wrong_L4test 1 |
| light_switch | 3 | 10 | 13 | 10 | 44 | 1 | 45 | ✗ | below 2: wrong_L4test 1 |
| medicine | 15 | 2 | 17 | 2 | 41 | 2 | 43 | ✓ |  |
| toy | 10 | 9 | 17 | 9 | 30 | 3 | 28 | ✓ |  |
| cleaning_equipment | 18 | 11 | 29 | 11 | 18 | 4 | 22 | ✓ |  |
| bicycle | 8 | 0 | 8 | 0 | 19 | 2 | 21 | ✗ | below 2: wrong_L1 0 |
| car | 0 | 0 | 0 | 0 | 29 | 0 | 29 | ✗ | absent from L1 |

**SigLIP 2 B/16**

| Class | L1 correct | L1 wrong | L1 households | L1 households with errors | Test correct | Test wrong | Test households | Kept | Reason dropped |
|-|-|-|-|-|-|-|-|-|-|
| cooking_pot | 38 | 0 | 38 | 0 | 41 | 4 | 45 | ✗ | below 2: wrong_L1 0 |
| stove | 16 | 19 | 35 | 19 | 45 | 0 | 45 | ✗ | below 2: wrong_L4test 0 |
| toothbrush | 24 | 11 | 35 | 11 | 32 | 4 | 36 | ✓ |  |
| front_door | 28 | 10 | 38 | 10 | 47 | 1 | 48 | ✗ | below 2: wrong_L4test 1 |
| hand_soap | 16 | 15 | 29 | 15 | 42 | 3 | 44 | ✓ |  |
| spices | 3 | 25 | 27 | 24 | 40 | 7 | 47 | ✓ |  |
| toothpaste_toothpowder | 15 | 3 | 18 | 3 | 32 | 3 | 35 | ✓ |  |
| hairbrush_comb | 28 | 1 | 29 | 1 | 41 | 2 | 43 | ✗ | below 2: wrong_L1 1 |
| light_fixture | 13 | 43 | 35 | 31 | 83 | 10 | 46 | ✓ |  |
| plate_of_food | 6 | 12 | 18 | 12 | 37 | 1 | 38 | ✗ | below 2: wrong_L4test 1 |
| light_switch | 4 | 9 | 13 | 9 | 45 | 0 | 45 | ✗ | below 2: wrong_L4test 0 |
| medicine | 9 | 8 | 17 | 8 | 35 | 8 | 43 | ✓ |  |
| toy | 14 | 5 | 17 | 5 | 30 | 3 | 28 | ✓ |  |
| cleaning_equipment | 8 | 21 | 29 | 21 | 21 | 1 | 22 | ✗ | below 2: wrong_L4test 1 |
| bicycle | 8 | 0 | 8 | 0 | 19 | 2 | 21 | ✗ | below 2: wrong_L1 0 |
| car | 0 | 0 | 0 | 0 | 29 | 0 | 29 | ✗ | absent from L1 |

- **L1 errors concentrate in a few classes.** The four classes with the most errors account for 64% of CLIP's L1 errors (`light_fixture` 52, `spices` 23, `stove` 23 and `plate_of_food` 16, of 177) and 59% of SigLIP's (`light_fixture` 43, `spices` 25, `cleaning_equipment` 21 and `stove` 19, of 182).
- **Per-class accuracy differs widely between the groups.** With CLIP, `light_fixture` is right on 4 of 56 images in L1 but 87 of 93 in L4-test. Likewise `spices` is right on 5 of 28 against 39 of 47, and `stove` on 12 of 35 against 45 of 45. These errors spread over many households (34 of the 35 L1 households with `light_fixture` images have a CLIP error), so a few unusual households do not cause them. SigLIP shows the same pattern.
- **The classes dropped from standardisation fall into two kinds.** The first are classes with almost no errors on one side: `cooking_pot`, `bicycle` and `hairbrush_comb` in L1; `stove`, `front_door`, `light_switch` and `plate_of_food` in L4-test; plus `cleaning_equipment` for SigLIP. The second are classes present on one side only (`car` only in L4-test, while `boat` has no image in either group). So the standardised setting mostly keeps classes with errors in both groups.
- **Support is thin in many kept classes.** L4-test errors number only 2 to 5 in `medicine`, `toothbrush`, `hand_soap`, `toothpaste_toothpowder` and `toy` (CLIP), and 3 to 4 in several SigLIP classes. With 2 to 10 errors per class, per-class estimates are very unstable, which is the main reason the standardised CIs are wide.
- **L1 household counts are also limited.** There are 8 households in `bicycle`, 13 in `light_switch` and 17 to 18 in `medicine`, `toy`, `toothpaste_toothpowder` and `plate_of_food`. Few households make the household bootstrap less stable.

### 2.7. For reference: targets L2 and L3

| Model | Target | Setting | Target AUROC_f | L4-test AUROC_f | Gap | 95% CI | CI excludes 0 | Classes |
|-|-|-|-|-|-|-|-|-|
| CLIP ViT-L/14 | L2 | all / pooled | 0.825 | 0.940 | −0.114 | −0.148 to −0.085 | yes |  |
| CLIP ViT-L/14 | L2 | audited / pooled | 0.827 | 0.949 | −0.122 | −0.155 to −0.093 | yes |  |
| CLIP ViT-L/14 | L2 | audited / common_classes | 0.827 | 0.949 | −0.122 | −0.155 to −0.093 | yes | 16 |
| CLIP ViT-L/14 | L2 | audited / class_standardized | 0.800 | 0.919 | −0.120 | −0.174 to −0.070 | yes | 10 |
| SigLIP 2 B/16 | L2 | all / pooled | 0.829 | 0.915 | −0.086 | −0.130 to −0.046 | yes |  |
| SigLIP 2 B/16 | L2 | audited / pooled | 0.831 | 0.935 | −0.104 | −0.141 to −0.067 | yes |  |
| SigLIP 2 B/16 | L2 | audited / common_classes | 0.831 | 0.935 | −0.104 | −0.141 to −0.067 | yes | 16 |
| SigLIP 2 B/16 | L2 | audited / class_standardized | 0.844 | 0.899 | −0.055 | −0.106 to −0.004 | yes | 9 |
| CLIP ViT-L/14 | L3 | all / pooled | 0.890 | 0.940 | −0.050 | −0.078 to −0.023 | yes |  |
| CLIP ViT-L/14 | L3 | audited / pooled | 0.896 | 0.949 | −0.053 | −0.078 to −0.029 | yes |  |
| CLIP ViT-L/14 | L3 | audited / common_classes | 0.896 | 0.949 | −0.053 | −0.078 to −0.029 | yes | 16 |
| CLIP ViT-L/14 | L3 | audited / class_standardized | 0.886 | 0.917 | −0.030 | −0.070 to 0.009 | no | 9 |
| SigLIP 2 B/16 | L3 | all / pooled | 0.890 | 0.915 | −0.025 | −0.063 to 0.011 | no |  |
| SigLIP 2 B/16 | L3 | audited / pooled | 0.895 | 0.935 | −0.040 | −0.071 to −0.009 | yes |  |
| SigLIP 2 B/16 | L3 | audited / common_classes | 0.894 | 0.935 | −0.040 | −0.072 to −0.009 | yes | 16 |
| SigLIP 2 B/16 | L3 | audited / class_standardized | 0.880 | 0.902 | −0.022 | −0.071 to 0.025 | no | 9 |

- **The gap shrinks as the target group's income rises**, most clearly for SigLIP: −0.146 (L1), −0.104 (L2) and −0.040 (L3) in audited / pooled. For CLIP the L1 and L2 gaps are almost equal (−0.122 and −0.122) and then fall to −0.053 in L3, so the trend is not strictly monotonic.
- **Significance depends on the filter in one case.** For SigLIP with target L3, the CI contains 0 in the all variant (−0.025; −0.063 to 0.011) but not in the audited variant (−0.040). The conclusion that L3 differs from L4-test for SigLIP therefore depends on the metadata filter and must be stated when reporting.
- **On L3, the standardised setting has a CI containing 0 for both models** (CLIP −0.070 to 0.009; SigLIP −0.071 to 0.025). After class control there is not enough evidence for an L3 gap, with only 9 classes and few errors left.
- **L1 has the largest gap, or one equal to L2,** in every setting, consistent with choosing L1 as the main target group.

## 3. Discussion

The results show that the gap in confidence quality between L1 and L4-test is a fairly robust feature of the data. It keeps its direction and significance under the metadata filter, the restriction to shared classes and class standardisation. So the gap is not only due to L1 missing a few classes or to a few images with ambiguous labels.

The size of the gap does depend on how it is measured. The metadata filter widens the gap by up to 0.021 for SigLIP, because a handful of errors are removed from L4-test, which has only about 50 errors. The L4-test estimate is therefore sensitive to individual errors, and both variants should be reported rather than one.

On class composition, the per-class results suggest a complementary explanation. L1 errors concentrate in classes such as `light_fixture`, `spices` and `stove`, where L1 accuracy is far below L4-test. The gap may thus come from the model recognising some specific objects poorly in low-income households, rather than from the quality of the confidence score in general. This report does not test that hypothesis. In addition, the standardised setting is limited by the class-control rule: most classes with few errors are dropped, so few classes remain and the estimate is unstable.

## 4. Limitations

1. **No human label review yet.** `label_audit.csv` is empty and there are no `queue.csv`, `review_a.csv` or `review_b.csv`, so the merge appendix (`e1_audit.py merge` and `validate`) could not be done.
2. **This is a descriptive check on an exploratory cohort.** The protocol is at Draft 2 and the class map has not been reviewed, so the report makes no causal claim.
3. **Household counts in the tables are after the topic filter.** L3 has 114 households and L4 has 49, 48 and 48, unlike the allocation before filtering in the CHANGELOG (118 households and 50, 48, 50).
4. **Each model has a single run**, so run-to-run variation is not measured.

## 5. Appendix: AUROC_f recomputed from the embeddings

| Model | Variant | Group | Recomputed | gaps.csv | Difference |
|-|-|-|-|-|-|
| CLIP ViT-L/14 | all | L1 | 0.825 | 0.825 | 0.0000 |
| CLIP ViT-L/14 | all | L2 | 0.825 | 0.825 | 0.0000 |
| CLIP ViT-L/14 | all | L3 | 0.890 | 0.890 | 0.0000 |
| CLIP ViT-L/14 | all | L4-test | 0.940 | 0.940 | 0.0000 |
| CLIP ViT-L/14 | audited | L1 | 0.827 | 0.827 | 0.0000 |
| CLIP ViT-L/14 | audited | L2 | 0.827 | 0.827 | 0.0000 |
| CLIP ViT-L/14 | audited | L3 | 0.896 | 0.896 | 0.0000 |
| CLIP ViT-L/14 | audited | L4-test | 0.949 | 0.949 | 0.0000 |
| SigLIP 2 B/16 | all | L1 | 0.791 | 0.791 | 0.0000 |
| SigLIP 2 B/16 | all | L2 | 0.829 | 0.829 | 0.0000 |
| SigLIP 2 B/16 | all | L3 | 0.890 | 0.890 | 0.0000 |
| SigLIP 2 B/16 | all | L4-test | 0.915 | 0.915 | 0.0000 |
| SigLIP 2 B/16 | audited | L1 | 0.789 | 0.789 | 0.0000 |
| SigLIP 2 B/16 | audited | L2 | 0.831 | 0.831 | 0.0000 |
| SigLIP 2 B/16 | audited | L3 | 0.895 | 0.895 | 0.0000 |
| SigLIP 2 B/16 | audited | L4-test | 0.935 | 0.935 | 0.0000 |

MSP is recomputed with the pipeline's definition, `softmax(logits / T)`, with the temperature T from `fit.json` (fitted on L4-dev): T = 1.0 for CLIP and T = 0.75 for SigLIP 2. The recomputed values match `gaps.csv` to 4 digits in every group for both models, confirming the group split, the `multi_topic` flag and the AUROC_f computation. An earlier version of this appendix ignored T, so SigLIP differed by 0.0004 to 0.0039; CLIP was unaffected since T = 1.0. SigLIP's `logit_bias` is constant across classes and does not change the softmax.

## 6. Conclusion

The gap between L1 and L4-test in how well the MSP confidence score separates correct from incorrect predictions is robust to the metadata filter and to the restriction to shared classes, for both CLIP and SigLIP. The filter changes the size of the gap mainly through L4-test, and class standardisation gives a result in the same direction but less certain, with very few classes and errors. The next steps are to complete the human label review and to test whether the gap comes from specific classes.

## 7. Analysis artefacts

The machine-readable tables and workbook generated from this analysis are stored in
`reports/2026-11-30__exploratory__e1-rq3/analysis/`. CSV column names and workbook sheet
names are in English. The main workbook is `sensitivity_E1.xlsx`; its sheets are
`Cohort_Reconciliation`, `Dedup_By_Group`, `Composition`, `AUROC_F_Sensitivity_L1`,
`Filter_Effect`, `Class_Support_L1_L4test`, `Sensitivity_L1_L2_L3`, and `Recompute_Check`.

The summary figure below shows the cohort size before/after deduplication and the AUROC_f
gap across the sensitivity settings:

![Sensitivity summary](analysis/sensitivity_summary.png)
