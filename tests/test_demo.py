import json
import re
from pathlib import Path

import pytest

from vitalshift.demo import PLACEHOLDER, main, render_dashboard
from vitalshift.errors import SettingsError

ENV = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "5"}


def test_render_dashboard_inlines_data_safely() -> None:
    payload = {"label": "simulated", "note": "</script><b>"}
    page = render_dashboard(payload)
    assert PLACEHOLDER not in page
    assert "</script><b>" not in page
    assert '"label": "simulated"' in page
    assert "__STYLES_HTML__" not in page
    assert "__RESULTS_JS__" not in page
    assert "__EXPLORER_JS__" not in page
    assert "<style>" in page
    assert "function timelines()" in page
    match = re.search(r'<script id="study" type="application/json">(.*?)</script>', page, re.S)
    assert match is not None
    assert json.loads(match.group(1)) == payload


def test_demo_writes_study_and_page(tmp_path: Path) -> None:
    opened: list[str] = []
    args = ["--out-dir", str(tmp_path), "--trials", "2", "--patients", "200", "--open"]
    assert main(args, ENV, opened.append) == 0
    study = json.loads((tmp_path / "study.json").read_text(encoding="utf-8"))
    page = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert study["label"] == "simulated"
    assert study["seeds"] == [5, 6]
    assert "VitalShift" in page
    assert opened == [(tmp_path / "index.html").resolve().as_uri()]


def test_demo_does_not_open_browser_unless_asked(tmp_path: Path) -> None:
    opened: list[str] = []
    assert (
        main(["--out-dir", str(tmp_path), "--trials", "2", "--patients", "200"], ENV, opened.append)
        == 0
    )
    assert opened == []


def test_demo_creates_nested_output_dir_and_validates_env(tmp_path: Path) -> None:
    nested = tmp_path / "a" / "b" / "demo"
    assert (
        main(["--out-dir", str(nested), "--trials", "2", "--patients", "200"], ENV, lambda _: None)
        == 0
    )
    assert (nested / "study.json").exists()
    assert (nested / "index.html").exists()
    with pytest.raises(SettingsError):
        main(["--out-dir", str(nested)], {"APP_ENV": "test"}, lambda _: None)
