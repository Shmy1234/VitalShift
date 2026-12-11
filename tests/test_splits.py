import numpy as np
import pytest

from vitalshift.splits import patient_split


def test_split_partitions_patients_without_overlap() -> None:
    train, test = patient_split(np.random.default_rng(0), 100, 0.3)
    assert set(train.tolist()).isdisjoint(test.tolist())
    assert sorted(train.tolist() + test.tolist()) == list(range(100))
    assert len(test) == 30


def test_split_is_deterministic_for_a_seed() -> None:
    first = patient_split(np.random.default_rng(5), 60, 0.25)
    second = patient_split(np.random.default_rng(5), 60, 0.25)
    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])


@pytest.mark.parametrize(
    ("n_patients", "fraction"),
    [(10, 0.0), (10, 1.0), (25, 0.2), (101, 0.33)],
)
def test_split_invariants_hold_across_sizes_and_fractions(n_patients: int, fraction: float) -> None:
    train, test = patient_split(np.random.default_rng(42), n_patients, fraction)
    assert len(test) == round(n_patients * fraction)
    assert len(train) == n_patients - len(test)
    assert np.array_equal(train, np.sort(train))
    assert np.array_equal(test, np.sort(test))
    assert set(train.tolist()).isdisjoint(test.tolist())
    assert sorted(train.tolist() + test.tolist()) == list(range(n_patients))


def test_different_seeds_produce_different_splits() -> None:
    train_a, test_a = patient_split(np.random.default_rng(1), 50, 0.3)
    train_b, test_b = patient_split(np.random.default_rng(2), 50, 0.3)
    assert not np.array_equal(train_a, train_b)
    assert not np.array_equal(test_a, test_b)
