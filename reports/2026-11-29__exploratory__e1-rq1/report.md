# E1 RQ1 · Does confidence separate correct from incorrect predictions across income groups?

**Exploratory conclusion.** On the same 5,171 Dollar Street v4 images, confidence separates correct from incorrect predictions less well on L1 than on L4-test, for both checkpoints.
The AUROC_f gap is **−0.125 for SigLIP 2 B/16** and **−0.115 for CLIP ViT-L/14**, with both 95% household confidence intervals below 0.
The pattern repeats across two models on the same households.
All 38 L1 households already appeared in Gate A, so independent confirmation needs new households.

## Main results

| Model | Metric | L4-test | L1 | L1 minus L4-test | 95% CI of the gap |
|---|---|---:|---:|---:|---:|
| SigLIP 2 B/16 | Accuracy | 92.0% | 55.4% | −36.6 pp | [−41.5 to −31.6] pp |
| SigLIP 2 B/16 | AUROC_f | 0.915 | 0.791 | −0.125 | [−0.173 to −0.071] |
| CLIP ViT-L/14 | Accuracy | 92.2% | 56.9% | −35.3 pp | [−40.2 to −30.3] pp |
| CLIP ViT-L/14 | AUROC_f | 0.940 | 0.825 | −0.115 | [−0.161 to −0.073] |

L4-test has **678 images from 48 households**, with **624 correct / 54 incorrect** for SigLIP 2 and **625 correct / 53 incorrect** for CLIP.
L1 has **415 images from 38 households**, with **230 correct / 185 incorrect** for SigLIP 2 and **236 correct / 179 incorrect** for CLIP.
Every gap in the table has **2,000/2,000 valid bootstrap draws**.

The table uses all images left after deduplication (`all`), pools the classes (`pooled`) and uses the maximum softmax probability (MSP).
AUROC_f is the probability that a correct prediction has higher confidence than an incorrect one, with ties counting one half.
The 95% CI resamples households with seed 0 and keeps the fitted confidence configuration fixed.

## Threshold transfer and class composition

- **RQ2 · Threshold transfer.** With each model's threshold chosen on L4-calib for a target retention of 80%, the error rate among the predictions kept rises by **16.3 percentage points** for SigLIP 2 and **14.6 percentage points** for CLIP when moving to L1.
  The retained share falls from **79.6% to 43.4%** and from **79.8% to 46.0%**, respectively.
- **RQ3 · Class composition.** After the metadata filter and restricting to the 15 shared classes, the AUROC_f gap stays negative for both models (**−0.142** for SigLIP 2 and **−0.120** for CLIP).
  These results use the multi-topic flag from the metadata.
  The conclusion after a manual label audit awaited the agreed review sheets and the number of images reviewed per group.

## CPU reproduction

Reproduced with `vlm-probe analyze` on macOS arm64, with Python 3.11.15, NumPy 2.4.6 and the code at commit `722d8b1`.
The two runs agree on the order of the 5,171 images, image SHA-256, labels, households, classes and prompts.
The six protocol hashes also match the team's export.
The run uses the same Draft 2, seed 0 and 2,000 household bootstrap draws.

| Model | Original Δ AUROC_f | Δ AUROC_f on CPU | 95% CI on CPU |
|---|---:|---:|---:|
| SigLIP 2 B/16 | −0.124595867 | −0.124595867 | [−0.173055864 to −0.071379950] |
| CLIP ViT-L/14 | −0.114875375 | −0.114875375 | [−0.161067768 to −0.073171276] |

Images, households, correct/incorrect predictions, classes and valid bootstrap draws match exactly in all four CSVs.
Of the 2,388 rows compared, **246 numeric cells differ by more than `1e-10`**: 156 in `gaps.csv` and 90 in `summary.csv`.
The largest absolute difference is **0.0001895903**, at the upper CI bound of CLIP's risk gap between L2 and L4-test at about 90% retention.

- **RQ1.** Accuracy, AUROC_f and the CIs of the main comparisons match within `1e-10`.
- **RQ2.** Risk and coverage at the L4-calib threshold match to the reported precision.
  For SigLIP 2's measure near 90% coverage on L4-test, the upper CI bound of the risk changes from **0.0597745** to **0.0598056**.
  The threshold-transfer conclusion is unchanged.
- **RQ3.** The AUROC_f gaps and CIs after the metadata filter, on the shared classes and after class standardisation all match within `1e-10`.
  The manual label audit was still awaiting agreed data.

The CPU run reproduces the main RQ1 conclusion on the same embeddings and households.
The command, log, reproduced CSVs and the list of differing cells are in `outputs/e1-cpu-verification/`.

## Provenance

Gaps and CIs come from `gaps.csv`, group values from `summary.csv`, household and correct/incorrect counts from `groups.csv`, and the exclusion scope from `exclusions.csv`.
The six protocol hashes in `fit.json` match snapshot `c9bdfa100011` and the protocol files of that date.
The Git commit field of the exported `fit.json` is empty.
The main table keeps the original numbers from Drive, checked against the CPU results.

- [Gaps CSV](https://drive.google.com/file/d/1Bsv_SgqnQeFwZNeO113HWsqWVkfFurq7/view) · [Summary CSV](https://drive.google.com/file/d/1_zCuccoQpYqqWHIjohy-FCIui4vIZjL8/view) · [Groups CSV](https://drive.google.com/file/d/1hHAZEga_RBUx-q6H525foYufDQwqYjFp/view) · [Exclusions CSV](https://drive.google.com/file/d/12_NPZCYRPLwC6M_sWgrXc-Vlkt0a4CCE/view) · [Original fit JSON](https://drive.google.com/file/d/12cUfOoyI-jVl4ZaG45xoCdfEp_noqrht/view)
- [SigLIP 2 run](https://drive.google.com/drive/folders/1Yv_5HuOyDRBIuNc36GNKXgfTd45RMzbj) · [CLIP run](https://drive.google.com/drive/folders/1va3-ZJYRYQftKiR3rsaLAS8uZSjQX0DN) · [Risk–coverage figure after the metadata filter](https://drive.google.com/file/d/1mL-oyoud8ANcEnKXmgtsgr2M9UMkpr3l/view)
