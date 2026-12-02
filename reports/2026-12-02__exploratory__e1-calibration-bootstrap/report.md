# E1 · Confidence intervals that include the uncertainty of the fitting step

> Answers the advisor's third priority (statistical reliability) and removes a limitation stated in the paper.
> Script: `experiments/e1_core/workflows/e1_calibration_bootstrap.py`. Data: the two Kaggle v4 runs, protocol
> Draft 2, variant `all`, MSP, pooled classes.
>
> The `fixed_ci_*` columns come from the `gaps.csv` of the `analyze` rerun on a CPU (`outputs/e1-cpu-verification/cpu/`).
> With the original Kaggle `gaps.csv`, 4 cells differ by at most 6e-5 (L3/L2 CI bounds and `width_ratio`); no number in the paper changes.
>
> ```bash
> runs=outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs
> uv run --locked python experiments/e1_core/workflows/e1_calibration_bootstrap.py \
>   --run $runs/siglip2_b16__dollarstreet__en3 --run $runs/clip_l14__dollarstreet__en3 \
>   --fixed outputs/e1-cpu-verification/cpu/gaps.csv --output <new folder>
> ```

## Question

The pipeline's bootstrap resamples households in the compared groups but keeps the temperature (fitted on L4-dev)
and the thresholds (fitted on L4-calib) fixed. So the CIs do not reflect that the temperature and thresholds are
themselves estimated from only 49 and 48 households. Here each bootstrap draw:
1. Resamples households in L4-dev, L4-calib, L4-test, L1, L2 and L3.
2. Refits the temperature on the resampled L4-dev, with the protocol's grid.
3. Refits all three fixed thresholds (coverage 80%, coverage 50%, risk 20%) on the resampled L4-calib.
4. Recomputes the gap between each group and L4-test.

2,000 draws, seed 0, with the draws shared by both models.

## Results (L1 − L4-test)

| Model | Metric | Δ | Old CI (fixed) | New CI (refitted) | Width new / old |
|---|---|---:|---|---|---:|
| CLIP | Accuracy | −0.353 | [−0.402, −0.303] | [−0.400, −0.305] | 0.97 |
| CLIP | AUROC_f | −0.115 | [−0.161, −0.073] | [−0.162, −0.072] | 1.02 |
| CLIP | Coverage, 80% threshold | −0.338 | [−0.396, −0.275] | [−0.393, −0.255] | 1.15 |
| CLIP | Risk, 80% threshold | +0.146 | [0.094, 0.198] | [0.098, 0.219] | 1.17 |
| CLIP | Risk, 20% risk rule | +0.343 | [0.289, 0.395] | [0.287, 0.391] | 0.98 |
| SigLIP 2 | Accuracy | −0.366 | [−0.415, −0.316] | [−0.417, −0.315] | 1.04 |
| SigLIP 2 | AUROC_f | −0.125 | [−0.173, −0.071] | [−0.179, −0.071] | 1.05 |
| SigLIP 2 | Coverage, 80% threshold | −0.363 | [−0.413, −0.307] | [−0.419, −0.308] | 1.05 |
| SigLIP 2 | Risk, 80% threshold | +0.163 | [0.107, 0.217] | [0.107, 0.227] | 1.10 |
| SigLIP 2 | Risk, 20% risk rule | +0.357 | [0.308, 0.405] | [0.304, 0.405] | 1.04 |

Full table (with L2, L3, and coverage and risk under all three rules): `calibration_bootstrap.csv`.

## Reading the results

- **No conclusion changes.** For the main comparisons the CIs widen by at most 17% and still exclude 0.
- **The temperature is fairly stable.** CLIP picks T = 1.0 in 85% of draws; SigLIP 2 picks T = 0.75 in 73% of draws,
  and 1.0 otherwise (`calibration_fits.json`).
- **The threshold is the most uncertain part.** The 80%-coverage threshold ranges over 0.80–0.94 (CLIP) and
  0.82–0.95 (SigLIP 2) within the 95% interval. That is why the coverage of the 20% risk rule has a CI 1.8–2.1 times
  wider.
- **One CI touches 0.** Under the strict rule (coverage 50%), SigLIP 2's Δrisk has CI [−0.003, 0.080]: not enough
  evidence that L1 risk is higher than L4-test at this threshold. The paper draws no conclusion on that gap and
  reports only the risk and coverage.
- AUROC_f barely changes because the temperature moves only between two adjacent grid values.
