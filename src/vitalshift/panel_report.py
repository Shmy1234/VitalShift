import json
import sys
from pathlib import Path
from time import process_time

import numpy as np
from numpy.typing import NDArray

from vitalshift.features import FeatureSet
from vitalshift.metrics import auroc, bootstrap_interval, ece
from vitalshift.models import LogisticPredictor
from vitalshift.panel import SEEDS, design

Value = float | None
Metrics = dict[str, Value]
Sites = dict[str, Metrics]
Trial = dict[str, Sites]


def checked(y: NDArray[np.int64], p: NDArray[np.float64]) -> Metrics:
    positive, negative = p[y == 1], p[y == 0]
    auc = None
    if len(positive) and len(negative):
        auc = auroc(y, p)
        diff = positive[:, None] - negative
        independent = ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size
        np.testing.assert_allclose(auc, independent, atol=1e-12, rtol=0)
    error = ece(y, p)
    bins = np.searchsorted(np.arange(1, 10) / 10, p, side="right")
    independent_error = np.abs(np.bincount(bins, weights=y - p)).sum() / len(y)
    np.testing.assert_allclose(error, independent_error, atol=1e-12, rtol=0)
    return {"auroc": auc, "ece": error}


def score(train: FeatureSet, test: dict[str, FeatureSet]) -> Sites:
    model = LogisticPredictor(train.x, train.y)
    return {name: checked(f.y, model.predict_proba(f.x)) for name, f in test.items()}


def estimate(values: list[Value]) -> tuple[int, Value, Value, Value]:
    valid = np.array([v for v in values if v is not None], dtype=np.float64)
    if not len(valid):
        return 0, None, None, None
    return len(valid), *bootstrap_interval(valid, np.random.default_rng(81600))


def subtract(a: Value, b: Value) -> Value:
    return None if a is None or b is None else a - b


def outcomes(sites: Sites, metric: str) -> Metrics:
    a, b = sites["in_site"][metric], sites["external"][metric]
    gap = subtract(a, b) if metric == "auroc" else subtract(b, a)
    return {"in_site": a, "external": b, "gap": gap}


def summarize(trials: list[Trial]) -> dict[str, object]:
    result: dict[str, object] = {}
    for metric in ("auroc", "ece"):
        baseline = [outcomes(t["standard"], metric) for t in trials]
        for method in trials[0]:
            rows = [outcomes(t[method], metric) for t in trials]
            for site in rows[0]:
                key = f"{metric}.{method}.{site}"
                result[key] = estimate([row[site] for row in rows])
                if method != "standard":
                    result[key + ".change"] = estimate(
                        [
                            subtract(row[site], ref[site])
                            for row, ref in zip(rows, baseline, strict=True)
                        ]
                    )
    return result


def run(path: Path) -> None:
    start = process_time()
    trials = []
    records = []
    for seed in SEEDS:
        methods, test = design(seed)
        counts = {
            name: [len(set(f.patient)), len(f.y), int(f.y.sum())]
            for name, f in (methods | test).items()
        }
        trial = {name: score(train, test) for name, train in methods.items()}
        trials.append(trial)
        records.append({"seed": seed, "counts": counts, "scores": trial})
    result = {"synthetic": True, "seeds": records, "summary": summarize(trials)}
    path.write_text(json.dumps(result, allow_nan=False) + "\n", encoding="utf-8")
    print(f"CPU seconds {process_time() - start:.3f}")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
