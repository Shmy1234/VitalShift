import argparse
import hashlib
import json
import os
import shutil
import sys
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


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vitalshift-release")
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/release"))
    parser.add_argument("--trials", type=int, default=DEFAULT_CONFIG.n_trials)
    parser.add_argument("--patients", type=int, default=DEFAULT_CONFIG.n_patients)
    parser.add_argument("--verify", action="store_true")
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
    except VitalShiftError as error:
        print(f"release failed: {error}", file=sys.stderr)
        return 1
    print(f"release ok: {args.out_dir}")
    return 0


def run() -> None:
    raise SystemExit(main(sys.argv[1:], os.environ))


if __name__ == "__main__":
    run()
