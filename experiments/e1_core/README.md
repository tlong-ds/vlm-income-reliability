# E1 · Reliability under an income-group shift

E1 compares **L1 and L4-test on Dollar Street** with CLIP ViT-L/14 and SigLIP 2 B/16. Both
checkpoints use the same images, candidate classes and prompt pool. The analysis separates three
quantities.

| Quantity | Meaning |
|---|---|
| Accuracy | Share of correct predictions over all images of the group |
| AUROC_f | Probability that a correct prediction has higher confidence than an incorrect one, ties counting one half |
| Risk and coverage at the source threshold | Error rate among the predictions kept, and share of predictions kept, with the same threshold on L4-test and L1 |

A better ranking helps drop incorrect predictions first. How well a threshold transfers also depends
on the confidence distribution and accuracy of each group. Report all three to test the competing
explanations.

## Scope and status

Draft 2 uses household income cut-offs of 60, 240 and 960 USD/month. L4-dev fits score parameters,
L4-calib chooses the threshold, L4-test and L1 are the two main evaluation groups, and L2–L3 are
descriptive. The [E1 protocol](../../protocol/README.md) records how the household sets are chosen
and fixed.

The counts below come from the SHA-256-checked metadata and the Draft 2 class map, before the image
files are checked and labels are audited.

| Set | Images | Households | Labelled classes |
|---|---:|---:|---:|
| L1 | 415 | 38 | 15 |
| L2 | 1,221 | 99 | 17 |
| L3 | 1,513 | 114 | 17 |
| L4-dev | 677 | 49 | 17 |
| L4-calib | 698 | 48 | 16 |
| L4-test | 686 | 48 | 16 |
| **Total** | **5,210** | **396** | **17** |

L1 and L4-test share 15 classes. The two groups have households in only two common countries: India
(3/8 households) and Tanzania (1/1), as L1/L4-test. Within-country comparisons are only descriptive
at the current sample size. Income and geography change together in this cohort.

The pipeline and analysis are in place. Draft 2 is exploratory, and the image audit table
(`protocol/dollarstreet/label_audit.csv`) still holds only its header. [Gate A](../gate_a/README.md)
keeps the pilot runs before E1, with European GeoDE thresholds. [Reports](../../reports/README.md)
publishes the traceable tables and figures.

## Running E1

### One command

```bash
bash scripts/run_all.sh e1-data e1-cohort e1-embed e1-analyze
```

These four stages download Dollar Street, build the manifest and remove duplicate images, run both
checkpoints and analyse them. Each stage checks its output against the files of the run in the
paper (`outputs/kaggle-e1-clip-saved/.../kaggle-v4`): cohort files must match byte for byte;
embeddings and predictions must agree within tolerance
([`e1_compare_runs.py`](workflows/e1_compare_runs.py)). Output goes to `outputs/pipeline/e1/`.
Environment variables and the other stages are listed at the top of
[`scripts/run_all.sh`](../../scripts/run_all.sh).

### Single commands

From the repository root, save the official v4 CSV at the `metadata` path below. The commands show
one SigLIP 2 run with images from Hugging Face. The analysis runs on a CPU from the saved run.

```bash
uv sync --locked --extra fetch
metadata=data/raw/dollarstreet/images_v2.csv
images=data/raw/dollarstreet/hf
manifest=outputs/e1-manifest
run_dir=outputs/e1-runs/siglip2_b16__dollarstreet__en3

uv run --locked --extra fetch vlm-probe dollarstreet-fetch \
  --metadata "$metadata" --images "$images"
uv run --locked vlm-probe dollarstreet-manifest \
  --metadata "$metadata" --images "$images" --output "$manifest"
uv run --locked vlm-probe run --config configs/siglip2_b16.json \
  --manifest "$manifest/manifest.csv" --prompts protocol/prompts/dollarstreet.json \
  --cache-dir outputs/e1-cache --output "$run_dir" --device cuda
uv run --locked vlm-probe analyze --run "$run_dir" \
  --protocol protocol/dollarstreet --output outputs/e1-analysis-exploratory
```

For CLIP, use `configs/clip_l14.json` and a separate run folder. Add a second `--run` to analyse
both checkpoints together. The runs must agree on the order of image IDs, classes and households.
Use a new output folder for each analysis.

To download in batches, use `dollarstreet-fetch --topics` and `dollarstreet-manifest
--allow-missing` per batch, then merge with `vlm-probe merge-runs --part RUN_1 --part RUN_2 --output
RUN_MERGED`. Batches must not share IDs. Check that every ID is present after the merge; record
missing images and their reasons by group and class.

## Reading the output of analyze

The main table uses `variant=all`, `analysis=pooled`, `target=L1` and `score=msp`. E1 fits the
temperature on L4-dev and chooses the MSP threshold for 80% target coverage on L4-calib. The
threshold-transfer table gives the achieved coverage and the risk of each group.

| File | Use |
|---|---|
| `gaps.csv` | L1 − L4-test estimates and household CIs for accuracy, AUROC_f and the threshold-transfer measures |
| `summary.csv` | Metrics per group. `risk_at_<c>` and `coverage_at_<c>` compare at matched coverage |
| `groups.csv`, `exclusions.csv` | Images, households, correct/incorrect and excluded images per group |
| `fit.json` | Revisions, protocol hashes, confidence parameters, thresholds and bootstrap settings |
| `risk_coverage.png` | MSP curves on the filtered variant. Name the cohort in the caption if this figure sits next to the main table |

The `coverage_0.8_risk` and `coverage_0.8_coverage` rows of `gaps.csv` keep the L4-calib threshold
fixed. The comparison at matched coverage uses a separate threshold per group and is a different
measure.

## Sensitivity checks

- **Image filtering.** `audited` applies the exclusion flags of the protocol. While the audit table
  holds only its header, this is the `multi_topic` flag from the metadata. If a sample of labels is
  audited, report the number and scope of the images actually reviewed. The 1,101 images of L1 and
  L4-test are the scope of a full audit. Fix the IDs and audit criteria before looking at model
  predictions.
- **Class composition.** In the filtered variant, compare `pooled`, `common_classes` and
  `class_standardized`. The shared classes can still differ in weight. The standardised version
  averages within-class AUROC_f with shared weights at the point estimate. Each bootstrap draw drops
  a class that lacks an outcome and renormalises the weights, so check the support before reading
  per-class CIs.
- **Parameters.** `analyze` refits confidence and threshold for each variant, so the differences
  between variants measure the sensitivity of the whole pipeline. To isolate the effect of filtering
  the evaluation images, keep the fitted score and threshold fixed. `margin`, `entropy`, `agreement`
  and `pid` support sensitivity checks on the score.

## Inference and uncertainty

Report the 95% CI, the number of valid bootstrap draws, the number of households and the
correct/incorrect counts. The bootstrap resamples households and keeps the fitted parameters and
threshold fixed. With 38 L1 households a wide CI can be compatible with both a large drop and a value
near 0; in that case write that the evidence is not enough to fix the size of the drop. Both
checkpoints share the households, so the comparison shows robustness across models on this cohort.

## Continuous income

The metadata has a positive, finite income for 403 households. The class map keeps images of 396
households, including at most 299 evaluation households in L1–L3 and L4-test. `log2(income)` makes
one unit a doubling of income. This analysis can be computed from the embeddings and
`households.csv` on a CPU.

1. On the evaluation households, model the probability of a correct prediction by confidence,
   `log2(income)`, their interaction and class fixed effects. Report household CIs and describe
   accuracy by income. The interaction measures the change in the link between confidence and
   correctness.
2. For an exploratory analysis over every household with images, use the cosine margin, a score
   computed directly from cosine similarity. Report the sample size and uncertainty; use a
   descriptive plot if the support is too low.

The continuous-income model and the per-class correct/incorrect table are analyses beyond the
current output of `analyze`.
