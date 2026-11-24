"""Selective-prediction metrics. Scores: higher = keep. Tied scores are kept or dropped together.

AUROC_f   P(score of a correct prediction > score of a wrong one), ties count 1/2. Ranking only.
AUGRC     area under generalized risk (accepted errors / all samples) vs coverage
          = (1 - AUROC_f) acc (1 - acc) + (1 - acc)^2 / 2   (Traub et al., 2024)
AURC      area under selective risk vs coverage (right-endpoint rule per tie group)
Fixed-threshold risk (threshold from source calibration) and matched-coverage risk are
different measurements; risk rising at a threshold does not imply worse ranking.
"""
import numpy as np


def curve(scores, correct):
    """Coverage, selective risk, threshold and accepted errors at each tie-group end."""
    order = np.argsort(-scores, kind="stable")
    ordered = scores[order]
    ends = np.r_[np.flatnonzero(ordered[:-1] != ordered[1:]), len(ordered) - 1]
    kept = ends + 1
    errors = np.cumsum(~correct[order])[ends]
    return kept / len(ordered), errors / kept, ordered[ends], errors


def auroc(scores, correct):
    """Mann-Whitney AUROC with average ranks; None when only one outcome is present."""
    correct = np.asarray(correct, bool)
    n1 = int(correct.sum())
    n0 = len(correct) - n1
    if n1 == 0 or n0 == 0:
        return None
    order = np.argsort(scores, kind="stable")
    ordered = scores[order]
    starts = np.r_[0, np.flatnonzero(ordered[1:] != ordered[:-1]) + 1]
    stops = np.r_[starts[1:], len(ordered)]
    ranks = np.empty(len(ordered))
    ranks[order] = np.repeat((starts + stops + 1) / 2, stops - starts)
    return float((ranks[correct].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def _aurc(coverage, risk):
    return float(np.sum(risk * np.diff(np.r_[0, coverage])))


def _augrc(coverage, errors, n):
    x, y = np.r_[0, coverage], np.r_[0, errors / n]
    return float(np.sum(np.diff(x) * (y[1:] + y[:-1]) / 2))


def _at_coverage(coverage, risk, level):
    ok = np.flatnonzero(coverage <= level + 1e-12)
    return (float(coverage[ok[-1]]), float(risk[ok[-1]])) if len(ok) else (0.0, None)


def aurc(scores, correct):
    coverage, risk, _, _ = curve(scores, correct)
    return _aurc(coverage, risk)


def augrc(scores, correct):
    coverage, _, _, errors = curve(scores, correct)
    return _augrc(coverage, errors, len(scores))


def risk_at_coverage(scores, correct, level):
    """(achieved coverage, risk) at the largest achievable coverage <= level."""
    coverage, risk, _, _ = curve(scores, correct)
    return _at_coverage(coverage, risk, level)


def threshold(scores, correct, kind, value):
    """Score threshold chosen on calibration rows. kind='coverage': largest achievable coverage
    <= value. kind='risk': largest coverage whose selective risk <= value. None if no nonempty
    selection qualifies (an empty selection never counts as risk 0)."""
    coverage, risk, thresholds, _ = curve(scores, correct)
    if kind == "coverage":
        ok = np.flatnonzero(coverage <= value + 1e-12)
    elif kind == "risk":
        ok = np.flatnonzero(risk <= value)
    else:
        raise ValueError(f"Unknown threshold kind {kind!r}")
    return float(thresholds[ok[-1]]) if len(ok) else None


def at_threshold(scores, correct, t):
    keep = scores >= t
    return float(keep.mean()), float((~correct[keep]).mean()) if keep.any() else None


def statistics(scores, correct, coverage_grid=(), thresholds=None):
    """Point metrics for one group. thresholds: name -> frozen source threshold (or None)."""
    coverage, risk, _, errors = curve(scores, correct)  # once: this runs inside the bootstrap
    out = dict(accuracy=float(correct.mean()), auroc_f=auroc(scores, correct),
               augrc=_augrc(coverage, errors, len(scores)), aurc=_aurc(coverage, risk))
    for level in coverage_grid:
        out[f"coverage_at_{level}"], out[f"risk_at_{level}"] = _at_coverage(coverage, risk, level)
    for name, t in (thresholds or {}).items():
        out[f"{name}_coverage"], out[f"{name}_risk"] = (None, None) if t is None else \
            at_threshold(scores, correct, t)
    return out


def class_standardized_auroc(groups, weights):
    """Weighted mean of within-class AUROC_f. groups: class -> (scores, correct). Classes whose
    AUROC_f is undefined in this sample are dropped and the weights renormalized."""
    values = {c: auroc(*groups[c]) for c in weights if c in groups}
    values = {c: v for c, v in values.items() if v is not None}
    if not values:
        return None
    total = sum(weights[c] for c in values)
    return float(sum(weights[c] * v for c, v in values.items()) / total)
