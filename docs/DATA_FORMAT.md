# Data and manifests

## E1 data sources

`vlm-probe fetch <dataset> [--root data/raw]` downloads each dataset at a pinned revision and checks
the size or hash of every file; a second call fetches only what is missing. `scripts/run_all.sh`
calls it in the `e1-data` and `cf-data` stages.

| Dataset | Source | Notes |
|---|---|---|
| `dollarstreet` | `images_v2.csv` from Kaggle `mlcommons/the-dollar-street-dataset` v4; images of the kept topics from the Hugging Face mirror pinned in `protocol.json` | Needs Kaggle credentials. `--from <folder>` copies from an existing Kaggle v4 copy (with `images_v2.csv` and `assets/`) |
| `concept-frequency` | `bethgelab/frequency_determines_performance` @ `11ef009` | Git blob hashes checked |
| `imagenet-val` | `ILSVRC/imagenet-1k` @ `49e2ee2`, 14 validation shards and `classes.py` | Gated: accept the terms on Hugging Face and set `HF_TOKEN` |
| `let-it-wag` | `bethgelab/Let-It-Wag` @ `e052bb4`, 9 shards and `README.md` | |

The Dollar Street images of the Hugging Face mirror are byte-identical to Kaggle v4: the `e1-cohort`
stage compares the SHA-256 of the 5,210 images with `run.json` and `duplicate_content.csv` of the
run in the paper.

## Input contract

| File | Contents |
|---|---|
| `classes.json` | Ordered list of classes. Each class has a unique `id`, an `en` name and a name for every language in the prompt pool. |
| `manifest.csv` | One row per image with `id`, the `image` path relative to the manifest, `label` and `sha256`. |
| `source.json` | Data provenance. For Dollar Street: metadata and class map hashes, filter counts, and missing images when allowed. |

Two entries of `classes.json` (the `vi` names are the Vietnamese prompt condition):

```json
[
  {"id": "bed", "en": "bed", "vi": "giường"},
  {"id": "toilet", "en": "toilet", "vi": "bồn cầu"}
]
```

Class ID order comes from `classes.json`. Extra manifest columns are kept for traceability in the
run and the prediction table. Name them so they do not clash with fields such as `condition`, `gold`
and `correct`. E1 needs `household`; the dev, calib, test and target roles are joined from the
protocol in the analysis step. Manifests for other tasks may use a `split` column with `dev` or
`test`.

## Building and checking the Dollar Street manifest

Use `vlm-probe dollarstreet-manifest` with the v4 metadata, the image folder holding `assets/`, and
the protocol. The [E1 guide](../experiments/e1_core/README.md) gives the commands from download to
analysis.

`label` is the first kept class in topic order. `all_labels` lists the kept candidate classes;
`multi_topic=1` when there are several. This flag comes from the metadata. Manual label-audit
decisions are in `protocol/dollarstreet/label_audit.csv`.

`vlm-probe validate` checks unique IDs, class IDs, the split if present, hashes, that images can be
read, and byte-level duplicate content. Ambiguous labels and near-duplicates need separate checks.
Keep images outside Git and check each dataset's terms before sharing source data.
