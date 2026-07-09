from __future__ import annotations

from datetime import datetime
from importlib import import_module
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _pipeline_command() -> str:
    return f"cd {PROJECT_ROOT!s} && python -m src.pipeline"


def _load_airflow_primitives() -> tuple[Any | None, Any | None]:
    try:
        airflow_module = import_module("airflow")
        bash_module = import_module("airflow.operators.bash")
    except ImportError:
        return None, None

    return getattr(airflow_module, "DAG"), getattr(bash_module, "BashOperator")


def build_dag() -> Any | None:
    dag_class, bash_operator = _load_airflow_primitives()
    if dag_class is None or bash_operator is None:
        return None

    with dag_class(
        dag_id="enterprise_manufacturing_data_platform",
        description="Batch orchestration for AI4I manufacturing medallion pipeline.",
        start_date=datetime(2026, 1, 1),
        schedule=None,
        catchup=False,
        tags=["manufacturing", "data-engineering", "duckdb", "portfolio"],
        default_args={"owner": "data-engineering", "retries": 0},
    ) as airflow_dag:
        bash_operator(
            task_id="run_medallion_pipeline",
            bash_command=_pipeline_command(),
        )

    return airflow_dag


dag = build_dag()


def describe_dag_artifact() -> dict[str, str]:
    return {
        "dag_id": "enterprise_manufacturing_data_platform",
        "status": "Airflow DAG artifact available when apache-airflow is installed.",
        "local_runner": "python -m src.pipeline",
        "pipeline_command": _pipeline_command(),
    }