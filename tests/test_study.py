import json

import pytest

from vitalshift.experiment import ExperimentConfig
from vitalshift.physiology import EARLIEST_ONSET
from vitalshift.sites import SITES
from vitalshift.study import run_study

SMALL = ExperimentConfig(n_trials=3, n_patients=300, n_test_patients=200, n_random_policies=2)


def test_study_covers_every_train_method_test_cell() -> None:
    study = run_study(7, SMALL)
    keys = {(c["train"], c["method"], c["test"]) for c in study["cells"]}
    assert len(keys) == len(SITES) * 2 * len(SITES)
    diagonal = [c for c in study["cells"] if c["in_site"]]
    assert all(c["train"] == c["test"] for c in diagonal)
    assert len(diagonal) == len(SITES) * 2


def test_study_is_labelled_simulated_and_deterministic() -> None:
    first = run_study(7, SMALL)
    assert first["label"] == "simulated"
    assert first["seeds"] == [7, 8, 9]
    assert json.dumps(first, sort_keys=True) == json.dumps(run_study(7, SMALL), sort_keys=True)


def test_study_intervals_and_curves_are_well_formed() -> None:
    study = run_study(3, SMALL)
    for cell in study["cells"]:
        assert cell["auroc"]["low"] <= cell["auroc"]["mean"] <= cell["auroc"]["high"]
        assert len(cell["roc_tpr"]) == len(study["roc_grid"])
        assert sum(b["count"] for b in cell["calibration"]) > 0
        for bin_entry in cell["calibration"]:
            if bin_entry["count"] == 0:
                assert bin_entry["mean_prediction"] is None
                assert bin_entry["observed_rate"] is None
            else:
                assert 0.0 <= bin_entry["mean_prediction"] <= 1.0
                assert 0.0 <= bin_entry["observed_rate"] <= 1.0
    for shift in study["shift"]:
        assert shift["auroc_drop"]["low"] <= shift["auroc_drop"]["high"]
    assert {m["train"] for m in study["mitigation"]} == set(SITES)


def test_study_mitigation_mean_matches_shift_difference() -> None:
    study = run_study(13, SMALL)
    shifts = {(s["train"], s["method"]): s for s in study["shift"]}
    for mit in study["mitigation"]:
        train = mit["train"]
        std = shifts[(train, "standard")]
        rnd = shifts[(train, "randomized")]
        assert mit["auroc_drop_reduction"]["mean"] == pytest.approx(
            std["auroc_drop"]["mean"] - rnd["auroc_drop"]["mean"], abs=1e-3
        )
        assert mit["ece_rise_reduction"]["mean"] == pytest.approx(
            std["ece_rise"]["mean"] - rnd["ece_rise"]["mean"], abs=1e-3
        )


def test_study_carries_policy_explorer_inputs() -> None:
    explorer = run_study(3, SMALL)["explorer"]
    assert set(explorer["sites"]) == set(SITES)
    assert len(explorer["patients"]) > 0
    for patient in explorer["patients"]:
        assert len(patient["latent"]) == SMALL.physiology.n_steps
        onset = patient["onset"]
        assert onset is None or EARLIEST_ONSET <= onset < SMALL.physiology.n_steps
