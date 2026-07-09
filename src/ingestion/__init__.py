"""Bronze ingestion components.

Responsibilities:
- Read the source CSV without mutating raw fields.
- Attach source metadata such as file hash and ingestion timestamp.
- Split a static CSV into deterministic UDI-range batches for portfolio-grade
  incremental loading simulation.
"""

from __future__ import annotations

from src.ingestion.bronze import build_bronze_layer, compute_file_sha256, load_raw_csv

__all__ = ["build_bronze_layer", "compute_file_sha256", "load_raw_csv"]
