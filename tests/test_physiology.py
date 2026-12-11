import numpy as np
import pytest

from vitalshift.physiology import (
    EARLIEST_ONSET,
    EVENT_SHIFT,
    LOADINGS,
    NO_ONSET,
    PRECURSOR_STEPS,
    PhysiologyConfig,
    generate_cohort,
)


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
    assert cohort.onset[has_event].min() >= EARLIEST_ONSET
    assert cohort.onset[has_event].max() < config.n_steps


def test_zero_and_unit_event_probabilities_control_onsets() -> None:
    none_cohort = generate_cohort(
        np.random.default_rng(11), 60, PhysiologyConfig(event_probability=0.0)
    )
    all_cohort = generate_cohort(
        np.random.default_rng(11), 60, PhysiologyConfig(event_probability=1.0)
    )
    assert np.all(none_cohort.onset == NO_ONSET)
    assert np.all(all_cohort.onset >= EARLIEST_ONSET)
    assert np.all(all_cohort.onset < PhysiologyConfig().n_steps)


def test_event_ramp_raises_latent_severity_before_and_at_onset() -> None:
    config = PhysiologyConfig(event_probability=1.0, innovation=0.0, persistence=1.0)
    cohort = generate_cohort(np.random.default_rng(19), 80, config)
    before = np.array(
        [cohort.latent[i, int(t) - PRECURSOR_STEPS] for i, t in enumerate(cohort.onset)]
    )
    at_onset = np.array([cohort.latent[i, int(t)] for i, t in enumerate(cohort.onset)])
    assert np.allclose(at_onset - before, EVENT_SHIFT)


def test_signal_correlations_follow_loading_signs() -> None:
    cohort = generate_cohort(np.random.default_rng(23), 400, PhysiologyConfig())
    latent_flat = cohort.latent.ravel()
    for index, loading in enumerate(LOADINGS):
        corr = float(np.corrcoef(latent_flat, cohort.signals[:, :, index].ravel())[0, 1])
        assert corr * loading > 0.0
    assert np.isfinite(cohort.signals).all()
    assert cohort.signals.shape[2] == pytest.approx(len(LOADINGS))
