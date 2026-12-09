from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

NO_ONSET = -1
LOADINGS = np.array([1.0, -0.8, 0.9])
SIGNAL_NOISE = 0.5
PRECURSOR_STEPS = 6
EVENT_SHIFT = 2.0
EARLIEST_ONSET = 8


@dataclass(frozen=True, slots=True)
class PhysiologyConfig:
    n_steps: int = 48
    event_probability: float = 0.35
    persistence: float = 0.9
    innovation: float = 0.3


@dataclass(frozen=True, slots=True)
class Cohort:
    latent: NDArray[np.float64]
    signals: NDArray[np.float64]
    onset: NDArray[np.int64]


def _baseline_latent(
    rng: np.random.Generator, n_patients: int, config: PhysiologyConfig
) -> NDArray[np.float64]:
    latent = np.empty((n_patients, config.n_steps))
    latent[:, 0] = rng.normal(0.0, 0.5, n_patients)
    shocks = rng.normal(0.0, config.innovation, (n_patients, config.n_steps))
    for step in range(1, config.n_steps):
        latent[:, step] = config.persistence * latent[:, step - 1] + shocks[:, step]
    return latent


def _draw_onsets(
    rng: np.random.Generator, n_patients: int, config: PhysiologyConfig
) -> NDArray[np.int64]:
    has_event = rng.random(n_patients) < config.event_probability
    times = rng.integers(EARLIEST_ONSET, config.n_steps, n_patients)
    return np.where(has_event, times, NO_ONSET).astype(np.int64)


def _event_ramp(onset: NDArray[np.int64], n_steps: int) -> NDArray[np.float64]:
    steps = np.arange(n_steps)[None, :]
    progress = (steps - (onset[:, None] - PRECURSOR_STEPS)) / PRECURSOR_STEPS
    ramp = np.clip(progress, 0.0, 1.0) * EVENT_SHIFT
    return np.where(onset[:, None] == NO_ONSET, 0.0, ramp)


def generate_cohort(rng: np.random.Generator, n_patients: int, config: PhysiologyConfig) -> Cohort:
    onset = _draw_onsets(rng, n_patients, config)
    latent = _baseline_latent(rng, n_patients, config) + _event_ramp(onset, config.n_steps)
    noise = rng.normal(0.0, SIGNAL_NOISE, (n_patients, config.n_steps, len(LOADINGS)))
    signals = latent[:, :, None] * LOADINGS[None, None, :] + noise
    return Cohort(latent=latent, signals=signals, onset=onset)
