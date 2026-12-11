import json
from pathlib import Path

import numpy as np
import pytest

from vitalshift.cli import main
from vitalshift.errors import SettingsError
from vitalshift.experiment import (
    IN_SITE,
    ExperimentConfig,
    evaluate_trial,
    run_experiment,
    run_trial,
)
from vitalshift.metrics import auroc, ece
from vitalshift.report import build_report
from vitalshift.sites import SITES, TRAIN_SITE

SMALL = ExperimentConfig(n_trials=3, n_patients=300, n_test_patients=200, n_random_policies=2)


def test_trial_is_deterministic_for_a_seed() -> None:
    first = run_trial(11, SMALL)
    second = run_trial(11, SMALL)
    assert first == second


def test_different_seeds_give_different_trials() -> None:
    assert run_trial(1, SMALL) != run_trial(2, SMALL)


@pytest.mark.parametrize("train_site", list(SITES))
def test_evaluate_trial_covers_in_site_and_all_other_sites(train_site: str) -> None:
    scored = evaluate_trial(17, train_site, SMALL)
    expected_sites = {IN_SITE, *(s for s in SITES if s != train_site)}
    assert set(scored) == {"standard", "randomized"}
    for by_site in scored.values():
        assert set(by_site) == expected_sites
        for result in by_site.values():
            assert len(result.y) > 0
            assert len(result.y) == len(result.probability)
            assert set(np.unique(result.y).tolist()).issubset({0, 1})
            assert np.all((result.probability >= 0.0) & (result.probability <= 1.0))


def test_run_trial_matches_evaluate_trial_for_train_site() -> None:
    trial = run_trial(19, SMALL)
    scored = evaluate_trial(19, TRAIN_SITE, SMALL)
    for method, by_site in scored.items():
        for site, result in by_site.items():
            assert trial.metrics[method][site].auroc == pytest.approx(
                auroc(result.y, result.probability)
            )
            assert trial.metrics[method][site].ece == pytest.approx(
                ece(result.y, result.probability)
            )


def test_experiment_covers_both_methods_and_all_sites() -> None:
    summary = run_experiment(100, SMALL)
    assert set(summary.methods) == {"standard", "randomized"}
    for method in summary.methods.values():
        assert "in_site" in method.sites
        assert len(method.sites) == 3
        for stats in method.sites.values():
            assert stats.auroc.low <= stats.auroc.mean <= stats.auroc.high
            assert 0.0 <= stats.ece.mean <= 1.0
        assert method.auroc_degradation.low <= method.auroc_degradation.high
    assert summary.n_trials == 3


def test_models_beat_chance_in_site() -> None:
    summary = run_experiment(5, SMALL)
    assert summary.methods["standard"].sites["in_site"].auroc.mean > 0.6


def test_report_labels_every_result_simulated() -> None:
    report = build_report(run_experiment(1, SMALL), SMALL, 1)
    assert report["label"] == "simulated"
    assert report["seeds"] == [1, 2, 3]
    assert "not clinical" in report["disclaimer"]
    assert np.isfinite(report["results"]["standard"]["sites"]["in_site"]["auroc"]["mean"])


def test_cli_writes_results_file(tmp_path: Path) -> None:
    out = tmp_path / "results.json"
    env = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "3"}
    code = main(["--out", str(out), "--trials", "2", "--patients", "200"], env)
    assert code == 0
    loaded = json.loads(out.read_text())
    assert loaded["label"] == "simulated"
    assert loaded["seeds"] == [3, 4]


def test_cli_rejects_missing_out_argument_and_invalid_env(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main([], {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "3"})
    assert exc.value.code != 0
    with pytest.raises(SettingsError):
        main(["--out", str(tmp_path / "out.json")], {"APP_ENV": "test"})
    with pytest.raises(SettingsError):
        main(
            ["--out", str(tmp_path / "out.json")],
            {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "abc"},
        )
