import numpy as np
from numpy.typing import NDArray
from sklearn.metrics import roc_auc_score

ECE_BINS = 10
BOOTSTRAP_RESAMPLES = 1000
CONFIDENCE_LEVEL = 0.95


def auroc(y: NDArray[np.int64], score: NDArray[np.float64]) -> float:
    return float(roc_auc_score(y, score))


def check_calibration_inputs(y: NDArray[np.int64], probability: NDArray[np.float64]) -> None:
    if len(y) == 0 or y.shape != probability.shape:
        raise ValueError("calibration needs aligned nonempty labels and probabilities")
    if not np.isin(y, (0, 1)).all():
        raise ValueError("calibration labels must be binary")
    if not (np.isfinite(probability).all() and ((probability >= 0) & (probability <= 1)).all()):
        raise ValueError("calibration probabilities must be finite and within [0, 1]")


def ece(y: NDArray[np.int64], probability: NDArray[np.float64]) -> float:
    check_calibration_inputs(y, probability)
    bins = np.minimum((probability * ECE_BINS).astype(int), ECE_BINS - 1)
    total = 0.0
    for index in range(ECE_BINS):
        selected = bins == index
        if selected.any():
            gap = abs(y[selected].mean() - probability[selected].mean())
            total += gap * selected.sum() / len(y)
    return float(total)


def bootstrap_interval(
    values: NDArray[np.float64], rng: np.random.Generator
) -> tuple[float, float, float]:
    draws = rng.integers(0, len(values), (BOOTSTRAP_RESAMPLES, len(values)))
    means = values[draws].mean(axis=1)
    tail = (1.0 - CONFIDENCE_LEVEL) / 2.0
    low, high = np.quantile(means, [tail, 1.0 - tail])
    return float(values.mean()), float(low), float(high)
