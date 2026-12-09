from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from vitalshift.physiology import NO_ONSET
from vitalshift.policy import Observations


@dataclass(frozen=True, slots=True)
class FeatureSet:
    x: NDArray[np.float64]
    y: NDArray[np.int64]
    patient: NDArray[np.int64]
    time: NDArray[np.int64]


def _window_features(observations: Observations, prediction_time: int) -> NDArray[np.float64]:
    mask = observations.mask[:, : prediction_time + 1, :]
    values = observations.values[:, : prediction_time + 1, :]
    n_patients, window, n_signals = mask.shape
    measured = mask.any(axis=1)
    last_index = window - 1 - np.argmax(mask[:, ::-1, :], axis=1)
    rows = np.arange(n_patients)[:, None]
    signals = np.arange(n_signals)[None, :]
    last_value = np.where(measured, values[rows, last_index, signals], 0.0)
    hours_since = np.where(measured, window - 1 - last_index, window)
    counts = mask.sum(axis=1)
    stacked = np.stack([last_value, measured, hours_since, counts], axis=2)
    return stacked.reshape(n_patients, -1).astype(np.float64)


def _labels(
    onset: NDArray[np.int64], prediction_time: int, horizon: int
) -> tuple[NDArray[np.bool_], NDArray[np.int64]]:
    has_event = onset != NO_ONSET
    already = has_event & (onset <= prediction_time)
    soon = has_event & (onset > prediction_time) & (onset <= prediction_time + horizon)
    return ~already, soon.astype(np.int64)


def build_features(
    onset: NDArray[np.int64],
    observations: Observations,
    prediction_times: tuple[int, ...],
    horizon: int,
) -> FeatureSet:
    xs, ys, patients, times = [], [], [], []
    for prediction_time in prediction_times:
        eligible, labels = _labels(onset, prediction_time, horizon)
        features = _window_features(observations, prediction_time)
        xs.append(features[eligible])
        ys.append(labels[eligible])
        ids = np.flatnonzero(eligible)
        patients.append(ids)
        times.append(np.full(len(ids), prediction_time))
    return FeatureSet(
        x=np.concatenate(xs),
        y=np.concatenate(ys),
        patient=np.concatenate(patients).astype(np.int64),
        time=np.concatenate(times).astype(np.int64),
    )
