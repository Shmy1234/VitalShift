from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


class Predictor(Protocol):
    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]: ...


class LogisticPredictor:
    def __init__(self, x: NDArray[np.float64], y: NDArray[np.int64]) -> None:
        self._pipeline = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        self._pipeline.fit(x, y)

    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]:
        return np.asarray(self._pipeline.predict_proba(x)[:, 1], dtype=np.float64)
