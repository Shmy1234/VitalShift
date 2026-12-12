import hashlib
import zipfile
from pathlib import Path

import pytest

from vitalshift.errors import ReleaseError
from vitalshift.experiment import ExperimentConfig
from vitalshift.release import build_release, build_zip, main, verify_release

SMALL = ExperimentConfig(n_trials=2, n_patients=150, n_test_patients=100, n_random_policies=1)
ENV = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "3"}
EXPECTED = {"index.html", "study.json", "manifest.json", "LICENSE", "OFFLINE.txt"}


def test_zip_is_byte_reproducible_and_unzips_to_a_verified_package(tmp_path: Path) -> None:
    build_release(tmp_path / "pkg", 3, SMALL)
    first = build_zip(tmp_path / "pkg", tmp_path / "a.zip")
    second = build_zip(tmp_path / "pkg", tmp_path / "b.zip")
    assert (tmp_path / "a.zip").read_bytes() == (tmp_path / "b.zip").read_bytes()
    assert first == second == hashlib.sha256((tmp_path / "a.zip").read_bytes()).hexdigest()
    assert (tmp_path / "a.zip.sha256").read_text(encoding="utf-8") == f"{first}  a.zip\n"
    with zipfile.ZipFile(tmp_path / "a.zip") as archive:
        assert set(archive.namelist()) == EXPECTED
        archive.extractall(tmp_path / "unzipped")
    verify_release(tmp_path / "unzipped")
    guide = (tmp_path / "unzipped" / "OFFLINE.txt").read_text(encoding="utf-8")
    assert "simulated" in guide
    assert "http.server" in guide
    assert "Apache" in (tmp_path / "unzipped" / "LICENSE").read_text(encoding="utf-8")


def test_zip_refuses_an_unverified_package(tmp_path: Path) -> None:
    build_release(tmp_path / "pkg", 3, SMALL)
    (tmp_path / "pkg" / "study.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ReleaseError):
        build_zip(tmp_path / "pkg", tmp_path / "x.zip")
    assert not (tmp_path / "x.zip").exists()


def test_cli_zip_flag_writes_archive_and_digest(tmp_path: Path) -> None:
    out = tmp_path / "release"
    args = ["--out-dir", str(out / "package"), "--trials", "2", "--patients", "150"]
    assert main([*args, "--zip", str(out / "v.zip")], ENV) == 0
    assert (out / "v.zip").is_file()
    assert (out / "v.zip.sha256").is_file()


def test_packaged_license_matches_repository_license() -> None:
    packaged = Path("src/vitalshift/LICENSE").read_bytes()
    assert packaged == Path("LICENSE").read_bytes()
