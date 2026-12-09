import numpy as np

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
