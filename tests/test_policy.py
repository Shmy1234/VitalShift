import numpy as np

from vitalshift.physiology import PhysiologyConfig, generate_cohort
from vitalshift.policy import ObservationPolicy, observe
from vitalshift.sites import SITES, TRAIN_SITE, sample_policy


def test_unmeasured_entries_carry_no_value() -> None:
    cohort = generate_cohort(np.random.default_rng(3), 100, PhysiologyConfig())
    policy = ObservationPolicy(base_rates=(0.3, 0.3, 0.3), informativeness=0.0)
    observed = observe(cohort, policy, np.random.default_rng(4))
    assert np.isnan(observed.values[~observed.mask]).all()
    assert not np.isnan(observed.values[observed.mask]).any()


def test_higher_base_rate_measures_more_often() -> None:
    cohort = generate_cohort(np.random.default_rng(3), 200, PhysiologyConfig())
    sparse = observe(cohort, ObservationPolicy((0.05,) * 3, 0.0), np.random.default_rng(5))
    dense = observe(cohort, ObservationPolicy((0.6,) * 3, 0.0), np.random.default_rng(5))
    assert dense.mask.mean() > 3 * sparse.mask.mean()


def test_informative_policy_measures_sicker_patients_more() -> None:
    cohort = generate_cohort(np.random.default_rng(3), 400, PhysiologyConfig())
    observed = observe(cohort, SITES[TRAIN_SITE], np.random.default_rng(6))
    sick = cohort.latent > 1.0
    measured = np.any(observed.mask, axis=2)
    assert measured[sick].mean() > measured[~sick].mean()


def test_observation_does_not_change_physiology() -> None:
    cohort = generate_cohort(np.random.default_rng(3), 50, PhysiologyConfig())
    before = cohort.signals.copy()
    observe(cohort, SITES[TRAIN_SITE], np.random.default_rng(6))
    assert np.array_equal(before, cohort.signals)


def test_sampled_policies_are_valid_and_vary() -> None:
    rng = np.random.default_rng(8)
    policies = [sample_policy(rng) for _ in range(20)]
    assert all(0.0 < r < 1.0 for p in policies for r in p.base_rates)
    assert len({p.informativeness for p in policies}) > 1
