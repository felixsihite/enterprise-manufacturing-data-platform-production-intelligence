"""Enterprise Manufacturing Data Platform package.

The package contains a portable batch data platform for the AI4I 2020
manufacturing dataset. The public surface intentionally exposes the pipeline
entry point and project metadata so orchestration wrappers, notebooks, tests,
and future CI jobs can import the same contract.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from src.pipeline import run_pipeline

__all__ = ["run_pipeline"]

__project_name__ = "Enterprise Manufacturing Data Platform & Production Intelligence"
__version__ = "1.0.0"
__python_version__ = "3.13.1"
__warehouse_engine__ = "DuckDB"


def __getattr__(name: str) -> Any:
    if name == "run_pipeline":
        from src.pipeline import run_pipeline

        return run_pipeline
    raise AttributeError(f"module 'src' has no attribute {name!r}")