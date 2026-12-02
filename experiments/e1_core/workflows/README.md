# E1 workflow

## Available results

CLIP ViT-L/14 and SigLIP 2 B/16 ran on the same **5,171 Dollar Street v4 images**. Of the 5,210 input
IDs, content deduplication removed 39, 27 of them in duplicate groups with a household or label
conflict. These are exploratory results under Draft 2.

The copy in the repository is `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/`. The two
`embeddings.npz` come from the GitHub release `e1-embeddings-v1` via
`bash paper/e1-ieee/scripts/fetch_embeddings.sh`; their provenance is in `EMBEDDINGS.md` in the same
folder. `bash paper/e1-ieee/scripts/reproduce.sh` recomputes every number of the paper
([guide](../../../paper/e1-ieee/README.md#reproduction)). The run came from Kaggle version 3, which
completed with the results of both models
([Kaggle output](https://www.kaggle.com/code/ltl1603/dollar-street-e1-clip/output)).

| File | Contents |
|---|---|
| `cohort_flow.json`, `duplicate_content.csv`, `cohort_pre_dedup.csv` | Image counts before and after deduplication, the removed IDs with the reason, and the cohort table before deduplication |
| `runs/clip_l14__dollarstreet__en3/` | `run.json`, `embeddings.npz`, `predictions.csv` and `metrics.json` of CLIP |
| `runs/siglip2_b16__dollarstreet__en3/` | The same four files for SigLIP 2 |
| `analysis/paired-clip-siglip2/` | `gaps.csv`, `groups.csv`, `exclusions.csv`, `summary.csv`, `fit.json`, `report.md` and `risk_coverage.png` of the joint analysis. The `run` column selects the model |

## Status (02/12/2026)

The work below is done. The submission is `paper/e1-ieee/main.pdf`; the aggregated numbers are in the
[E1 synthesis report](../../../reports/2026-12-01__exploratory__e1-synthesis/report.md).

| Work | Result |
|---|---|
| Two runs with matched IDs, data source, classes and prompts | `outputs/kaggle-e1-clip-saved/.../kaggle-v4` |
| Reconciling the 39 removed IDs, per-class sensitivity (RQ3) | [RQ3 report](../../../reports/2026-11-30__exploratory__e1-rq3/report.md) |
| L1 − L4-test accuracy and AUROC_f gaps, CPU reproduction (RQ1) | [RQ1 report](../../../reports/2026-11-29__exploratory__e1-rq1/report.md) |
| Risk and coverage at the L4-calib threshold (RQ2) | [RQ2 report](../../../reports/2026-12-01__exploratory__e1-rq4/analysis/report.md) |
| Label audit, continuous income, synthesis and the IEEE paper | [Label audit](../../../reports/2026-12-01__exploratory__e1-label-audit/report.md) · [Continuous income](../../../reports/2026-12-01__exploratory__e1-income-continuous/report.md) |

## Using the results in a report

- Use `variant=all` for the main table on the 5,171-image cohort after deduplication. In the current
  run, `audited` is the metadata-filtered variant. Report the results of an actual label audit
  separately.
- Report the L1 − L4-test gap with the household bootstrap CI. State the scope of the observation and
  keep the interpretation of error ranking apart from the change in risk and coverage when the
  threshold transfers.
- Selected tables and figures for the submission can go in [reports/](../../../reports/README.md).
- The label audit used double screening with adjudication; see the
  [label audit report](../../../reports/2026-12-01__exploratory__e1-label-audit/report.md).
  `protocol/dollarstreet/label_audit.csv` is unchanged, so `audited` is still the metadata-filtered
  variant.

[E1 technical guide](../README.md) ·
[Concept-frequency pilot](../../concept_frequency/README.md)
