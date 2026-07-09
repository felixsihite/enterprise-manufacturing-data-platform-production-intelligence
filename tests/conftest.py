from __future__ import annotations

import pytest

from src.pipeline import run_pipeline


@pytest.fixture(scope="session")
def pipeline_summary() -> dict:
    return run_pipeline()
