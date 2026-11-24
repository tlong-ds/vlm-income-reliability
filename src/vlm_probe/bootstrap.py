"""Household cluster bootstrap.

A draw resamples households with replacement and brings every image of each drawn household,
so images of one household are never treated as independent. Draws are made once per group and
reused for every score and checkpoint (paired); different groups are drawn independently.
The frozen source thresholds are not resampled: CIs exclude calibration uncertainty.
"""
import numpy as np


def cluster_draws(clusters, resamples, rng):
    """List of index arrays into `clusters` (one per resample)."""
    _, inverse = np.unique(np.asarray(clusters), return_inverse=True)
    members = [np.flatnonzero(inverse == k) for k in range(inverse.max() + 1)]
    return [np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])
            for _ in range(resamples)]


def interval(values):
    """95% percentile interval over resamples where the statistic is defined."""
    valid = [v for v in values if v is not None and np.isfinite(v)]
    low, high = np.quantile(valid, [0.025, 0.975]).tolist() if len(valid) >= 2 else (None, None)
    return dict(ci_low=low, ci_high=high, valid_resamples=len(valid))
