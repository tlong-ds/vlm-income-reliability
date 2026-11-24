import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import (
    at_threshold, augrc, aurc, auroc, class_standardized_auroc, curve, risk_at_coverage,
    statistics, threshold,
)


def test_curve_ties_and_empty_selection():
    scores = np.array([3., 2., 2., 1.])
    correct = np.array([True, True, False, False])
    coverage, risk, thresholds, errors = curve(scores, correct)
    np.testing.assert_allclose(coverage, [.25, .75, 1])
    np.testing.assert_allclose(risk, [0, 1 / 3, .5])
    assert thresholds.tolist() == [3, 2, 1] and errors.tolist() == [0, 1, 2]
    assert aurc(scores, correct) == pytest.approx(7 / 24)
    assert risk_at_coverage(scores, correct, .1) == (0., None)
    assert risk_at_coverage(scores, correct, .5) == (.25, 0.)
    assert aurc(scores, np.ones(4, bool)) == 0 and aurc(scores, np.zeros(4, bool)) == 1
    assert at_threshold(scores, correct, 4.) == (0., None)  # empty selection: risk undefined


@pytest.mark.parametrize("seed", range(5))
def test_auroc_matches_sklearn_and_augrc_identity(seed):
    rng = np.random.default_rng(seed)
    scores = rng.integers(0, 6, 200).astype(float)  # many ties
    correct = rng.random(200) < .3 + scores / 10
    value = auroc(scores, correct)
    assert value == pytest.approx(roc_auc_score(correct, scores))
    acc = correct.mean()
    assert augrc(scores, correct) == pytest.approx((1 - value) * acc * (1 - acc) +
                                                   (1 - acc) ** 2 / 2)


def test_auroc_undefined_with_one_outcome():
    assert auroc(np.arange(3.), np.ones(3, bool)) is None
    stats = statistics(np.arange(3.), np.zeros(3, bool), [.5], {"cov": 1., "none": None})
    assert stats["auroc_f"] is None and stats["none_risk"] is None
    assert stats["cov_coverage"] == pytest.approx(2 / 3) and stats["cov_risk"] == 1


def test_thresholds_keep_ties_together_and_can_be_unavailable():
    scores = np.array([3., 2., 2., 1.])
    correct = np.array([True, True, False, False])
    assert threshold(scores, correct, "risk", .34) == 2  # 3 kept, risk 1/3
    assert threshold(scores, correct, "coverage", .5) == 3  # 0.75 would exceed 0.5
    assert threshold(scores, correct, "coverage", .75) == 2
    assert threshold(np.ones(2), np.zeros(2, bool), "risk", 0) is None
    with pytest.raises(ValueError, match="kind"):
        threshold(scores, correct, "precision", .5)


def test_class_standardized_auroc_drops_undefined_classes():
    groups = {0: (np.array([2., 1.]), np.array([True, False])),       # AUROC 1
              1: (np.array([1., 2.]), np.array([True, False])),       # AUROC 0
              2: (np.array([1., 2.]), np.array([True, True]))}        # undefined
    assert class_standardized_auroc(groups, {0: 3, 1: 1, 2: 100}) == pytest.approx(.75)
    assert class_standardized_auroc({2: groups[2]}, {2: 1}) is None


def test_cluster_draws_keep_households_whole():
    homes = np.array(["a", "a", "a", "b", "c", "c"])
    for idx in cluster_draws(homes, 50, np.random.default_rng(0)):
        drawn = homes[idx]
        for h in set(drawn):
            assert (drawn == h).sum() % (homes == h).sum() == 0
        assert len(set(homes[idx])) >= 1
    first = cluster_draws(homes, 3, np.random.default_rng(1))
    second = cluster_draws(homes, 3, np.random.default_rng(1))
    assert all(np.array_equal(x, y) for x, y in zip(first, second))


def test_interval_needs_two_defined_resamples():
    assert interval([None, .2]) == dict(ci_low=None, ci_high=None, valid_resamples=1)
    assert interval([.1, None, .3])["valid_resamples"] == 2
