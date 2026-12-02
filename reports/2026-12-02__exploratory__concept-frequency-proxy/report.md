# Concept frequency · Proxy analysis on the two E1 checkpoints

> **Question:** does the pilot's question (does concept frequency help predict within-class AUROC_f once accuracy is
> known) give a different answer with the two E1 checkpoints themselves? LAION-400M counts are only a **proxy**,
> since the training data of these two checkpoints are not public.
> Configuration fixed before the run: [`config_proxy.json`](../../experiments/concept_frequency/config_proxy.json) ·
> [README, deviations](../../experiments/concept_frequency/README.md) · pilot:
> [ImageNet](../2026-12-01__exploratory__concept-frequency-pilot/report.md),
> [Let It Wag!](../2026-12-02__exploratory__concept-frequency-liw/report.md).

## Summary

- **No incremental predictive value of the count.** Over 3 checkpoints × 2 datasets, the ΔMSE CIs of the main
  analyses all contain 0 or lie below 0. With OpenAI CLIP, adding the count slightly increases the prediction error
  on both datasets.
- **Corpus match.** The results use corpus-matched counts for OpenCLIP and a LAION-400M proxy for the two E1
  checkpoints. The effect of frequency measured directly on WIT and WebLI remains unknown.

## 1. Why a proxy is needed (checked)

| Checkpoint | Training data | Public? | Source |
|---|---|---|---|
| OpenAI CLIP ViT-L/14 | WIT, about 400 million image–text pairs, built from about 500,000 queries, at most 20,000 pairs per query | No | [CLIP](https://ar5iv.labs.arxiv.org/html/2103.00020v1), [LAION-5B](https://arxiv.org/pdf/2210.08402v1.pdf) |
| SigLIP 2 B/16 | WebLI, 10 billion images, 12 billion alt-texts, 109 languages | No (the WebLI datasheet in the PaLI paper answers "No" to external distribution) | [SigLIP 2](https://arxiv.org/abs/2502.14786), [PaLI](https://arxiv.org/pdf/2209.06794) |
| OpenCLIP ViT-B/32 `laion400m_e32` | LAION-400M | Yes | [LAION-5B](https://arxiv.org/pdf/2210.08402v1.pdf) |

The count tables of Udandarao et al. exist only for public datasets. The paper uses CC-3M, CC-12M, YFCC-15M,
LAION-400M and LAION-Aesthetics ([arXiv:2404.04125](https://arxiv.org/abs/2404.04125)). The authors' repository at
commit `11ef009` has CC-3M, CC-12M, YFCC-15M, LAION-400M and SynthCI-30M; no WIT or WebLI.

**Why the proxy may work:** the authors found that concept distributions of web datasets correlate very strongly.
**Why the proxy may fail:** WIT's cap on pairs per query deliberately flattens the long tail; WebLI is much larger and
far more multilingual.

## 2. Setting

Everything of the pilot arm is kept for each dataset: class names, prompts, image IDs, the A/B split (seed 0), the
compared models, CV and bootstrap. Only the checkpoint changes: the same revisions as E1, encoded with transformers as
in E1. Main count estimator: integrated for ImageNet, `rampp0.7` for Let It Wag! (as in the pilot). Run on a Kaggle
T4 (`ltl1603/concept-frequency-proxy-imagenet`, `ltl1603/concept-frequency-proxy-let-it-wag`).

**Accuracy check:**

| Checkpoint | ImageNet | Let It Wag! | Reference |
|---|---:|---:|---|
| OpenCLIP B/32 LAION-400M | 60.24% | 32.90% | The authors report 60.24% and 32.89% |
| OpenAI CLIP L/14 | 75.52% | 45.33% | The authors report 75.54% (ImageNet, open_clip) and 45.32% (Let It Wag!) |
| SigLIP 2 B/16, prompts as configured | 69.73% | 15.43% | Too low; see the deviation below |
| SigLIP 2 B/16, official text normalisation | 78.46% | 55.39% | SigLIP 2 paper, Table 1 (B/16, 224): 78.2% on ImageNet-1k val ([arXiv:2502.14786](https://arxiv.org/html/2502.14786v1)); on Let It Wag!, Udandarao et al. report 54.6% for the first-generation SigLIP B/16 |

**Deviation from the configuration (recorded in the README).** The official SigLIP evaluation code (big_vision, and
the open_clip the authors used) normalises prompts: `_` to a space, punctuation removed, lower case. The transformers
path in the configuration missed this step. With Let It Wag!'s capitalised class names with underscores, accuracy
drops to 15%. The variant `siglip2_b16_canon` applies the normalisation and is taken as the main SigLIP 2 result. The
results of the original configuration are still reported below. E1 is hardly affected: E1 class names are already
lower case, and the only difference is the final full stop of the prompts.

## 3. Main results (a positive ΔMSE means the count helps prediction)

| Dataset | Checkpoint | Classes | ΔMSE [95% CI] | Upper bound / baseline MSE | `log1p(count)` coefficient [95% CI] |
|---|---|---:|---|---:|---|
| ImageNet | OpenCLIP B/32 (matched count) | 978 | −0.000007 [−0.000075, 0.000056] | 0.4% | −0.0011 [−0.0032, 0.0012] |
| ImageNet | OpenAI CLIP L/14 | 910 | −0.000077 [−0.000115, −0.000038] | < 0 | 0.0002 [−0.0021, 0.0027] |
| ImageNet | SigLIP 2 B/16 (normalised) | 901 | −0.000002 [−0.000140, 0.000142] | 0.8% | −0.0022 [−0.0047, 0.0003] |
| Let It Wag! | OpenCLIP B/32 (matched count) | 272 | −0.000132 [−0.000319, 0.000061] | 0.4% | 0.0020 [−0.0026, 0.0067] |
| Let It Wag! | OpenAI CLIP L/14 | 269 | −0.000067 [−0.000141, −0.000001] | < 0 | −0.0004 [−0.0052, 0.0045] |
| Let It Wag! | SigLIP 2 B/16 (normalised) | 276 | +0.000106 [−0.000328, 0.000496] | 3.7% | −0.0046 [−0.0091, 0.0003] |

**Original configuration (SigLIP 2 without text normalisation):** ImageNet +0.000115 [−0.000147, 0.000399] over 805
classes; Let It Wag! −0.000404 [−0.001273, 0.000400] over only 100 classes. Neither is conclusive.

**Sensitivity analyses** (A/B roles swapped, the other estimator, margin score, acc² added): no setting has a CI above
0. With CLIP L/14, 7/10 settings have a CI **below** 0, meaning that adding the count makes prediction worse.

**Reliability of within-class AUROC_f** (split-half correlation): ImageNet 0.56–0.64 (25 images per half), Let It
Wag! 0.89–0.93 (225 images per half). The test on Let It Wag! is therefore sensitive, and still finds no signal.

## 4. Reading the results

- **The two E1 checkpoints.** Adding the LAION-400M proxy to a model of within-class AUROC_f that already has
  per-class accuracy brings no out-of-sample benefit.
- **The count coefficient tends to be negative for SigLIP 2** on both datasets, but the CI contains 0. There is not
  enough evidence to say more.
- **For E1:** there is no basis to attribute the L1–L4 gap to class-level concept frequency. This analysis also cannot
  measure the frequency of within-class visual variants (open-fire stoves, oil lamps), which is exactly where E1 finds
  the errors.
- **Main limitation:** the count is only a proxy for WIT and WebLI. A proper test on these two checkpoints needs
  frequency estimates on their own training data, which are not public.

## Provenance

- Tables: [`analysis/incremental_value.csv`](analysis/incremental_value.csv), `analysis/classes_<dataset>_<model>.csv`,
  [`analysis/summary.json`](analysis/summary.json).
- Per-image predictions: `outputs/concept-frequency/proxy-imagenet/` and `proxy-liw/`; the embeddings of the
  normalised SigLIP 2 variant are in the Kaggle output.
- ImageNet notebook: version 1 failed (the competition data could not be attached through the API), version 2 is the
  run with the original configuration, version 3 failed for the same reason, version 4 was cancelled after queueing for
  more than 5 minutes, version 5 is the normalised SigLIP 2 run. Let It Wag! notebook: version 1 with the original
  configuration, version 2 the normalised SigLIP 2.
