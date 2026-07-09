#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

PYTHON_EXECUTABLE="${PYTHON_EXECUTABLE:-python}"

echo "==> Checking Python runtime"
"$PYTHON_EXECUTABLE" --version

echo "==> Running manufacturing data platform pipeline"
"$PYTHON_EXECUTABLE" -m src.pipeline

if [[ "${RUN_TESTS:-0}" == "1" ]]; then
  echo "==> Running pytest validation suite"
  "$PYTHON_EXECUTABLE" -m pytest
fi

if [[ "${SQL_SMOKE_CHECK:-0}" == "1" ]]; then
  echo "==> Running DuckDB warehouse smoke checks"
  "$PYTHON_EXECUTABLE" scripts/run_sql_smoke_check.py
fi

echo "==> Pipeline command completed"
