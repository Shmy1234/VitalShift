import numpy as np
from numpy.typing import NDArray


def patient_split(
    rng: np.random.Generator, n_patients: int, test_fraction: float
) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    order = rng.permutation(n_patients).astype(np.int64)
    n_test = round(n_patients * test_fraction)
    return np.sort(order[n_test:]), np.sort(order[:n_test])
