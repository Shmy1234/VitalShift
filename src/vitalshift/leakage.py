from collections.abc import Callable
from typing import Any

import numpy as np
from numpy.typing import NDArray

from vitalshift.errors import SettingsError
from vitalshift.experiment import ExperimentConfig
from vitalshift.features import _window_features, build_features
from vitalshift.physiology import NO_ONSET, generate_cohort
from vitalshift.policy import Observations, observe
from vitalshift.sites import SITES, TRAIN_SITE
from vitalshift.splits import patient_split

Extractor = Callable[[Observations, int], NDArray[np.float64]]
PROBE_PATIENTS = 16
PROBE_SIGNALS = 3
PROBE_STEPS = 48
PROBE_DENSITY = 0.5


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def future_invariant(rng: np.random.Generator, prediction_time: int, extractor: Extractor) -> bool:
    shape = (PROBE_PATIENTS, PROBE_STEPS, PROBE_SIGNALS)
    mask = rng.random(shape) < PROBE_DENSITY
    values = np.where(mask, rng.normal(size=shape), np.nan)
    future_mask = mask.copy()
    future_mask[:, prediction_time + 1 :, :] = ~mask[:, prediction_time + 1 :, :]
    future_values = np.where(future_mask, rng.normal(size=shape) + 5.0, np.nan)
    future_values[:, : prediction_time + 1] = values[:, : prediction_time + 1]
    before = extractor(Observations(values=values, mask=mask), prediction_time)
    after = extractor(Observations(values=future_values, mask=future_mask), prediction_time)
    return bool(np.array_equal(before, after, equal_nan=True))


def labels_in_window(
    onset: NDArray[np.int64], labels: NDArray[np.int64], prediction_time: int, horizon: int
) -> bool:
    has_event = onset != NO_ONSET
    expected = has_event & (onset > prediction_time) & (onset <= prediction_time + horizon)
    return bool(np.array_equal(labels.astype(bool), expected))


def _window_ok(config: ExperimentConfig) -> bool:
    times = config.prediction_times
    end = config.physiology.n_steps
    return bool(times) and min(times) >= 0 and max(times) + config.horizon < end


def _seed_checks(seed: int, config: ExperimentConfig) -> tuple[bool, bool]:
    cohort_rng, split_rng, _, observe_rng, _ = (
        np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)
    )
    train, test = patient_split(split_rng, config.n_patients, config.test_fraction)
    disjoint = not np.intersect1d(train, test).size and len(train) + len(test) == config.n_patients
    cohort = generate_cohort(cohort_rng, config.n_patients, config.physiology)
    features = build_features(
        cohort.onset,
        observe(cohort, SITES[TRAIN_SITE], observe_rng),
        config.prediction_times,
        config.horizon,
    )
    labels_ok = all(
        labels_in_window(
            cohort.onset[features.patient[features.time == t]],
            features.y[features.time == t],
            t,
            config.horizon,
        )
        and not (cohort.onset[features.patient[features.time == t]] == t).any()
        for t in config.prediction_times
    )
    return disjoint, labels_ok


def audit_leakage(base_seed: int, config: ExperimentConfig) -> list[dict[str, Any]]:
    if config.n_trials < 1 or config.n_patients < 1:
        raise SettingsError("trials and patients must be positive")
    if not _window_ok(config):
        return [_check("window_inside_clock", False, "prediction window exceeds simulated clock")]
    seeds = [base_seed + i for i in range(config.n_trials)]
    results = [_seed_checks(seed, config) for seed in seeds]
    probe = np.random.default_rng(base_seed)
    future_ok = all(
        future_invariant(probe, t, _window_features)
        for t in config.prediction_times
        if t + 1 < PROBE_STEPS
    )
    return [
        _check("window_inside_clock", True, "observations through t, labels in (t, t + horizon]"),
        _check("patient_split_disjoint", all(r[0] for r in results), f"{len(seeds)} seeded splits"),
        _check("features_ignore_future", future_ok, "perturbed post-cutoff measurements"),
        _check("labels_inside_window", all(r[1] for r in results), "labels recomputed from onset"),
    ]
