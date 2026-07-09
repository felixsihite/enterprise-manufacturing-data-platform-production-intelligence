"""Warehouse loading components.

DuckDB is used as the local analytical warehouse engine for this portfolio
implementation. The loader writes staging, dimension, fact, mart, and lineage
objects into the `manufacturing` schema.
"""

from __future__ import annotations

from src.loading.warehouse import load_tables_to_duckdb, validate_warehouse_tables

__all__ = ["load_tables_to_duckdb", "validate_warehouse_tables"]
