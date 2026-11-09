import numpy as np


def classification(y, pred, num_classes):
    """Accuracy and macro F1 (macro F1 exposes a model that collapses onto one class)."""
    y, pred = np.asarray(y), np.asarray(pred)
    f1 = []
    for c in range(num_classes):
        tp = np.sum((pred == c) & (y == c))
        denom = np.sum(pred == c) + np.sum(y == c)
        f1.append(2 * tp / denom if denom else 0.0)
    return {"n": len(y), "accuracy": float(np.mean(y == pred)), "macro_f1": float(np.mean(f1))}


def paired_bootstrap(y, a, b, seed=42, resamples=2000):
    """Accuracy of b minus a on the same images, with a class-stratified bootstrap 95% CI."""
    y, a, b = map(np.asarray, (y, a, b))
    delta = (b == y).astype(float) - (a == y).astype(float)
    rng = np.random.default_rng(seed)
    total = np.zeros(resamples)
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)
        total += delta[rng.choice(idx, (resamples, len(idx)))].sum(axis=1)
    return {"delta_accuracy": float(delta.mean()),
            "ci95": np.quantile(total / len(y), [0.025, 0.975]).tolist(),
            "agreement": float(np.mean(a == b))}
