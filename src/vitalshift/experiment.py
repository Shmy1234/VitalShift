from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

from vitalshift.errors import SettingsError
from vitalshift.features import FeatureSet, build_features
from vitalshift.metrics import auroc, bootstrap_interval, ece
from vitalshift.models import LogisticPredictor, Predictor
from vitalshift.physiology import Cohort, PhysiologyConfig, generate_cohort
from vitalshift.policy import ObservationPolicy, observe
from vitalshift.sites import SITES, TRAIN_SITE, sample_policy
from vitalshift.splits import patient_split

IN_SITE = "in_site"
METHODS = ("standard", "randomized")


@dataclass(frozen=True, slots=True)
class ExperimentConfig:
    n_trials: int = 10
    n_patients: int = 800
    n_test_patients: int = 400
    n_random_policies: int = 4
    test_fraction: float = 0.3
    prediction_times: tuple[int, ...] = (12, 24, 36)
    horizon: int = 6
    physiology: PhysiologyConfig = field(default_factory=PhysiologyConfig)


@dataclass(frozen=True, slots=True)
class SiteMetrics:
    auroc: float
    ece: float


@dataclass(frozen=True, slots=True)
class Scored:
    y: NDArray[np.int64]
    probability: NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class TrialResult:
    metrics: dict[str, dict[str, SiteMetrics]]


@dataclass(frozen=True, slots=True)
class Interval:
    mean: float
    low: float
    high: float


@dataclass(frozen=True, slots=True)
class SiteStats:
    auroc: Interval
    ece: Interval


@dataclass(frozen=True, slots=True)
class MethodSummary:
    sites: dict[str, SiteStats]
    auroc_degradation: Interval
    ece_increase: Interval


@dataclass(frozen=True, slots=True)
class ExperimentSummary:
    n_trials: int
    methods: dict[str, MethodSummary]


def validate_config(config: ExperimentConfig) -> None:
    times = config.prediction_times
    if config.n_trials < 1 or config.n_patients < 1:
        raise SettingsError("trials and patients must be positive")
    if config.horizon < 1 or not times or len(set(times)) != len(times):
        raise SettingsError("need a positive horizon and distinct prediction hours")
    if min(times) < 0 or max(times) + config.horizon >= config.physiology.n_steps:
        raise SettingsError("prediction window must end inside the simulated clock")


def _features(
    cohort: Cohort,
    patients: NDArray[np.int64],
    policy: ObservationPolicy,
    rng: np.random.Generator,
    config: ExperimentConfig,
) -> FeatureSet:
    observations = observe(cohort, policy, rng)
    selected = type(observations)(
        values=observations.values[patients], mask=observations.mask[patients]
    )
    return build_features(cohort.onset[patients], selected, config.prediction_times, config.horizon)


def _stack(parts: list[FeatureSet]) -> FeatureSet:
    return FeatureSet(
        x=np.concatenate([p.x for p in parts]),
        y=np.concatenate([p.y for p in parts]),
        patient=np.concatenate([p.patient for p in parts]),
        time=np.concatenate([p.time for p in parts]),
    )


def _metrics(scored: Scored) -> SiteMetrics:
    return SiteMetrics(
        auroc=auroc(scored.y, scored.probability), ece=ece(scored.y, scored.probability)
    )


def evaluate_trial(
    seed: int, train_site: str, config: ExperimentConfig
) -> dict[str, dict[str, Scored]]:
    streams = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)]
    cohort_rng, split_rng, policy_rng, observe_rng, other_rng = streams
    train_policy = SITES[train_site]
    cohort = generate_cohort(cohort_rng, config.n_patients, config.physiology)
    train_ids, test_ids = patient_split(split_rng, config.n_patients, config.test_fraction)
    standard = _features(cohort, train_ids, train_policy, observe_rng, config)
    drawn = [sample_policy(policy_rng) for _ in range(config.n_random_policies)]
    randomized = _stack([_features(cohort, train_ids, p, observe_rng, config) for p in drawn])
    models: dict[str, Predictor] = {
        "standard": LogisticPredictor(standard.x, standard.y),
        "randomized": LogisticPredictor(randomized.x, randomized.y),
    }
    evaluation = {IN_SITE: _features(cohort, test_ids, train_policy, observe_rng, config)}
    for name, policy in SITES.items():
        if name == train_site:
            continue
        fresh = generate_cohort(other_rng, config.n_test_patients, config.physiology)
        everyone = np.arange(config.n_test_patients, dtype=np.int64)
        evaluation[name] = _features(fresh, everyone, policy, observe_rng, config)
    return {
        method: {
            site: Scored(features.y, model.predict_proba(features.x))
            for site, features in evaluation.items()
        }
        for method, model in models.items()
    }


def run_trial(seed: int, config: ExperimentConfig) -> TrialResult:
    scored = evaluate_trial(seed, TRAIN_SITE, config)
    return TrialResult(
        metrics={
            method: {site: _metrics(result) for site, result in by_site.items()}
            for method, by_site in scored.items()
        }
    )


def _interval(values: list[float], rng: np.random.Generator) -> Interval:
    return Interval(*bootstrap_interval(np.asarray(values, dtype=np.float64), rng))


def _summarize_method(
    trials: list[TrialResult], method: str, rng: np.random.Generator
) -> MethodSummary:
    sites = list(trials[0].metrics[method])
    stats = {
        site: SiteStats(
            auroc=_interval([t.metrics[method][site].auroc for t in trials], rng),
            ece=_interval([t.metrics[method][site].ece for t in trials], rng),
        )
        for site in sites
    }
    others = [s for s in sites if s != IN_SITE]
    drops = [
        float(
            np.mean([t.metrics[method][IN_SITE].auroc - t.metrics[method][s].auroc for s in others])
        )
        for t in trials
    ]
    rises = [
        float(np.mean([t.metrics[method][s].ece - t.metrics[method][IN_SITE].ece for s in others]))
        for t in trials
    ]
    return MethodSummary(stats, _interval(drops, rng), _interval(rises, rng))


def run_experiment(base_seed: int, config: ExperimentConfig) -> ExperimentSummary:
    validate_config(config)
    trials = [run_trial(base_seed + index, config) for index in range(config.n_trials)]
    rng = np.random.default_rng(base_seed)
    return ExperimentSummary(
        n_trials=config.n_trials,
        methods={method: _summarize_method(trials, method, rng) for method in METHODS},
    )
