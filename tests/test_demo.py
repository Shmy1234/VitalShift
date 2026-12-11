import json
from pathlib import Path

from vitalshift.demo import PLACEHOLDER, main, render_dashboard

ENV = {"APP_ENV": "test", "LOG_LEVEL": "info", "RANDOM_SEED": "5"}


def test_render_dashboard_inlines_data_safely() -> None:
    page = render_dashboard({"label": "simulated", "note": "</script><b>"})
    assert PLACEHOLDER not in page
    assert "</script><b>" not in page
    assert '"label": "simulated"' in page
    assert "__STYLES_HTML__" not in page
    assert "__RESULTS_JS__" not in page
    assert "__EXPLORER_JS__" not in page
    assert "<style>" in page
    assert "function timelines()" in page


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
