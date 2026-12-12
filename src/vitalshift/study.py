from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from vitalshift.curves import ROC_GRID, reliability_counts, roc_on_grid
from vitalshift.experiment import IN_SITE, METHODS, ExperimentConfig, Scored, evaluate_trial
from vitalshift.leakage import audit_leakage
from vitalshift.metrics import auroc, bootstrap_interval, ece
from vitalshift.physiology import NO_ONSET, generate_cohort
from vitalshift.report import DISCLAIMER
from vitalshift.sites import INFORMATIVENESS_RANGE, RATE_RANGE, SITES

EXPLORER_PATIENTS = 6
DIGITS = 4

CellKey = tuple[str, str, str]


@dataclass(frozen=True, slots=True)
class CellTrial:
    auroc: float
    ece: float
    tpr: NDArray[np.float64]
    counts: NDArray[np.int64]
    prediction_sums: NDArray[np.float64]
    positive_sums: NDArray[np.float64]


def _cell_trial(scored: Scored) -> CellTrial:
    counts, prediction_sums, positive_sums = reliability_counts(scored.y, scored.probability)
    return CellTrial(
        auroc=auroc(scored.y, scored.probability),
        ece=ece(scored.y, scored.probability),
        tpr=roc_on_grid(scored.y, scored.probability),
        counts=counts,
        prediction_sums=prediction_sums,
        positive_sums=positive_sums,
    )


def _collect(base_seed: int, config: ExperimentConfig) -> dict[CellKey, list[CellTrial]]:
    cells: dict[CellKey, list[CellTrial]] = defaultdict(list)
    for index in range(config.n_trials):
        for train in SITES:
            scored = evaluate_trial(base_seed + index, train, config)
            for method, by_site in scored.items():
                for site, result in by_site.items():
                    test = train if site == IN_SITE else site
                    cells[(train, method, test)].append(_cell_trial(result))
    return cells


def _interval(values: list[float], rng: np.random.Generator) -> dict[str, float]:
    mean, low, high = bootstrap_interval(np.asarray(values, dtype=np.float64), rng)
    return {"mean": round(mean, DIGITS), "low": round(low, DIGITS), "high": round(high, DIGITS)}


def _calibration(trials: list[CellTrial]) -> list[dict[str, Any]]:
    counts = np.sum([t.counts for t in trials], axis=0)
    predictions = np.sum([t.prediction_sums for t in trials], axis=0)
    positives = np.sum([t.positive_sums for t in trials], axis=0)
    return [
        {
            "count": int(n),
            "mean_prediction": round(float(p / n), DIGITS) if n else None,
            "observed_rate": round(float(o / n), DIGITS) if n else None,
        }
        for n, p, o in zip(counts, predictions, positives, strict=True)
    ]


def _cell_summary(
    key: CellKey, trials: list[CellTrial], rng: np.random.Generator
) -> dict[str, Any]:
    train, method, test = key
    return {
        "train": train,
        "method": method,
        "test": test,
        "in_site": train == test,
        "auroc": _interval([t.auroc for t in trials], rng),
        "ece": _interval([t.ece for t in trials], rng),
        "roc_tpr": [round(float(v), DIGITS) for v in np.mean([t.tpr for t in trials], axis=0)],
        "calibration": _calibration(trials),
    }


def _drops(cells: dict[CellKey, list[CellTrial]], train: str, method: str) -> list[list[float]]:
    home = cells[(train, method, train)]
    others = [cells[(train, method, s)] for s in SITES if s != train]
    return [
        [
            float(np.mean([home[i].auroc - o[i].auroc for o in others])),
            float(np.mean([o[i].ece - home[i].ece for o in others])),
        ]
        for i in range(len(home))
    ]


def _shift(cells: dict[CellKey, list[CellTrial]], rng: np.random.Generator) -> list[dict[str, Any]]:
    rows = []
    for train in SITES:
        for method in METHODS:
            drops = _drops(cells, train, method)
            rows.append(
                {
                    "train": train,
                    "method": method,
                    "auroc_drop": _interval([d[0] for d in drops], rng),
                    "ece_rise": _interval([d[1] for d in drops], rng),
                }
            )
    return rows


def _mitigation(
    cells: dict[CellKey, list[CellTrial]], rng: np.random.Generator
) -> list[dict[str, Any]]:
    rows = []
    for train in SITES:
        standard = _drops(cells, train, "standard")
        randomized = _drops(cells, train, "randomized")
        pairs = list(zip(standard, randomized, strict=True))
        rows.append(
            {
                "train": train,
                "auroc_drop_reduction": _interval([s[0] - r[0] for s, r in pairs], rng),
                "ece_rise_reduction": _interval([s[1] - r[1] for s, r in pairs], rng),
            }
        )
    return rows


def _explorer(base_seed: int, config: ExperimentConfig) -> dict[str, Any]:
    cohort = generate_cohort(np.random.default_rng(base_seed), EXPLORER_PATIENTS, config.physiology)
    return {
        "sites": {name: asdict(policy) for name, policy in SITES.items()},
        "rate_range": list(RATE_RANGE),
        "informativeness_range": list(INFORMATIVENESS_RANGE),
        "patients": [
            {
                "latent": [round(float(v), DIGITS) for v in latent],
                "onset": None if int(onset) == NO_ONSET else int(onset),
            }
            for latent, onset in zip(cohort.latent, cohort.onset, strict=True)
        ],
    }


def run_study(base_seed: int, config: ExperimentConfig) -> dict[str, Any]:
    cells = _collect(base_seed, config)
    rng = np.random.default_rng(base_seed)
    return {
        "label": "simulated",
        "disclaimer": DISCLAIMER,
        "seeds": [base_seed + index for index in range(config.n_trials)],
        "config": asdict(config),
        "methods": list(METHODS),
        "roc_grid": [round(float(v), DIGITS) for v in ROC_GRID],
        "cells": [_cell_summary(key, trials, rng) for key, trials in sorted(cells.items())],
        "shift": _shift(cells, rng),
        "mitigation": _mitigation(cells, rng),
        "explorer": _explorer(base_seed, config),
        "leakage": audit_leakage(base_seed, config),
    }
