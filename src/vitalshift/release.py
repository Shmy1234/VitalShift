import argparse
import hashlib
import json
import os
import shutil
import sys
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


def build_release(out_dir: Path, seed: int, config: ExperimentConfig) -> dict[str, Any]:
    checks = audit_leakage(seed, config)
    failed = [c["name"] for c in checks if not c["passed"]]
    if failed:
        raise ReleaseError(f"leakage checks failed: {', '.join(failed)}")
    validate_config(config)
    study = run_study(seed, config)
    staging = out_dir.with_name(out_dir.name + ".partial")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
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
    shutil.rmtree(out_dir, ignore_errors=True)
    staging.replace(out_dir)
    return manifest


def verify_release(out_dir: Path) -> dict[str, Any]:
    path = out_dir / MANIFEST
    if not path.is_file():
        raise ReleaseError(f"missing {MANIFEST} in {out_dir}")
    manifest: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("label") != "simulated" or manifest.get("format") != FORMAT:
        raise ReleaseError("manifest is not a simulated release of a supported format")
    for name, expected in manifest["files"].items():
        target = out_dir / name
        if not target.is_file() or _digest(target) != expected:
            raise ReleaseError(f"{name} is missing or does not match the manifest")
    if not all(c["passed"] for c in manifest["leakage"]):
        raise ReleaseError("manifest records failed leakage checks")
    return manifest


def build_zip(package_dir: Path, zip_path: Path) -> str:
    manifest = verify_release(package_dir)
    entries = {name: (package_dir / name).read_bytes() for name in [*manifest["files"], MANIFEST]}
    entries["LICENSE"] = LICENSE.read_bytes()
    entries["OFFLINE.txt"] = OFFLINE.encode("utf-8")
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, entries[name])
    digest = _digest(zip_path)
    zip_path.with_name(zip_path.name + ".sha256").write_text(
        f"{digest}  {zip_path.name}\n", encoding="utf-8"
    )
    return digest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vitalshift-release")
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/release"))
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
