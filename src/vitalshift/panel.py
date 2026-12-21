from dataclasses import replace

import numpy as np
from numpy.typing import NDArray

from vitalshift.experiment import _stack
from vitalshift.features import FeatureSet, build_features
from vitalshift.physiology import Cohort, PhysiologyConfig, generate_cohort
from vitalshift.policy import Observations, observe
from vitalshift.sites import SITES, TRAIN_SITE, sample_policy

SEEDS = tuple(range(81601, 81621))


def panel(cohort: Cohort, rng: np.random.Generator) -> Observations:
    patients, steps, _ = cohort.signals.shape
    phase = rng.integers(6, size=(patients, 1))
    due = np.arange(steps) % 6 == phase
    mask = np.broadcast_to(due[:, :, None], cohort.signals.shape)
    return Observations(np.where(mask, cohort.signals, np.nan), mask)


def windows(cohort: Cohort, ids: NDArray[np.int64], obs: Observations) -> FeatureSet:
    features = build_features(cohort.onset, obs, (12, 24, 36), 6)
    return replace(features, patient=ids[features.patient])


def subset(cohort: Cohort, ids: NDArray[np.int64]) -> Cohort:
    return Cohort(cohort.latent[ids], cohort.signals[ids], cohort.onset[ids])


def design(seed: int) -> tuple[dict[str, FeatureSet], dict[str, FeatureSet]]:
    physiology, split, training, local, external = [
        np.random.default_rng(child) for child in np.random.SeedSequence(seed).spawn(5)
    ]
    cohort = generate_cohort(physiology, 1600, PhysiologyConfig())
    train, inside, outside = np.split(split.permutation(1600).astype(np.int64), [800, 1200])
    fitting = subset(cohort, train)
    source = SITES[TRAIN_SITE]
    repeats = [windows(fitting, train, observe(fitting, source, training)) for _ in range(4)]
    randomized = [
        windows(fitting, train, observe(fitting, sample_policy(training), training))
        for _ in range(4)
    ]
    methods = {"standard": repeats[0], "repeat": _stack(repeats), "randomized": _stack(randomized)}
    a, b = subset(cohort, inside), subset(cohort, outside)
    return methods, {
        "in_site": windows(a, inside, observe(a, source, local)),
        "external": windows(b, outside, panel(b, external)),
    }
