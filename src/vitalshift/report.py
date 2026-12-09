import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from vitalshift.experiment import ExperimentConfig, ExperimentSummary

DISCLAIMER = (
    "All numbers are simulated on synthetic physiology and synthetic observation policies; "
    "this is not clinical evidence and not a measured cross-hospital result."
)


def build_report(
    summary: ExperimentSummary, config: ExperimentConfig, base_seed: int
) -> dict[str, Any]:
    return {
        "label": "simulated",
        "disclaimer": DISCLAIMER,
        "seeds": [base_seed + index for index in range(summary.n_trials)],
        "config": asdict(config),
        "results": {name: asdict(method) for name, method in summary.methods.items()},
    }


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
