"""Confidence scores over a run's ensemble prediction. Higher always means "keep".

Ensemble = mean template embedding per class, renormalized: the same prediction the runner
writes to predictions.csv. Logits = logit_scale * cosine (+ logit_bias); raw softmax is a
selector convention, not a calibrated probability (SigLIP is trained with a sigmoid loss).
"""
import numpy as np

from .reliability import auroc

SCORES = ("msp", "entropy", "margin", "agreement", "pid")
DEFINITIONS = dict(
    msp="max softmax(ensemble logits / T)",
    entropy="negative entropy of softmax(ensemble logits / T)",
    margin="top-1 minus top-2 ensemble cosine (temperature-free)",
    agreement="fraction of templates whose argmax equals the ensemble prediction",
    pid="1 / max(quality-weighted KL disagreement between templates, 1e-10)  (P1 variant)")


def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def log_softmax(x):
    shifted = x - x.max(axis=-1, keepdims=True)
    return shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))


def ensemble(run, language):
    """(per-template logits N x T x C, ensemble logits N x C, ensemble cosine N x C)."""
    rows = run.template_rows(language)
    if not rows:
        raise ValueError(f"Run has no templates for language {language!r}")
    per_template = run.logits(rows).transpose(1, 0, 2).astype(float)
    proto = run.text_emb[rows].mean(axis=0)
    proto /= np.linalg.norm(proto, axis=-1, keepdims=True)
    cosine = (run.image_emb @ proto.T).astype(float)
    model = run.info["model"]
    logits = model["logit_scale"] * cosine + (model["logit_bias"] or 0.0)
    if not np.isfinite(per_template).all() or not np.isfinite(logits).all():
        raise ValueError("Nonfinite logits")
    return per_template, logits, cosine


def fit_temperature(logits, labels, grid):
    """Grid value with the lowest NLL on the given (source-dev) rows; ties -> smallest."""
    grid = sorted(set(grid))
    if not grid or min(grid) <= 0:
        raise ValueError("Temperature grid needs positive values")
    rows = np.arange(len(labels))
    nll = [-log_softmax(logits / t)[rows, labels].mean() for t in grid]
    return float(grid[int(np.argmin(nll))])


def pid_score(per_template, quality, tau, tau_a):
    q = softmax(per_template)
    log_q = log_softmax(per_template)
    mu = (q * softmax(quality / tau)[None, :, None]).sum(axis=1)
    log_mu = np.log(np.maximum(mu, np.finfo(float).tiny))
    divergence = (q * (log_q - log_mu[:, None, :])).sum(axis=-1)
    d = (divergence * softmax(quality / tau_a)).sum(axis=1)
    return 1 / np.maximum(d, 1e-10)


def fit_pid(per_template, correct, tau_grid, tau_a_grid):
    """Template quality (ZPE-norm) and (tau, tau_a) maximizing AUROC_f on the given rows.
    Ties choose the smallest pair. None when the rows hold only correct or only wrong."""
    if correct.all() or not correct.any():
        return None
    quality = (per_template - per_template.mean(axis=0, keepdims=True)).max(axis=-1).mean(axis=0)
    best, best_auc = None, -1.0
    for tau in sorted(set(tau_grid)):
        for tau_a in sorted(set(tau_a_grid)):
            value = auroc(pid_score(per_template, quality, tau, tau_a), correct)
            if value > best_auc:
                best_auc, best = value, dict(tau=float(tau), tau_a=float(tau_a))
    return dict(**best, quality=quality.tolist(), fit_auroc_f=best_auc)


def compute(per_template, logits, cosine, temperature, pid=None, names=SCORES):
    """name -> N scores. 'pid' is skipped when its fit is unavailable."""
    pred = logits.argmax(axis=1)
    scaled = logits / temperature
    p, log_p = softmax(scaled), log_softmax(scaled)
    ordered = np.sort(cosine, axis=1)
    values = dict(msp=lambda: p.max(axis=1), entropy=lambda: (p * log_p).sum(axis=1),
                  margin=lambda: ordered[:, -1] - ordered[:, -2],
                  agreement=lambda: (per_template.argmax(axis=-1) == pred[:, None]).mean(axis=1))
    scores = {n: values[n]() for n in names if n in values}
    if "pid" in names and pid is not None:
        scores["pid"] = pid_score(per_template, np.array(pid["quality"]), pid["tau"], pid["tau_a"])
    unknown = set(names) - set(SCORES)
    if unknown:
        raise ValueError(f"Unknown scores: {sorted(unknown)}")
    return scores
