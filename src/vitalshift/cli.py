import argparse
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path

from vitalshift.experiment import ExperimentConfig, run_experiment, validate_config
from vitalshift.report import build_report, write_report
from vitalshift.settings import Settings

DEFAULT_CONFIG = ExperimentConfig()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vitalshift")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=DEFAULT_CONFIG.n_trials)
    parser.add_argument("--patients", type=int, default=DEFAULT_CONFIG.n_patients)
    return parser


def main(argv: Sequence[str], environ: Mapping[str, str]) -> int:
    args = _parser().parse_args(argv)
    settings = Settings.from_env(environ)
    config = replace(DEFAULT_CONFIG, n_trials=args.trials, n_patients=args.patients)
    validate_config(config)
    summary = run_experiment(settings.random_seed, config)
    write_report(args.out, build_report(summary, config, settings.random_seed))
    return 0


def run() -> None:
    raise SystemExit(main(sys.argv[1:], os.environ))


if __name__ == "__main__":
    run()
