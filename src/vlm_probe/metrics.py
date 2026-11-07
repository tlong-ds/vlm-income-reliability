import numpy as np


def classification(y, pred, class_count):
    y, pred = np.asarray(y), np.asarray(pred)
    confusion = np.zeros((class_count, class_count), dtype=int)
    np.add.at(confusion, (y, pred), 1)
    support = confusion.sum(axis=1)
    recall = np.divide(confusion.diagonal(), support,
                       out=np.zeros(class_count, dtype=float), where=support > 0)
    precision = np.divide(confusion.diagonal(), confusion.sum(axis=0),
                          out=np.zeros(class_count, dtype=float),
                          where=confusion.sum(axis=0) > 0)
    f1 = np.divide(2 * precision * recall, precision + recall,
                   out=np.zeros(class_count, dtype=float), where=(precision + recall) > 0)
    return {"n": len(y), "accuracy": float(np.mean(y == pred)),
            "macro_f1": float(f1.mean()), "balanced_accuracy": float(recall[support > 0].mean()),
            "per_class_recall": recall.tolist(), "support": support.tolist(),
            "confusion_matrix": confusion.tolist()}


def paired_comparison(y, a, b, seed=42, resamples=2000):
    """b minus a, paired stratified bootstrap; resample images within each class."""
    y, a, b = map(np.asarray, (y, a, b))
    delta = (b == y).astype(float) - (a == y).astype(float)
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(y == label) for label in np.unique(y)]
    samples = np.zeros(resamples)
    for group in groups:
        samples += delta[rng.choice(group, (resamples, len(group)), replace=True)].sum(axis=1)
    samples /= len(y)
    return {"delta_accuracy_b_minus_a": float(delta.mean()),
            "paired_stratified_bootstrap_95ci": np.quantile(samples, [.025, .975]).tolist(),
            "prediction_agreement": float(np.mean(a == b)),
            "both_correct": int(np.sum((a == y) & (b == y))),
            "a_only_correct": int(np.sum((a == y) & (b != y))),
            "b_only_correct": int(np.sum((a != y) & (b == y))),
            "both_wrong": int(np.sum((a != y) & (b != y))),
            "resamples": resamples, "seed": seed}
