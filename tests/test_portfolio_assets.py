from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_theme_uses_approved_light_background() -> None:
    css = (PROJECT_ROOT / "streamlit_app" / "assets" / "theme.css").read_text(encoding="utf-8")
    assert "#D6E4F0" in css
    assert "--app-bg" in css
    assert "--text:" in css


def test_dashboard_screenshots_cover_all_pages(pipeline_summary: dict) -> None:
    screenshot_dir = PROJECT_ROOT / "outputs" / "dashboard_screenshots"
    expected = {
        "pipeline_health.png",
        "data_quality_monitoring.png",
        "production_intelligence.png",
        "failure_mode_intelligence.png",
        "warehouse_lineage.png",
    }
    actual = {path.name for path in screenshot_dir.glob("*.png")}
    assert expected.issubset(actual)
    for file_name in expected:
        assert (screenshot_dir / file_name).stat().st_size > 10_000


def test_notebooks_are_valid_jupyter_documents() -> None:
    notebooks = sorted((PROJECT_ROOT / "notebooks").glob("*.ipynb"))
    assert len(notebooks) >= 3
    for notebook_path in notebooks:
        payload = json.loads(notebook_path.read_text(encoding="utf-8"))
        assert payload["nbformat"] == 4
        assert len(payload["cells"]) >= 5
        assert payload["metadata"]["language_info"]["version"] == "3.13.1"
