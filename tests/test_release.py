import json
from pathlib import Path

import pytest

from vitalshift.errors import ReleaseError
from vitalshift.experiment import ExperimentConfig
from vitalshift.release import build_release, main, verify_release

SMALL = ExperimentConfig(n_trials=2, n_patients=150, n_test_patients=100, n_random_policies=1)
ENV = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "3"}


def test_release_is_reproducible_and_verifiable(tmp_path: Path) -> None:
    first = build_release(tmp_path / "a", 3, SMALL)
    second = build_release(tmp_path / "b", 3, SMALL)
    assert first["files"] == second["files"]
    assert first["label"] == "simulated"
    assert set(first["files"]) == {"index.html", "study.json"}
    assert all(c["passed"] for c in first["leakage"])
    verify_release(tmp_path / "a")
    study = json.loads((tmp_path / "a" / "study.json").read_text(encoding="utf-8"))
    assert study["leakage"] == first["leakage"]


def test_verify_detects_tampering_and_missing_files(tmp_path: Path) -> None:
    build_release(tmp_path, 3, SMALL)
    (tmp_path / "study.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ReleaseError, match=r"study\.json"):
        verify_release(tmp_path)
    (tmp_path / "index.html").unlink()
    with pytest.raises(ReleaseError):
        verify_release(tmp_path)


def test_verify_rejects_missing_manifest(tmp_path: Path) -> None:
    with pytest.raises(ReleaseError, match="manifest"):
        verify_release(tmp_path)


def test_release_refuses_failed_leakage_and_writes_nothing(tmp_path: Path) -> None:
    bad = ExperimentConfig(n_trials=1, n_patients=60, prediction_times=(45,), horizon=6)
    with pytest.raises(ReleaseError, match="window_inside_clock"):
        build_release(tmp_path / "out", 1, bad)
    assert not (tmp_path / "out").exists()


def test_cli_builds_then_verifies(tmp_path: Path) -> None:
    args = ["--out-dir", str(tmp_path), "--trials", "2", "--patients", "150"]
    assert main(args, ENV) == 0
    assert main(["--verify", "--out-dir", str(tmp_path)], ENV) == 0
    (tmp_path / "index.html").write_text("x", encoding="utf-8")
    assert main(["--verify", "--out-dir", str(tmp_path)], ENV) == 1
