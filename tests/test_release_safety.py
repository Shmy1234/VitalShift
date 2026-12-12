import importlib
import os
import sys
import zipfile
from pathlib import Path

import pytest

from vitalshift import release
from vitalshift.errors import ReleaseError
from vitalshift.experiment import ExperimentConfig
from vitalshift.release import build_release, build_zip, verify_release

SMALL = ExperimentConfig(n_trials=1, n_patients=120, n_test_patients=80, n_random_policies=1)


def _sentinel(path: Path) -> Path:
    path.mkdir(parents=True)
    (path / "keep.txt").write_text("unrelated", encoding="utf-8")
    return path


def _link(link: Path, target: Path) -> None:
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        if sys.platform != "win32":
            raise
        importlib.import_module("_winapi").CreateJunction(str(target), str(link))


def test_refuses_nonempty_unrelated_output_and_keeps_it(tmp_path: Path) -> None:
    out = _sentinel(tmp_path / "out")
    with pytest.raises(ReleaseError, match="unrelated"):
        build_release(out, 3, SMALL)
    assert (out / "keep.txt").read_text(encoding="utf-8") == "unrelated"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out"]


def test_refuses_output_that_is_a_file(tmp_path: Path) -> None:
    target = tmp_path / "out"
    target.write_text("file", encoding="utf-8")
    with pytest.raises(ReleaseError):
        build_release(target, 3, SMALL)
    assert target.read_text(encoding="utf-8") == "file"


def test_refuses_linked_output_and_leaves_target_untouched(tmp_path: Path) -> None:
    target = _sentinel(tmp_path / "target")
    link = tmp_path / "out"
    _link(link, target)
    with pytest.raises(ReleaseError, match="link"):
        build_release(link, 3, SMALL)
    assert (target / "keep.txt").exists()


def test_existing_partial_sibling_is_never_touched(tmp_path: Path) -> None:
    partial = _sentinel(tmp_path / "out.partial")
    build_release(tmp_path / "out", 3, SMALL)
    verify_release(tmp_path / "out")
    assert (partial / "keep.txt").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out", "out.partial"]


def test_rebuild_replaces_prior_release_and_cleans_staging(tmp_path: Path) -> None:
    out = tmp_path / "out"
    build_release(out, 3, SMALL)
    build_release(out, 4, SMALL)
    assert verify_release(out)["seed"] == 4
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out"]


def test_failure_preserves_previous_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "out"
    build_release(out, 3, SMALL)
    before = (out / "manifest.json").read_bytes()

    def broken(_: object) -> str:
        raise ReleaseError("render failed")

    monkeypatch.setattr(release, "render_dashboard", broken)
    with pytest.raises(ReleaseError, match="render failed"):
        build_release(out, 4, SMALL)
    assert (out / "manifest.json").read_bytes() == before
    verify_release(out)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out"]


def test_zip_refuses_to_overwrite_unrelated_files(tmp_path: Path) -> None:
    build_release(tmp_path / "pkg", 3, SMALL)
    victim = tmp_path / "v.zip"
    victim.write_text("precious", encoding="utf-8")
    with pytest.raises(ReleaseError, match="unrelated"):
        build_zip(tmp_path / "pkg", victim)
    assert victim.read_text(encoding="utf-8") == "precious"
    other = tmp_path / "w.zip"
    (tmp_path / "w.zip.sha256").write_text("notes", encoding="utf-8")
    with pytest.raises(ReleaseError, match="unrelated"):
        build_zip(tmp_path / "pkg", other)
    assert not other.exists()
    with zipfile.ZipFile(tmp_path / "foreign.zip", "w") as archive:
        archive.writestr("readme.txt", "x")
    with pytest.raises(ReleaseError, match="unrelated"):
        build_zip(tmp_path / "pkg", tmp_path / "foreign.zip")


def test_zip_replaces_its_own_previous_archive(tmp_path: Path) -> None:
    build_release(tmp_path / "pkg", 3, SMALL)
    first = build_zip(tmp_path / "pkg", tmp_path / "v.zip")
    assert build_zip(tmp_path / "pkg", tmp_path / "v.zip") == first
    assert sorted(p.name for p in tmp_path.iterdir()) == ["pkg", "v.zip", "v.zip.sha256"]


def test_zip_refuses_linked_target(tmp_path: Path) -> None:
    build_release(tmp_path / "pkg", 3, SMALL)
    real = tmp_path / "real.zip"
    real.write_text("precious", encoding="utf-8")
    link = tmp_path / "v.zip"
    try:
        os.symlink(real, link)
    except OSError:
        real_dir = _sentinel(tmp_path / "real_dir")
        link_dir = tmp_path / "link_dir"
        _link(link_dir, real_dir)
        with pytest.raises(ReleaseError, match="link"):
            build_zip(tmp_path / "pkg", link_dir / "v.zip")
        assert (real_dir / "keep.txt").read_text(encoding="utf-8") == "unrelated"
        return
    with pytest.raises(ReleaseError, match="link"):
        build_zip(tmp_path / "pkg", link)
    assert real.read_text(encoding="utf-8") == "precious"
