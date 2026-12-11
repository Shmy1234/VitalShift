import numpy as np
import pytest

from vitalshift.features import build_features
from vitalshift.physiology import NO_ONSET, Cohort, PhysiologyConfig, generate_cohort
from vitalshift.policy import Observations, observe
from vitalshift.sites import SITES, TRAIN_SITE

TIMES = (12, 24)
HORIZON = 6


def make_inputs() -> tuple[Cohort, Observations]:
    cohort = generate_cohort(np.random.default_rng(10), 200, PhysiologyConfig())
    observed = observe(cohort, SITES[TRAIN_SITE], np.random.default_rng(11))
    return cohort, observed


def test_features_ignore_observations_after_prediction_time() -> None:
    cohort, observed = make_inputs()
    base = build_features(cohort.onset, observed, TIMES, HORIZON)
    values = observed.values.copy()
    mask = observed.mask.copy()
    values[:, 13:, :] = 99.0
    mask[:, 13:, :] = True
    tampered = build_features(cohort.onset, Observations(values=values, mask=mask), (12,), HORIZON)
    first_time = base.time == 12
    assert np.array_equal(base.x[first_time], tampered.x)


def test_label_marks_onset_within_horizon_only() -> None:
    onset = np.array([15, 40, NO_ONSET, 5])
    values = np.full((4, 48, 3), np.nan)
    mask = np.zeros((4, 48, 3), dtype=bool)
    built = build_features(onset, Observations(values=values, mask=mask), (12,), HORIZON)
    labels = dict(zip(built.patient.tolist(), built.y.tolist(), strict=True))
    assert labels == {0: 1, 1: 0, 2: 0}


def test_label_boundaries_at_prediction_time_and_horizon() -> None:
    onset = np.array([12, 13, 18, 19, NO_ONSET], dtype=np.int64)
    values = np.full((5, 30, 3), np.nan)
    mask = np.zeros((5, 30, 3), dtype=bool)
    built = build_features(onset, Observations(values=values, mask=mask), (12,), HORIZON)
    labels = dict(zip(built.patient.tolist(), built.y.tolist(), strict=True))
    assert labels == {1: 1, 2: 1, 3: 0, 4: 0}


def test_already_deteriorated_patients_are_excluded() -> None:
    onset = np.array([5, NO_ONSET])
    values = np.full((2, 48, 3), np.nan)
    mask = np.zeros((2, 48, 3), dtype=bool)
    built = build_features(onset, Observations(values=values, mask=mask), (12,), HORIZON)
    assert built.patient.tolist() == [1]


def test_feature_count_is_four_per_signal() -> None:
    cohort, observed = make_inputs()
    built = build_features(cohort.onset, observed, TIMES, HORIZON)
    assert built.x.shape[1] == 12
    assert not np.isnan(built.x).any()


def test_exact_window_features_for_unmeasured_and_multiple_measurements() -> None:
    onset = np.array([NO_ONSET], dtype=np.int64)
    values = np.full((1, 15, 3), np.nan, dtype=np.float64)
    mask = np.zeros((1, 15, 3), dtype=bool)
    values[0, 2, 0] = 1.5
    values[0, 7, 0] = -2.25
    mask[0, [2, 7], 0] = True
    values[0, 10, 1] = 3.75
    mask[0, 10, 1] = True
    values[0, 11, 2] = 99.0
    mask[0, 11, 2] = True
    built = build_features(onset, Observations(values=values, mask=mask), (10,), HORIZON)
    expected = np.array(
        [
            -2.25,
            1.0,
            3.0,
            2.0,
            3.75,
            1.0,
            0.0,
            1.0,
            0.0,
            0.0,
            11.0,
            0.0,
        ],
        dtype=np.float64,
    )
    assert built.x.shape == (1, 12)
    assert np.allclose(built.x[0], expected)


@pytest.mark.parametrize("prediction_time", [6, 12, 24, 36])
def test_no_future_leakage_at_any_prediction_time(prediction_time: int) -> None:
    cohort, observed = make_inputs()
    base = build_features(cohort.onset, observed, (prediction_time,), HORIZON)
    values = observed.values.copy()
    mask = observed.mask.copy()
    values[:, prediction_time + 1 :, :] = -500.0
    mask[:, prediction_time + 1 :, :] = ~mask[:, prediction_time + 1 :, :]
    tampered = build_features(
        cohort.onset, Observations(values=values, mask=mask), (prediction_time,), HORIZON
    )
    assert np.array_equal(base.x, tampered.x)
    assert np.array_equal(base.y, tampered.y)
    assert np.array_equal(base.patient, tampered.patient)
