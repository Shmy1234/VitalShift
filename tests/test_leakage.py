import numpy as np
import pytest
from numpy.typing import NDArray

from vitalshift.errors import SettingsError
from vitalshift.experiment import ExperimentConfig
from vitalshift.leakage import audit_leakage, future_invariant, labels_in_window
from vitalshift.policy import Observations

SMALL = ExperimentConfig(n_trials=2, n_patients=120, n_test_patients=80, n_random_policies=1)


def test_audit_passes_every_check_for_seeded_trials() -> None:
    checks = audit_leakage(5, SMALL)
    assert {c["name"] for c in checks} == {
        "patient_split_disjoint",
        "features_ignore_future",
        "labels_inside_window",
        "window_inside_clock",
    }
    assert all(c["passed"] for c in checks)
    assert audit_leakage(5, SMALL) == checks


def test_future_invariance_detects_a_leaky_extractor() -> None:
    def leaky(observations: Observations, _: int) -> NDArray[np.float64]:
        return np.asarray(np.nan_to_num(observations.values).sum(axis=(1, 2)), dtype=np.float64)

    assert not future_invariant(np.random.default_rng(1), 12, leaky)


def test_label_window_detects_bad_labels() -> None:
    onset = np.array([20, 30, -1], dtype=np.int64)
    assert labels_in_window(onset, np.array([1, 0, 0]), 15, 6)
    assert not labels_in_window(onset, np.array([1, 1, 0]), 15, 6)
    assert not labels_in_window(onset, np.array([0, 0, 1]), 15, 6)


def test_audit_reports_window_beyond_clock_as_failure() -> None:
    bad = ExperimentConfig(n_trials=1, n_patients=60, prediction_times=(45,), horizon=6)
    checks = {c["name"]: c["passed"] for c in audit_leakage(1, bad)}
    assert checks == {"window_inside_clock": False}


def test_audit_rejects_non_positive_trials() -> None:
    with pytest.raises(SettingsError):
        audit_leakage(1, ExperimentConfig(n_trials=0))
