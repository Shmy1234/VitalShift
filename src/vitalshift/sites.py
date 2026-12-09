import numpy as np

from vitalshift.policy import ObservationPolicy

TRAIN_SITE = "escalation"

SITES: dict[str, ObservationPolicy] = {
    "escalation": ObservationPolicy(base_rates=(0.10, 0.08, 0.03), informativeness=2.5),
    "routine_sparse": ObservationPolicy(base_rates=(0.15, 0.10, 0.05), informativeness=0.0),
    "routine_dense": ObservationPolicy(base_rates=(0.50, 0.40, 0.30), informativeness=0.0),
}

RATE_RANGE = (0.03, 0.6)
INFORMATIVENESS_RANGE = (0.0, 3.0)


def sample_policy(rng: np.random.Generator) -> ObservationPolicy:
    rates = rng.uniform(RATE_RANGE[0], RATE_RANGE[1], len(SITES[TRAIN_SITE].base_rates))
    strength = rng.uniform(INFORMATIVENESS_RANGE[0], INFORMATIVENESS_RANGE[1])
    return ObservationPolicy(base_rates=tuple(float(r) for r in rates), informativeness=strength)
