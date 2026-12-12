from pathlib import Path

import numpy as np
import pytest

from vitalshift.cli import main as cli_main
from vitalshift.curves import reliability_counts
from vitalshift.demo import main as demo_main
from vitalshift.errors import SettingsError
from vitalshift.experiment import ExperimentConfig, validate_config
from vitalshift.metrics import ece

ENV = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "7"}


@pytest.mark.parametrize("flag", ["--trials", "--patients"])
@pytest.mark.parametrize("value", ["0", "-3"])
def test_cli_rejects_non_positive_counts(tmp_path: Path, flag: str, value: str) -> None:
    with pytest.raises(SettingsError):
        cli_main(["--out", str(tmp_path / "r.json"), flag, value], ENV)
    assert not (tmp_path / "r.json").exists()


@pytest.mark.parametrize("flag", ["--trials", "--patients"])
def test_demo_rejects_non_positive_counts(tmp_path: Path, flag: str) -> None:
    with pytest.raises(SettingsError):
        demo_main(["--out-dir", str(tmp_path / "d"), flag, "0"], ENV, lambda _: None)
    assert not (tmp_path / "d").exists()


def test_config_accepts_last_valid_prediction_hour() -> None:
    steps = ExperimentConfig().physiology.n_steps
    validate_config(ExperimentConfig(prediction_times=(steps - 1 - 6,), horizon=6))


@pytest.mark.parametrize("times", [(-1,), (42,), ()])
def test_config_rejects_windows_beyond_follow_up(times: tuple[int, ...]) -> None:
    with pytest.raises(SettingsError):
        validate_config(ExperimentConfig(prediction_times=times, horizon=6))


def test_config_rejects_repeated_hours_and_bad_horizon() -> None:
    with pytest.raises(SettingsError):
        validate_config(ExperimentConfig(prediction_times=(12, 12)))
    with pytest.raises(SettingsError):
        validate_config(ExperimentConfig(horizon=0))


@pytest.mark.parametrize(
    ("y", "p"),
    [
        ([0, 1], [0.2, 1.2]),
        ([0, 1], [-0.1, 0.5]),
        ([0, 1], [0.2, np.nan]),
        ([0, 2], [0.2, 0.5]),
        ([0, 1, 1], [0.2, 0.5]),
        ([], []),
    ],
)
def test_calibration_rejects_malformed_inputs(y: list[int], p: list[float]) -> None:
    ya, pa = np.array(y, dtype=np.int64), np.array(p, dtype=np.float64)
    with pytest.raises(ValueError, match="calibration"):
        ece(ya, pa)
    with pytest.raises(ValueError, match="calibration"):
        reliability_counts(ya, pa)


def test_calibration_accepts_exact_endpoints() -> None:
    y = np.array([0, 1], dtype=np.int64)
    p = np.array([0.0, 1.0])
    assert ece(y, p) == 0.0
    assert reliability_counts(y, p)[0][[0, 9]].tolist() == [1, 1]
