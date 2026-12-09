from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from vitalshift.physiology import Cohort


@dataclass(frozen=True, slots=True)
class ObservationPolicy:
    base_rates: tuple[float, ...]
    informativeness: float


@dataclass(frozen=True, slots=True)
class Observations:
    values: NDArray[np.float64]
    mask: NDArray[np.bool_]


def measurement_probability(
    latent: NDArray[np.float64], policy: ObservationPolicy
) -> NDArray[np.float64]:
    rates = np.asarray(policy.base_rates)
    logits = np.log(rates / (1.0 - rates))[None, None, :]
    shifted = logits + policy.informativeness * latent[:, :, None]
    return np.asarray(1.0 / (1.0 + np.exp(-shifted)))


def observe(cohort: Cohort, policy: ObservationPolicy, rng: np.random.Generator) -> Observations:
    probability = measurement_probability(cohort.latent, policy)
    mask = rng.random(probability.shape) < probability
    values = np.where(mask, cohort.signals, np.nan)
    return Observations(values=values, mask=mask)
