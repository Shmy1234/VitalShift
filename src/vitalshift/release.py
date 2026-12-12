import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

from vitalshift.demo import render_dashboard
from vitalshift.errors import ReleaseError, VitalShiftError
from vitalshift.experiment import ExperimentConfig, validate_config
from vitalshift.leakage import audit_leakage
from vitalshift.settings import Settings
from vitalshift.study import run_study

MANIFEST = "manifest.json"
FORMAT = 1
LICENSE = Path(__file__).parent / "LICENSE"
ZIP_TIME = (2026, 1, 1, 0, 0, 0)
OFFLINE = """VitalShift synthetic release (simulated data only, not clinical evidence)

Contents: index.html (dashboard), study.json (simulated results),
manifest.json (SHA-256 digests, seed, settings, leakage checks), LICENSE (Apache-2.0).

Open offline: double-click index.html, or serve locally with
  python -m http.server 8000 --bind 127.0.0.1
and open http://127.0.0.1:8000/ in a browser.

Verify integrity: pip install vitalshift, then
  vitalshift-release --verify --out-dir <this folder>

Reproduce: APP_ENV=release LOG_LEVEL=info RANDOM_SEED=1234
  vitalshift-release --out-dir artifacts/release/package \
    --zip artifacts/release/vitalshift-synthetic.zip
Keyboard: Tab through controls, arrow keys inside groups and the matrix,
Escape closes the inspector.
"""
DEFAULT_CONFIG = ExperimentConfig()


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


EXPECTED_FILES = frozenset({"index.html", "study.json"})
RELEASE_FILES = frozenset({*EXPECTED_FILES, MANIFEST})
ZIP_ENTRIES = frozenset({*RELEASE_FILES, "LICENSE", "OFFLINE.txt"})
SHA256 = re.compile(r"[0-9a-f]{64}")
SIDECAR = re.compile(r"[0-9a-f]{64}  \S+\n")
REPARSE_POINT = 0x400


def _is_link(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    attributes = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(attributes & REPARSE_POINT)


def _check_output_dir(out_dir: Path) -> bool:
    if _is_link(out_dir) or _is_link(out_dir.parent):
        raise ReleaseError(f"refusing linked output {out_dir}")
    if not out_dir.exists():
        return False
    if not out_dir.is_dir():
        raise ReleaseError(f"output {out_dir} is not a directory")
    names = {child.name for child in out_dir.iterdir()}
    if not names:
        return True
    if not names <= RELEASE_FILES or MANIFEST not in names:
        raise ReleaseError(f"refusing to replace unrelated content in {out_dir}")
    try:
        manifest = json.loads((out_dir / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ReleaseError(f"refusing to replace unrelated content in {out_dir}") from error
    if not isinstance(manifest, dict) or manifest.get("label") != "simulated":
        raise ReleaseError(f"refusing to replace unrelated content in {out_dir}")
    return True


def _write_package(staging: Path, seed: int, config: ExperimentConfig) -> dict[str, Any]:
    study = run_study(seed, config)
    (staging / "study.json").write_text(json.dumps(study, indent=2, sort_keys=True), "utf-8")
    (staging / "index.html").write_text(render_dashboard(study), "utf-8")
    manifest = {
        "format": FORMAT,
        "label": "simulated",
        "disclaimer": study["disclaimer"],
        "seed": seed,
        "config": asdict(config),
        "leakage": study["leakage"],
        "files": {name: _digest(staging / name) for name in ("index.html", "study.json")},
    }
    (staging / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True), "utf-8")
    return manifest


def _swap_in(staging: Path, out_dir: Path, existed: bool) -> None:
    if not existed:
        staging.replace(out_dir)
        return
    backup = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.old-", dir=out_dir.parent))
    backup.rmdir()
    out_dir.replace(backup)
    try:
        staging.replace(out_dir)
    except OSError:
        backup.replace(out_dir)
        raise
    shutil.rmtree(backup)


def build_release(out_dir: Path, seed: int, config: ExperimentConfig) -> dict[str, Any]:
    checks = audit_leakage(seed, config)
    failed = [c["name"] for c in checks if not c["passed"]]
    if failed:
        raise ReleaseError(f"leakage checks failed: {', '.join(failed)}")
    validate_config(config)
    existed = _check_output_dir(out_dir)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.staging-", dir=out_dir.parent))
    try:
        manifest = _write_package(staging, seed, config)
        _check_output_dir(out_dir)
        _swap_in(staging, out_dir, existed)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return manifest


def _load_json_object(path: Path, label: str) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ReleaseError(f"invalid {label} in {path.parent}") from error
    if not isinstance(data, dict):
        raise ReleaseError(f"invalid {label} in {path.parent}")
    return data


def verify_release(out_dir: Path) -> dict[str, Any]:
    path = out_dir / MANIFEST
    if _is_link(path) or not path.is_file():
        raise ReleaseError(f"missing {MANIFEST} in {out_dir}")
    manifest = _load_json_object(path, MANIFEST)
    fmt = manifest.get("format")
    if manifest.get("label") != "simulated" or type(fmt) is not int or fmt != FORMAT:
        raise ReleaseError("manifest is not a simulated release of a supported format")
    disclaimer = manifest.get("disclaimer")
    seed = manifest.get("seed")
    config = manifest.get("config")
    if (
        not isinstance(disclaimer, str)
        or not disclaimer.strip()
        or type(seed) is not int
        or not isinstance(config, dict)
    ):
        raise ReleaseError("manifest is missing required simulated provenance metadata")
    files = manifest.get("files")
    if not isinstance(files, dict) or set(files) != EXPECTED_FILES:
        raise ReleaseError("manifest files list is incomplete or unexpected")
    for name, expected in files.items():
        if not isinstance(expected, str) or not SHA256.fullmatch(expected):
            raise ReleaseError(f"manifest digest for {name} is malformed")
        target = out_dir / name
        if _is_link(target) or not target.is_file() or _digest(target) != expected:
            raise ReleaseError(f"{name} is missing or does not match the manifest")
    leakage = manifest.get("leakage")
    if (
        not isinstance(leakage, list)
        or not leakage
        or not all(
            isinstance(c, dict) and isinstance(c.get("name"), str) and c.get("passed") is True
            for c in leakage
        )
    ):
        raise ReleaseError("manifest records failed or malformed leakage checks")
    study = _load_json_object(out_dir / "study.json", "study.json")
    if (
        study.get("label") != "simulated"
        or study.get("disclaimer") != disclaimer
        or study.get("config") != config
        or study.get("leakage") != leakage
    ):
        raise ReleaseError("study.json provenance does not match the manifest")
    return manifest


def _check_zip_target(zip_path: Path, sidecar: Path) -> None:
    for path in (zip_path, sidecar, zip_path.parent):
        if _is_link(path):
            raise ReleaseError(f"refusing linked path {path}")
    if zip_path.exists():
        if not zip_path.is_file():
            raise ReleaseError(f"refusing to replace unrelated {zip_path}")
        try:
            with zipfile.ZipFile(zip_path) as archive:
                names = set(archive.namelist())
        except (OSError, zipfile.BadZipFile) as error:
            raise ReleaseError(f"refusing to replace unrelated {zip_path}") from error
        if names != ZIP_ENTRIES:
            raise ReleaseError(f"refusing to replace unrelated {zip_path}")
    if sidecar.exists():
        text = sidecar.read_text(encoding="utf-8") if sidecar.is_file() else ""
        if not SIDECAR.fullmatch(text):
            raise ReleaseError(f"refusing to replace unrelated {sidecar}")


def _write_zip(target: Path, entries: dict[str, bytes]) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, entries[name])


def build_zip(package_dir: Path, zip_path: Path) -> str:
    manifest = verify_release(package_dir)
    sidecar = zip_path.with_name(zip_path.name + ".sha256")
    _check_zip_target(zip_path, sidecar)
    entries = {name: (package_dir / name).read_bytes() for name in [*manifest["files"], MANIFEST]}
    entries["LICENSE"] = LICENSE.read_bytes()
    entries["OFFLINE.txt"] = OFFLINE.encode("utf-8")
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(prefix=f".{zip_path.name}.", dir=zip_path.parent)
    os.close(handle)
    temporary = Path(name)
    try:
        _write_zip(temporary, entries)
        digest = _digest(temporary)
        _check_zip_target(zip_path, sidecar)
        temporary.replace(zip_path)
    finally:
        temporary.unlink(missing_ok=True)
    sidecar.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    return digest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vitalshift-release")
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/release/package"))
    parser.add_argument("--trials", type=int, default=DEFAULT_CONFIG.n_trials)
    parser.add_argument("--patients", type=int, default=DEFAULT_CONFIG.n_patients)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--zip", type=Path)
    return parser


def main(argv: Sequence[str], environ: Mapping[str, str]) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.verify:
            verify_release(args.out_dir)
        else:
            settings = Settings.from_env(environ)
            config = replace(DEFAULT_CONFIG, n_trials=args.trials, n_patients=args.patients)
            build_release(args.out_dir, settings.random_seed, config)
            if args.zip:
                build_zip(args.out_dir, args.zip)
    except VitalShiftError as error:
        print(f"release failed: {error}", file=sys.stderr)
        return 1
    print(f"release ok: {args.out_dir}")
    return 0


def run() -> None:
    raise SystemExit(main(sys.argv[1:], os.environ))


if __name__ == "__main__":
    run()
