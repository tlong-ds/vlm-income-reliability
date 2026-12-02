# Validation

Software checks, metadata inventories and experimental evidence are kept apart. The checks below
state the inputs used and the part of the pipeline they cover.

## Software and sample data

| Check | Evidence |
|---|---|
| Automated pipeline | `pytest` covers manifests, runs with a fake encoder, the cache, batch merging and the E1 analysis on synthetic data. `ruff` checks the code and tests. |
| Real forward pass | Two [smoke runs](../examples/smoke/README.md) on 20 CIFAR-10 gallery images on a CPU, with CLIP B/32 and SigLIP 2 B/16. Rebuilt logits differ from the forward pass by about 2.5 × 10⁻⁵ and 3.0 × 10⁻⁵. |
| Cache | A second CLIP B/32 run hits the cache for 20/20 images, with the same embeddings as the first. |
| Apple MPS | SigLIP 2 B/16 on the 20 smoke images with the English prompt pool has a forward-check difference of about 1.0 × 10⁻⁵. |

The smoke runs check loading the checkpoint, encoding and reading the output. The small image set is
fixed in advance and serves software development.

## Draft 2 inventory

- The v4 metadata has 403 households. The income cut-offs give 38, 99, 118 and 148 households in
  L1–L4. The Draft 2 class map keeps 5,210 image IDs from 396 households before the image files are
  checked and labels are audited.
- Five images of the `boat` shard of the Hugging Face mirror were checked against the official CSV
  for ID, income and household. This check covers the sampled shard and revision.
- The audit preparation step (since removed with the notebooks) was tried on the real metadata with
  simulated JPEGs. It produced 1,101 items in the L1/L4-test audit scope and a cohort manifest of
  5,210 IDs. This checks how the audit set is built.
- `scripts/run_all.sh` runs E1 from the raw data and checks each stage against the run in the paper:
  cohort files byte for byte, embeddings and predictions within tolerance.

## Research evidence

[Gate A](../experiments/gate_a/README.md) keeps the exploratory runs with European GeoDE thresholds.
[Reports](../reports/README.md) sets the outputs to keep for the E1 evaluation on Dollar Street.
For each E1 run, check the actual image and household counts against the metadata, the config hash,
the checkpoint source and the analysis variant before using the result in a report.

The [protocol history](../protocol/CHANGELOG.md) records the cohort versions and household split rules.
