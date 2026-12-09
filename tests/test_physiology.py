import numpy as np

from vitalshift.physiology import NO_ONSET, PhysiologyConfig, generate_cohort


def test_same_seed_gives_identical_cohort() -> None:
    config = PhysiologyConfig()
    first = generate_cohort(np.random.default_rng(7), 50, config)
    second = generate_cohort(np.random.default_rng(7), 50, config)
    assert np.array_equal(first.signals, second.signals)
    assert np.array_equal(first.onset, second.onset)


def test_cohort_shapes_follow_config() -> None:
    config = PhysiologyConfig(n_steps=30)
    cohort = generate_cohort(np.random.default_rng(1), 20, config)
    assert cohort.latent.shape == (20, 30)
    assert cohort.signals.shape == (20, 30, 3)
    assert cohort.onset.shape == (20,)


def test_onsets_lie_inside_the_horizon_or_are_absent() -> None:
    config = PhysiologyConfig()
    cohort = generate_cohort(np.random.default_rng(2), 300, config)
    has_event = cohort.onset != NO_ONSET
    assert has_event.any()
    assert (~has_event).any()
    assert cohort.onset[has_event].min() >= 0
    assert cohort.onset[has_event].max() < config.n_steps
