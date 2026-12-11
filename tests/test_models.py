import numpy as np

from vitalshift.metrics import auroc
from vitalshift.models import LogisticPredictor


def test_logistic_predictor_separates_clean_signal_with_valid_probabilities() -> None:
    rng = np.random.default_rng(7)
    neg = rng.normal(-2.0, 0.4, (60, 4))
    pos = rng.normal(2.0, 0.4, (60, 4))
    x = np.vstack([neg, pos])
    y = np.array([0] * 60 + [1] * 60, dtype=np.int64)
    model = LogisticPredictor(x, y)
    probs = model.predict_proba(x)
    assert probs.shape == (120,)
    assert np.all((probs > 0.0) & (probs < 1.0))
    assert auroc(y, probs) == 1.0


def test_logistic_predictor_handles_constant_feature_columns() -> None:
    x = np.array(
        [[0.0, -2.0], [0.0, -1.0], [0.0, 1.0], [0.0, 2.0]],
        dtype=np.float64,
    )
    y = np.array([0, 0, 1, 1], dtype=np.int64)
    model = LogisticPredictor(x, y)
    probs = model.predict_proba(x)
    assert np.isfinite(probs).all()
    assert probs[3] > probs[0]
