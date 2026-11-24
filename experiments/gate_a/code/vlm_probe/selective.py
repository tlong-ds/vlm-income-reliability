"""Selective-prediction primitives (numpy only): scores, thresholds, risk/coverage, bootstrap.

Definitions follow the v2 proposal (18/11/2026): risk = wrong / accepted, coverage = accepted / N,
risk is undefined (NaN) when nothing is accepted. Scores are *not* calibrated probabilities.
"""

import math

import numpy as np


def softmax(logits, temperature=1.0):
    z = np.asarray(logits, dtype=np.float64) / temperature
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def fit_temperature(logits, y, grid=None):
    """Temperature minimising NLL on a held-out source-dev set (grid search, no autograd)."""
    grid = np.geomspace(0.05, 20.0, 60) if grid is None else grid
    y = np.asarray(y)
    best, best_nll = 1.0, np.inf
    for t in grid:
        p = softmax(logits, t)
        nll = -np.log(np.clip(p[np.arange(len(y)), y], 1e-12, None)).mean()
        if nll < best_nll:
            best, best_nll = float(t), float(nll)
    return best


def scores(logits, temperature=1.0):
    """Return prediction and two confidence scores (higher = trust more): MSP and top-2 margin."""
    p = softmax(logits, temperature)
    order = np.argsort(-p, axis=1)[:, :2]
    top = np.take_along_axis(p, order, axis=1)
    return {"pred": order[:, 0], "msp": top[:, 0], "margin": top[:, 0] - top[:, 1]}


def auroc_f(conf, correct):
    """P(conf_correct > conf_wrong), ties count 1/2. NaN if one side is empty."""
    conf, correct = np.asarray(conf), np.asarray(correct, dtype=bool)
    pos, neg = conf[correct], conf[~correct]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    ranks = _rankdata(np.concatenate([pos, neg]))
    return float((ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def _rankdata(x):
    order = np.argsort(x, kind="stable")
    ranks = np.empty(len(x), dtype=float)
    ranks[order] = np.arange(1, len(x) + 1)
    sx = x[order]
    start = 0
    for i in range(1, len(x) + 1):
        if i == len(x) or sx[i] != sx[start]:
            if i - start > 1:
                ranks[order[start:i]] = (start + 1 + i) / 2
            start = i
    return ranks


def risk_coverage(conf, correct):
    """Risk-coverage curve over thresholds in descending confidence. Returns (coverage, risk)."""
    conf, correct = np.asarray(conf), np.asarray(correct, dtype=bool)
    o = np.argsort(-conf, kind="stable")
    wrong = np.cumsum(~correct[o])
    n = np.arange(1, len(o) + 1)
    return n / len(o), wrong / n


def aurc(conf, correct):
    cov, risk = risk_coverage(conf, correct)
    return float(risk.mean()) if len(cov) else float("nan")


def quantile_threshold(conf, coverage):
    """Largest tau such that at least `coverage` of the images have conf >= tau."""
    s = np.sort(np.asarray(conf))[::-1]
    k = max(1, math.ceil(coverage * len(s)))
    return float(s[k - 1])


def risk_at_coverage(conf, correct, coverage, seed=0):
    """Risk of the top ceil(coverage*N) images by confidence, EXACTLY that coverage.

    Ties (common when softmax saturates near 1) are broken by a fixed random permutation, so
    two systems are compared at identical coverage instead of whatever a tie block allows.
    """
    conf, correct = np.asarray(conf), np.asarray(correct, dtype=bool)
    k = max(1, math.ceil(coverage * len(conf)))
    tie = np.random.default_rng(seed).permutation(len(conf))
    order = np.lexsort((tie, -conf))[:k]
    return float((~correct[order]).mean())


def apply_threshold(conf, correct, tau):
    conf, correct = np.asarray(conf), np.asarray(correct, dtype=bool)
    keep = conf >= tau
    n_acc = int(keep.sum())
    n_wrong = int((~correct[keep]).sum())
    return {"n": len(conf), "n_accepted": n_acc, "n_wrong_accepted": n_wrong,
            "coverage": n_acc / len(conf) if len(conf) else float("nan"),
            "risk": n_wrong / n_acc if n_acc else float("nan"),
            "confident_error_rate": n_wrong / len(conf) if len(conf) else float("nan")}


def clopper_pearson_upper(errors, n, alpha):
    """One-sided (1-alpha) upper bound on a binomial rate; scipy-free (bisection on the CDF)."""
    if n == 0 or errors >= n:
        return 1.0
    i = np.arange(0, errors + 1)
    log_choose = np.concatenate([[0.0], np.cumsum(np.log(n - np.arange(0, n)) -
                                                  np.log(np.arange(1, n + 1)))])[i]

    def cdf(p):  # P(X <= errors | n, p)
        terms = log_choose + i * math.log(p) + (n - i) * math.log1p(-p)
        m = terms.max()
        return float(np.exp(m) * np.exp(terms - m).sum())

    lo, hi = 1e-12, 1 - 1e-12
    for _ in range(60):
        mid = (lo + hi) / 2
        if cdf(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def sgr_threshold(conf, correct, r_star, delta=0.05):
    """Selection with Guaranteed Risk (Geifman & El-Yaniv, 2017).

    Binary search over thresholds, each step tested at delta/k so the union holds at delta.
    Returns {"tau", "coverage", "risk_bound"} or None when no threshold certifies r_star.
    The guarantee is for the source distribution only; it says nothing about the target.
    """
    conf, correct = np.asarray(conf), np.asarray(correct, dtype=bool)
    s = np.sort(conf)
    m = len(s)
    if m < 2:
        return None
    k = max(1, math.ceil(math.log2(m)))
    zmin, zmax, best = 0, m - 1, None
    for _ in range(k):
        z = math.ceil((zmin + zmax) / 2)
        tau = s[z]
        keep = conf >= tau
        n = int(keep.sum())
        e = int((~correct[keep]).sum())
        bound = clopper_pearson_upper(e, n, delta / k)
        if bound < r_star:
            zmax, best = z, {"tau": float(tau), "coverage": n / m, "risk_bound": bound}
        else:
            zmin = z
    return best


def bootstrap_ci(stat_fn, n, groups=None, resamples=1000, seed=0):
    """95% percentile CI of stat_fn(index_array); resamples images, or whole groups if given."""
    rng = np.random.default_rng(seed)
    out = np.empty(resamples)
    if groups is None:
        for b in range(resamples):
            out[b] = stat_fn(rng.integers(0, n, n))
    else:
        groups = np.asarray(groups)
        members = [np.flatnonzero(groups == g) for g in np.unique(groups)]
        for b in range(resamples):
            pick = rng.integers(0, len(members), len(members))
            out[b] = stat_fn(np.concatenate([members[i] for i in pick]))
    out = out[~np.isnan(out)]
    if len(out) < resamples * 0.5:
        return [float("nan"), float("nan")]
    return np.quantile(out, [0.025, 0.975]).tolist()
