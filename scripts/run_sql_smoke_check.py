from __future__ import annotations

from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WAREHOUSE_PATH = PROJECT_ROOT / "outputs" / "warehouse" / "manufacturing_intelligence.duckdb"
SMOKE_SQL_PATH = PROJECT_ROOT / "sql" / "04_validation" / "090_run_warehouse_smoke_checks.sql"


def run_sql_smoke_check() -> None:
    if not WAREHOUSE_PATH.exists():
        raise FileNotFoundError(
            f"Warehouse database not found: {WAREHOUSE_PATH}. Run `python -m src.pipeline` first."
        )
    if not SMOKE_SQL_PATH.exists():
        raise FileNotFoundError(f"Smoke-check SQL file not found: {SMOKE_SQL_PATH}")

    sql = SMOKE_SQL_PATH.read_text(encoding="utf-8")
    with duckdb.connect(str(WAREHOUSE_PATH), read_only=True) as connection:
        result = connection.execute(sql).fetchdf()

    print(result.to_string(index=False))
    failed = result[result["status"] != "PASS"]
    if not failed.empty:
        raise SystemExit(f"SQL smoke check failed for {len(failed)} validation(s).")


if __name__ == "__main__":
    run_sql_smoke_check()
