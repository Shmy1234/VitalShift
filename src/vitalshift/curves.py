import numpy as np
from numpy.typing import NDArray
from sklearn.metrics import roc_curve

from vitalshift.metrics import ECE_BINS, check_calibration_inputs

ROC_POINTS = 51
ROC_GRID = np.linspace(0.0, 1.0, ROC_POINTS)


def roc_on_grid(y: NDArray[np.int64], score: NDArray[np.float64]) -> NDArray[np.float64]:
    fpr, tpr, _ = roc_curve(y, score)
    return np.asarray(np.interp(ROC_GRID, fpr, tpr), dtype=np.float64)


def reliability_counts(
    y: NDArray[np.int64], probability: NDArray[np.float64]
) -> tuple[NDArray[np.int64], NDArray[np.float64], NDArray[np.float64]]:
    check_calibration_inputs(y, probability)
    bins = np.minimum((probability * ECE_BINS).astype(int), ECE_BINS - 1)
    counts = np.bincount(bins, minlength=ECE_BINS).astype(np.int64)
    prediction_sums = np.asarray(
        np.bincount(bins, weights=probability, minlength=ECE_BINS), dtype=np.float64
    )
    positive_sums = np.asarray(
        np.bincount(bins, weights=y.astype(np.float64), minlength=ECE_BINS), dtype=np.float64
    )
    return counts, prediction_sums, positive_sums
