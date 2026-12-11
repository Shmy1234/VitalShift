import numpy as np
import pytest

from vitalshift.metrics import auroc, bootstrap_interval, ece


def test_auroc_of_perfect_ranking_is_one() -> None:
    assert auroc(np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9])) == 1.0


def test_auroc_of_reversed_and_constant_rankings() -> None:
    y = np.array([0, 0, 1, 1], dtype=np.int64)
    assert auroc(y, np.array([0.9, 0.8, 0.2, 0.1])) == pytest.approx(0.0)
    assert auroc(y, np.full(4, 0.5)) == pytest.approx(0.5)


def test_auroc_is_invariant_under_strictly_increasing_score_transforms() -> None:
    rng = np.random.default_rng(12)
    y = rng.integers(0, 2, 120, dtype=np.int64)
    scores = rng.uniform(0.01, 0.99, 120)
    base = auroc(y, scores)
    assert auroc(y, np.exp(3.0 * scores) + 10.0) == pytest.approx(base)
    assert auroc(y, np.log(scores)) == pytest.approx(base)


def test_ece_of_calibrated_constant_prediction_is_zero() -> None:
    y = np.array([1, 0, 1, 0])
    assert ece(y, np.full(4, 0.5)) == pytest.approx(0.0)


def test_ece_of_confidently_wrong_prediction_is_large() -> None:
    y = np.zeros(10, dtype=int)
    assert ece(y, np.full(10, 0.95)) == pytest.approx(0.95)


def test_ece_handles_boundary_probabilities_and_exact_multi_bin_value() -> None:
    y = np.array([0, 0, 1, 1], dtype=np.int64)
    probs = np.array([0.0, 0.05, 0.95, 1.0], dtype=np.float64)
    expected = 0.5 * abs(0.0 - 0.025) + 0.5 * abs(1.0 - 0.975)
    assert ece(y, probs) == pytest.approx(expected)


def test_ece_is_permutation_invariant_and_bounded() -> None:
    rng = np.random.default_rng(17)
    y = rng.integers(0, 2, 100, dtype=np.int64)
    probs = rng.uniform(0.0, 1.0, 100)
    order = rng.permutation(100)
    score = ece(y, probs)
    assert 0.0 <= score <= 1.0
    assert ece(y[order], probs[order]) == pytest.approx(score)


def test_bootstrap_interval_brackets_the_mean() -> None:
    values = np.linspace(0.6, 0.8, 10)
    mean, low, high = bootstrap_interval(values, np.random.default_rng(0))
    assert low <= mean <= high
    assert mean == pytest.approx(0.7)


def test_bootstrap_interval_is_deterministic() -> None:
    values = np.linspace(0.0, 1.0, 10)
    first = bootstrap_interval(values, np.random.default_rng(1))
    second = bootstrap_interval(values, np.random.default_rng(1))
    assert first == second


def test_bootstrap_interval_collapses_on_constant_values() -> None:
    values = np.full(12, 0.42, dtype=np.float64)
    mean, low, high = bootstrap_interval(values, np.random.default_rng(3))
    assert mean == pytest.approx(0.42)
    assert low == pytest.approx(0.42)
    assert high == pytest.approx(0.42)


def test_bootstrap_interval_is_affine_equivariant() -> None:
    values = np.array([0.1, 0.25, 0.4, 0.55, 0.7, 0.85], dtype=np.float64)
    shift, scale = 1.5, 2.5
    mean, low, high = bootstrap_interval(values, np.random.default_rng(9))
    s_mean, s_low, s_high = bootstrap_interval(values * scale + shift, np.random.default_rng(9))
    assert s_mean == pytest.approx(mean * scale + shift)
    assert s_low == pytest.approx(low * scale + shift)
    assert s_high == pytest.approx(high * scale + shift)
