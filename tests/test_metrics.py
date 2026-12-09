import numpy as np
import pytest

from vitalshift.metrics import auroc, bootstrap_interval, ece


def test_auroc_of_perfect_ranking_is_one() -> None:
    assert auroc(np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9])) == 1.0


def test_ece_of_calibrated_constant_prediction_is_zero() -> None:
    y = np.array([1, 0, 1, 0])
    assert ece(y, np.full(4, 0.5)) == pytest.approx(0.0)


def test_ece_of_confidently_wrong_prediction_is_large() -> None:
    y = np.zeros(10, dtype=int)
    assert ece(y, np.full(10, 0.95)) == pytest.approx(0.95)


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
