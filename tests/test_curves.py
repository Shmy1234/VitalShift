import numpy as np

from vitalshift.curves import ROC_GRID, reliability_counts, roc_on_grid
from vitalshift.metrics import ECE_BINS


def test_roc_on_grid_is_monotone_and_spans_unit_square() -> None:
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 500)
    score = y + rng.normal(0.0, 1.0, 500)
    tpr = roc_on_grid(y, score)
    assert tpr.shape == ROC_GRID.shape
    assert np.all(np.diff(tpr) >= 0.0)
    assert tpr[-1] == 1.0


def test_perfect_scorer_reaches_full_recall_immediately() -> None:
    y = np.array([0, 0, 1, 1])
    tpr = roc_on_grid(y, np.array([0.1, 0.2, 0.8, 0.9]))
    assert tpr[1] == 1.0


def test_reliability_counts_cover_every_prediction() -> None:
    y = np.array([0, 1, 1, 0, 1])
    probability = np.array([0.05, 0.95, 1.0, 0.5, 0.55])
    counts, prediction_sums, positive_sums = reliability_counts(y, probability)
    assert counts.shape == (ECE_BINS,)
    assert counts.sum() == 5
    assert positive_sums.sum() == 3
    assert np.isclose(prediction_sums.sum(), probability.sum())
    assert counts[9] == 2
