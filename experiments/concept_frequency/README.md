# Concept-frequency pilot

Question: does concept frequency in pretraining help predict how well confidence separates correct
from incorrect predictions (within-class AUROC_f) **once per-class accuracy is known**? Design and
decision criteria: [concept_frequency_feasibility.md](../../docs/proposal/concept_frequency_feasibility.md).
This is the track after the course, not part of the E1 submission.

## Fixed configuration

[`config.json`](config.json) was fixed before inference and before looking at any per-image score.

| Item | Value |
|---|---|
| Data | ImageNet-1k validation, 50,000 images, 50 per class, all 1,000 candidate classes (`ILSVRC/imagenet-1k` @ `49e2ee2`) |
| Checkpoint | OpenCLIP `ViT-B-32` + `laion400m_e32`, `open_clip_torch==3.2.0`, float32 on MPS |
| Prompts | The 80 OpenAI templates, as the authors' `ensemble_templates['imagenet']`; class names from the authors' list |
| Count | LAION-400M `integrated_tlemmatized_i0.7` (main), `rampp0.7` (sensitivity), authors' repository @ `11ef009` |
| Score | MSP (main); cosine margin top-1 − top-2 (sensitivity, same definition as E1) |
| Image split | Per class: 25 images A to estimate accuracy, 25 images B to estimate within-class AUROC_f (seed 0) |
| Comparison | OLS `auroc_B ~ acc_A` against `auroc_B ~ acc_A + log1p(count)`, 10-fold CV by class with the same folds; out-of-sample ΔMSE with a 2,000-draw class bootstrap CI |

The checkpoint and class names follow the setting of Udandarao et al.: `src/zero_shot_eval.py` @
`11ef009` calls `create_model_and_transforms('ViT-B-32', 'laion400m_e32')`. These weights were
trained with QuickGELU, so open_clip warns about an activation mismatch. The pilot keeps this setting
so that the accuracy matches the published table (60.24%) that goes with the counts. The authors'
name list differs from open_clip's `IMAGENET_CLASSNAMES` only in two classes (`projectile`,
`sunglass`), which makes the 1,000 names unique.

## Rerunning

```bash
V=data/raw          # filled by `vlm-probe fetch concept-frequency imagenet-val --root data/raw`
out=outputs/concept-frequency/pilot-v1
uv sync --locked --group concept
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py mapping --vlm-data "$V" --out $out
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py infer   --vlm-data "$V" --out $out
uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py analyze --out $out --report <report folder>
```

`infer` copies each parquet shard to the local disk before reading it (reading directly through
Google Drive for desktop fails with `Deserializing page header failed`) and deletes the shard
afterwards. Output: `mapping.csv`, `mapping_report.json`, `predictions.csv` (schema `dataset,
image_id, true_class, predicted_class, correct, confidence` plus `msp`, `margin`), `embeddings.npz`,
`text_protos.npy`, `run.json`.

## Deviations from the configuration

- A trial on 1,024 images (`outputs/concept-frequency/smoke`) checked the inference and analysis code
  before the full run. The configuration did not change after it.
- **Where it ran and the image source.** The full run ran on a Kaggle GPU with
  [`cf_kaggle.py`](cf_kaggle.py), private notebook `ltl1603/concept-frequency-pilot-imagenet`. Kaggle
  cannot read Google Drive, so the images came from the `imagenet-object-localization-challenge`
  competition data: the original ILSVRC2012 val JPEGs with labels from `LOC_val_solution.csv`,
  instead of the HF parquet copy @`49e2ee2`. Same 50,000 images, same file names and WNIDs. The class
  list was checked by SHA-256 against the local `mapping.csv`. The local run (MPS) was stopped
  because Drive was too slow and produced no result.
- **Device.** CUDA on a Kaggle GPU instead of MPS; the torch version follows the Kaggle environment
  and is recorded in `run.json`. The differences are at floating-point level.
- **Rerunning outside Kaggle.** `bash scripts/run_all.sh cf-data cf-mapping cf-embed` runs the three
  `cf_*_kaggle.py` scripts on the data that `vlm-probe fetch` downloads (variables `CF_IMAGENET_DIR`,
  `LIW_LOCAL_SHARDS`, `CF_OUT`), then checks `mapping.csv` byte for byte and the predictions within
  tolerance ([`cf_compare.py`](cf_compare.py)). The code on Kaggle differs only in these default
  paths.

## Let It Wag! arm (02/12/2026)

Answers the advisor's pilot requirements on Let It Wag!: enough correct and incorrect predictions per
frequency group, and differences between datasets. [`config_liw.json`](config_liw.json) was fixed
before inference.

| Item | Value |
|---|---|
| Data | `bethgelab/Let-It-Wag` @ `e052bb4`, 290 classes × 450 images. The hash of the label list is checked during the run |
| Class names and prompts | As the authors @ `11ef009`: folder names without the `_bird`/`_flowers`/`_aircraft`/`_food` suffix, underscores kept; the 80 `let_it_wag_combined` templates |
| Checkpoint, score, image split | As the ImageNet arm: ViT-B-32 `laion400m_e32`, MSP (main) and margin, A/B split per class (225/225), seed 0 |
| Count | `rampp0.7` is the main estimator, since with the integrated estimator 224/288 classes have count = 0. Integrated is the sensitivity check. Counts are looked up in every LAION-400M table of the authors; a class with a missing or conflicting count is left out of that estimator's analysis |
| Cross-dataset analysis | (1) pool ImageNet and Let It Wag! classes with a dataset indicator; (2) fit on ImageNet, evaluate on Let It Wag! |

Mapping (`cf_liw.py mapping`): with `rampp0.7`, 284 valid classes (75 with count = 0), 5 conflicting
(`English_Setter`, `Japanese_Chin`, `Scottish_Terrier`, `Shih_Tzu`, `Staffordshire_Bull_Terrier`) and
`stratified_texture` missing. With integrated, 288 valid classes (224 with count = 0), `Shih_Tzu`
conflicting.

```bash
out=outputs/concept-frequency/liw-v1
uv run --locked --group concept python experiments/concept_frequency/cf_liw.py mapping --vlm-data "$V" --out $out
# inference: Kaggle notebook ltl1603/concept-frequency-pilot-let-it-wag (script cf_liw_kaggle.py, T4 GPU)
uv run --locked --group concept python experiments/concept_frequency/cf_liw.py analyze --out $out \
  --imagenet reports/2026-12-01__exploratory__concept-frequency-pilot/analysis --report <report folder>
```

Local trial before Kaggle: `LIW_LOCAL_SHARDS=<shard folder> LIW_LIMIT=300 python cf_liw_kaggle.py`
(300 images of one shard, only to check the code; not used in the analysis).

## Proxy analysis on the two E1 checkpoints (02/12/2026)

[`config_proxy.json`](config_proxy.json) was fixed before the run: OpenAI CLIP ViT-L/14 and SigLIP 2
B/16 (same revisions as E1) on ImageNet val and Let It Wag!, with the class names, prompts, image IDs
and A/B split of the pilot arms. LAION-400M counts are only a proxy, since WIT (CLIP) and WebLI
(SigLIP 2) are not public. Script: [`cf_proxy_kaggle.py`](cf_proxy_kaggle.py) (notebooks
`ltl1603/concept-frequency-proxy-imagenet` and `ltl1603/concept-frequency-proxy-let-it-wag`),
analysis [`cf_proxy.py`](cf_proxy.py).

### Deviations from the configuration

- **ImageNet notebook, version 1** failed because attaching the competition data through the API had
  no effect; the data were attached in the Kaggle interface and the run repeated as version 2. The
  code did not change.
- **SigLIP 2: added variant `siglip2_b16_canon`** after seeing the accuracy of the original
  configuration. The transformers path keeps capitals, underscores and punctuation in the prompts,
  whereas the official SigLIP evaluation code (big_vision, and the open_clip the authors used)
  normalises the text: `_` to a space, punctuation removed, lower case. With the original
  configuration SigLIP 2 reaches only 15.4% on Let It Wag!, while the authors report 54.6% for the
  first-generation SigLIP of the same size. The new variant applies that normalisation. The results
  of the original configuration are still reported. E1 is not materially affected: E1 class names are
  already lower case, and the only difference is the final full stop of the prompts.
