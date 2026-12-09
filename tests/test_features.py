import numpy as np

from vitalshift.features import build_features
from vitalshift.physiology import Cohort, PhysiologyConfig, generate_cohort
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
    onset = np.array([15, 40, -1, 5])
    values = np.full((4, 48, 3), np.nan)
    mask = np.zeros((4, 48, 3), dtype=bool)
    built = build_features(onset, Observations(values=values, mask=mask), (12,), HORIZON)
    labels = dict(zip(built.patient.tolist(), built.y.tolist(), strict=True))
    assert labels == {0: 1, 1: 0, 2: 0}


def test_already_deteriorated_patients_are_excluded() -> None:
    onset = np.array([5, -1])
    values = np.full((2, 48, 3), np.nan)
    mask = np.zeros((2, 48, 3), dtype=bool)
    built = build_features(onset, Observations(values=values, mask=mask), (12,), HORIZON)
    assert built.patient.tolist() == [1]


def test_feature_count_is_four_per_signal() -> None:
    cohort, observed = make_inputs()
    built = build_features(cohort.onset, observed, TIMES, HORIZON)
    assert built.x.shape[1] == 12
    assert not np.isnan(built.x).any()
