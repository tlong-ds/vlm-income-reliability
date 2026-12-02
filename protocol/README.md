# Dollar Street E1 protocol

The protocol fixes the cohort, the role of each household, the prompts, the measures and the
analysis rules. The analysis code reads these choices from the files below and records their hashes
in its output. Current status: **Draft 2, exploratory**. [Change history](CHANGELOG.md).

## Source files

| File | Role |
|---|---|
| [protocol.json](dollarstreet/protocol.json) | Metadata hash, image source, income levels, household split rules and analysis settings |
| [class_map.csv](dollarstreet/class_map.csv) | Topic → class decisions, class names, keep flag and reason |
| [label_audit.csv](dollarstreet/label_audit.csv) | Per-image decisions after the label audit, with flags and exclusion reasons |
| [households.csv](dollarstreet/households.csv) | Household, country, region, income, group and analysis role |
| [topic_stats.csv](dollarstreet/topic_stats.csv) | Images and households per topic and income group |
| [Prompt pool](prompts/dollarstreet.json) | The English templates shared by both E1 checkpoints |

`households.csv` and `topic_stats.csv` are derived from the metadata. To rebuild them, run from the
repository root with the official CSV at the path below. The command keeps the existing
`class_map.csv`. Use `--imagenet-map` with the dataset's JSON to rebuild the class suggestion column.

```bash
uv run --locked vlm-probe dollarstreet-protocol \
  --metadata data/raw/dollarstreet/images_v2.csv
```

The `vi` column of `class_map.csv` holds the Vietnamese class names of the Vietnamese prompt
condition; it is data, not documentation.

### Hashes and revisions of the class map

Every run records the SHA-256 of the `class_map.csv` it was built from, and `analyze` refuses a run
built from another class map. A change that touches only the free-text `reason` column (such as its
translation into English on 03/12/2026) keeps the released runs valid: `protocol.json` →
`class_map_revisions` maps the earlier file's SHA-256 to the hash of its decision columns (`topic`,
`class_id`, `en`, `vi`, `keep`), and a run with that earlier hash is accepted only while the current
file's decision columns hash the same. A change to any decision column invalidates the runs, as
before.

## Income groups and household roles

The levels in USD/month per household are L1 < 60, L2 from 60 to under 240, L3 from 240 to under
960, and L4 from 960 up. Each household has exactly one role, shared by all its images. The Dollar
Street ImageNet split puts some households in both train and test, so E1 uses its own household
split in `households.csv`.

| Role | Households | Use |
|---|---|---|
| L4-dev | Part of L4 | Fit the temperature and PID parameters |
| L4-calib | Part of L4 | Choose thresholds for a target coverage or risk |
| L4-test | The L4 part held out for evaluation | Measure the comparison group |
| Target | L1–L3 households | Evaluate outside the source income group |

Fix the configuration from dev and calib before using the labels of the evaluation groups. The
bootstrap resamples households.

## Label audit and exclusions

The class map needs a `keep` flag for every topic and a reason for each exclusion or merge. The
manifest takes the first kept class in topic order and marks `multi_topic` when an image has several
candidate classes.

In an image label audit, two reviewers work independently on IDs chosen in advance, with model
predictions hidden. The merged decisions go into `label_audit.csv`. `exclude=1` affects the `audited`
variant; each checkpoint still runs inference on the whole cohort. Report the number of images
actually reviewed separately from the images flagged automatically from the metadata.
[Label audit guide](../experiments/e1_core/workflows/audit_guide.md).

## Versions for a confirmatory analysis

1. Fix the class map, audit decisions, household split, prompts, score and threshold rule before the
   confirmatory evaluation. Update the status and record the decision in the changelog.
2. Commit the configuration and create a version tag, for example `protocol-v1`. Run with exactly that
   version and check `fit.json` against the tag and the hashes before publishing.
3. Record every change made after seeing results as a new variant and report the affected results
   again. Keep the **exploratory** label for runs under Draft 2 or with post hoc choices.

Gate A has already observed all 38 L1 households in the metadata. A new configuration version makes
analysis decisions traceable. Independent confirmatory evidence needs evaluation households
independent of the earlier exploratory runs.
