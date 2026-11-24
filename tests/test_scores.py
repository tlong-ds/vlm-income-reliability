import numpy as np
import pytest

from vlm_probe.scores import compute, fit_pid, fit_temperature, pid_score, softmax


def test_pid_reference_and_zero_disagreement():
    logits = np.array([[[2., 0.], [0., 2.]]])
    q = softmax(logits)
    mu = q.mean(axis=1)
    d = (q * np.log(q / mu[:, None])).sum(axis=-1).mean(axis=1)
    np.testing.assert_allclose(pid_score(logits, np.zeros(2), 1, 1), 1 / d)
    np.testing.assert_allclose(pid_score(np.zeros((2, 3, 2)), np.zeros(3), 1, 1), 1e10)


def test_fit_pid_ties_choose_smallest_pair_and_need_both_outcomes():
    rng = np.random.default_rng(0)
    per_template = rng.normal(size=(12, 3, 4))
    correct = np.arange(12) % 2 == 0
    fitted = fit_pid(per_template, correct, [1, .1], [1, .1])
    assert set(fitted) == {"tau", "tau_a", "quality", "fit_auroc_f"}
    tied = fit_pid(np.zeros((12, 3, 4)), correct, [1, .1], [1, .1])  # every AUROC_f is 0.5
    assert (tied["tau"], tied["tau_a"]) == (.1, .1)
    assert fit_pid(per_template, np.ones(12, bool), [1], [1]) is None


def test_temperature_recovers_generating_scale():
    rng = np.random.default_rng(1)
    logits = rng.normal(scale=4, size=(4000, 5))
    labels = np.array([rng.choice(5, p=p) for p in softmax(logits / 2)])
    assert fit_temperature(logits, labels, [.5, 1, 2, 4]) == 2
    with pytest.raises(ValueError, match="positive"):
        fit_temperature(logits, labels, [0, 1])


def test_scores_follow_the_ensemble_prediction():
    cosine = np.array([[.9, .1, 0.], [.4, .35, .3]])
    logits = 10 * cosine
    per_template = np.stack([logits, logits, logits[:, ::-1]], axis=1)  # third template disagrees
    s = compute(per_template, logits, cosine, 1., names=("msp", "entropy", "margin",
                                                         "agreement"))
    assert s["msp"][0] > s["msp"][1] and s["entropy"][0] > s["entropy"][1]
    np.testing.assert_allclose(s["margin"], [.8, .05])
    np.testing.assert_allclose(s["agreement"], [2 / 3, 2 / 3])
    assert "pid" not in compute(per_template, logits, cosine, 1., None)
    with pytest.raises(ValueError, match="Unknown"):
        compute(per_template, logits, cosine, 1., names=("msp", "vibes"))
