import tomllib
from collections.abc import Callable
from pathlib import Path

import pytest

from vitalshift import cli, demo, release


def test_console_scripts_point_at_run_functions() -> None:
    data = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    scripts = data["project"]["scripts"]
    assert scripts == {
        "vitalshift": "vitalshift.cli:run",
        "vitalshift-demo": "vitalshift.demo:run",
        "vitalshift-release": "vitalshift.release:run",
    }


def test_release_run_reports_failure_exit_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("sys.argv", ["vitalshift-release", "--verify", "--out-dir", str(tmp_path)])
    with pytest.raises(SystemExit) as stop:
        release.run()
    assert stop.value.code == 1


@pytest.mark.parametrize("runner", [cli.run, demo.run])
def test_run_rejects_bad_arguments(
    runner: Callable[[], None], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("sys.argv", ["x", "--trials", "zero"])
    with pytest.raises(SystemExit) as stop:
        runner()
    assert stop.value.code == 2
