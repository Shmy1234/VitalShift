import argparse
import json
import os
import sys
import webbrowser
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

from vitalshift.experiment import ExperimentConfig, validate_config
from vitalshift.settings import Settings
from vitalshift.study import run_study

PLACEHOLDER = "__STUDY_JSON__"
TEMPLATE = Path(__file__).parent / "web" / "dashboard.html"
DEFAULT_CONFIG = ExperimentConfig()


def render_dashboard(study: dict[str, Any]) -> str:
    payload = json.dumps(study, sort_keys=True).replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8")
    for marker, name in (
        ("__STYLES_HTML__", "styles.html"),
        ("__RESULTS_JS__", "results.html"),
        ("__EXPLORER_JS__", "explorer.html"),
    ):
        page = page.replace(marker, (TEMPLATE.parent / name).read_text(encoding="utf-8"))
    return page.replace(PLACEHOLDER, payload)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vitalshift-demo")
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/demo"))
    parser.add_argument("--trials", type=int, default=DEFAULT_CONFIG.n_trials)
    parser.add_argument("--patients", type=int, default=DEFAULT_CONFIG.n_patients)
    parser.add_argument("--open", action="store_true")
    return parser


def main(argv: Sequence[str], environ: Mapping[str, str], opener: Callable[[str], Any]) -> int:
    args = _parser().parse_args(argv)
    settings = Settings.from_env(environ)
    config = replace(DEFAULT_CONFIG, n_trials=args.trials, n_patients=args.patients)
    validate_config(config)
    study = run_study(settings.random_seed, config)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "study.json").write_text(
        json.dumps(study, indent=2, sort_keys=True), encoding="utf-8"
    )
    page = args.out_dir / "index.html"
    page.write_text(render_dashboard(study), encoding="utf-8")
    if args.open:
        opener(page.resolve().as_uri())
    return 0


def run() -> None:
    raise SystemExit(main(sys.argv[1:], os.environ, webbrowser.open))


if __name__ == "__main__":
    run()
