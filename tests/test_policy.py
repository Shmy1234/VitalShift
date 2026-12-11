import numpy as np
import pytest

from vitalshift.physiology import PhysiologyConfig, generate_cohort
from vitalshift.policy import ObservationPolicy, measurement_probability, observe
from vitalshift.sites import (
    INFORMATIVENESS_RANGE,
    RATE_RANGE,
    SITES,
    TRAIN_SITE,
    sample_policy,
)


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
    assert all(RATE_RANGE[0] <= r <= RATE_RANGE[1] for p in policies for r in p.base_rates)
    assert all(
        INFORMATIVENESS_RANGE[0] <= p.informativeness <= INFORMATIVENESS_RANGE[1] for p in policies
    )
    assert len({p.informativeness for p in policies}) > 1


def test_measurement_probability_matches_base_rates_at_zero_latent() -> None:
    latent = np.zeros((2, 4), dtype=np.float64)
    policy = ObservationPolicy(base_rates=(0.1, 0.25, 0.6), informativeness=2.5)
    probs = measurement_probability(latent, policy)
    assert probs.shape == (2, 4, 3)
    for idx, rate in enumerate(policy.base_rates):
        assert np.allclose(probs[:, :, idx], rate)


@pytest.mark.parametrize("informativeness", [0.0, 1.5, 3.0])
def test_measurement_probability_monotonicity_and_bounds(informativeness: float) -> None:
    grid = np.linspace(-3.0, 3.0, 25)[None, :]
    policy = ObservationPolicy(base_rates=(0.05, 0.2, 0.5), informativeness=informativeness)
    probs = measurement_probability(grid, policy)
    assert np.all((probs > 0.0) & (probs < 1.0))
    diffs = np.diff(probs, axis=1)
    if informativeness == 0.0:
        assert np.allclose(diffs, 0.0)
    else:
        assert np.all(diffs > 0.0)


def test_named_sites_match_policy_ordering_and_determinism() -> None:
    assert SITES["escalation"].informativeness > 0.0
    assert SITES["routine_sparse"].informativeness == 0.0
    assert SITES["routine_dense"].informativeness == 0.0
    assert all(
        dense > sparse
        for dense, sparse in zip(
            SITES["routine_dense"].base_rates, SITES["routine_sparse"].base_rates, strict=True
        )
    )
    assert sample_policy(np.random.default_rng(99)) == sample_policy(np.random.default_rng(99))
