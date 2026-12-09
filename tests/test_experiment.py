import json
from pathlib import Path

import numpy as np

from vitalshift.cli import main
from vitalshift.experiment import ExperimentConfig, run_experiment, run_trial
from vitalshift.report import build_report

SMALL = ExperimentConfig(n_trials=3, n_patients=300, n_test_patients=200, n_random_policies=2)


def test_trial_is_deterministic_for_a_seed() -> None:
    first = run_trial(11, SMALL)
    second = run_trial(11, SMALL)
    assert first == second


def test_different_seeds_give_different_trials() -> None:
    assert run_trial(1, SMALL) != run_trial(2, SMALL)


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
