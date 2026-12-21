import json
from pathlib import Path
from statistics import mean

import numpy as np
import pytest
from numpy.typing import NDArray
from sklearn.preprocessing import StandardScaler

from vitalshift.models import LogisticPredictor
from vitalshift.panel import SEEDS, design, panel, windows
from vitalshift.panel_report import estimate, score
from vitalshift.physiology import PhysiologyConfig, generate_cohort
from vitalshift.policy import Observations


def test_partition_and_pairing() -> None:
    assert tuple(range(81601, 81621)) == SEEDS
    train, test = design(77)
    base = train["standard"]
    for method in ("repeat", "randomized"):
        for key in ("time", "patient", "y"):
            np.testing.assert_array_equal(
                getattr(train[method], key), np.tile(getattr(base, key), 4)
            )
    groups = [set(f.patient) for f in (base, *test.values())]
    assert sum(map(len, groups)) == len(set.union(*groups))
    assert set.union(*groups) <= set(range(1600))
    np.testing.assert_array_equal(test["external"].x, design(77)[1]["external"].x)
    assert not np.array_equal(test["external"].x, design(78)[1]["external"].x)


def test_periodic_mask_and_cutoff() -> None:
    rng = np.random.default_rng(19)
    cohort = generate_cohort(rng, 6, PhysiologyConfig())
    obs = panel(cohort, rng)
    assert np.array_equal(obs.mask[:, 6:], obs.mask[:, :-6])
    assert (obs.mask[:, :6].sum(axis=1) == 1).all()
    assert (obs.mask == obs.mask[:, :, :1]).all()
    assert np.array_equal(np.isnan(obs.values), ~obs.mask)
    cohort.onset[:] = [12, 13, 18, 19, -1, 11]
    ids = np.arange(6, dtype=np.int64)
    for t in (12, 24, 36):
        mask = np.zeros_like(obs.mask)
        mask[:, t, 0] = True
        values = np.full_like(obs.values, 999.0)
        values[:, t, 0] = 7.0
        mask[:, t + 1 :] = True
        f = windows(cohort, ids, Observations(values, mask))
        rows = f.time == t
        if t == 12:
            assert f.patient[rows].tolist() == [1, 2, 3, 4]
            assert f.y[rows].tolist() == [1, 1, 0, 0]
        assert (f.x[rows] == [7, 1, 0, 1, 0, 0, t + 1, 0, 0, 0, t + 1, 0]).all()


def test_training_only_and_matched_scoring(monkeypatch: pytest.MonkeyPatch) -> None:
    train, test = design(22)
    seen: list[object] = []
    original = StandardScaler.fit

    def capture(self: StandardScaler, x: object, y: object = None) -> StandardScaler:
        seen.append(x)
        return original(self, x, y)

    inputs: list[int] = []
    predict = LogisticPredictor.predict_proba

    def record(self: LogisticPredictor, x: NDArray[np.float64]) -> NDArray[np.float64]:
        inputs.append(id(x))
        return predict(self, x)

    monkeypatch.setattr(LogisticPredictor, "predict_proba", record)
    monkeypatch.setattr(StandardScaler, "fit", capture)
    for features in train.values():
        score(features, test)
    assert [id(x) for x in seen] == [id(f.x) for f in train.values()]
    assert inputs == [id(f.x) for f in test.values()] * 3
    for f in test.values():
        f.y[:] = 0
    assert score(train["standard"], test)["external"]["auroc"] is None


def test_complete_pairs() -> None:
    assert estimate([None, 0.3, 0.3]) == (2, 0.3, 0.3, 0.3)
    assert estimate([None]) == (0, None, None, None)


def test_reconstruct_partitions_and_labels() -> None:
    for seed in SEEDS:
        streams = np.random.SeedSequence(seed).spawn(2)
        cohort = generate_cohort(np.random.default_rng(streams[0]), 1600, PhysiologyConfig())
        ids = np.random.default_rng(streams[1]).permutation(1600)
        train, test = design(seed)
        for group, f in zip(
            (ids[:800], ids[800:1200], ids[1200:]),
            (train["standard"], test["in_site"], test["external"]),
            strict=True,
        ):
            for t in (12, 24, 36):
                eligible = group[(cohort.onset[group] < 0) | (cohort.onset[group] > t)]
                np.testing.assert_array_equal(f.patient[f.time == t], eligible)
                np.testing.assert_array_equal(
                    f.y[f.time == t], np.isin(cohort.onset[eligible], range(t + 1, t + 7))
                )


def test_published_paired_intervals() -> None:
    path = Path(__file__).parents[1] / "docs" / "panel-results.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert [row["seed"] for row in data["seeds"]] == list(SEEDS)
    draws = np.random.default_rng(81600).choice(len(SEEDS), size=(1000, len(SEEDS)))
    for key, summary in data["summary"].items():
        metric, method, site, *change = key.split(".")
        values = []
        for row in data["seeds"]:
            pair = []
            for arm in (method, "standard"):
                scores = row["scores"][arm]
                gap = scores["in_site"][metric] - scores["external"][metric]
                if metric == "ece":
                    gap = -gap
                pair.append(gap if site == "gap" else scores[site][metric])
            values.append(pair[0] - pair[1] if change else pair[0])
        samples = np.array(values)[draws].mean(axis=1)
        np.testing.assert_allclose(
            summary, [20, mean(values), *np.percentile(samples, [2.5, 97.5])]
        )
