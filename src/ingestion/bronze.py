from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import BATCH_SIZE


def compute_file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_raw_csv(raw_path: Path) -> pd.DataFrame:
    return pd.read_csv(raw_path)


def build_bronze_layer(
    raw_df: pd.DataFrame,
    raw_path: Path,
    pipeline_run_id: str,
    batch_size: int = BATCH_SIZE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    ingestion_timestamp_utc = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_file_hash = compute_file_sha256(raw_path)

    bronze_df = raw_df.copy(deep=True)
    bronze_df["source_row_number"] = range(1, len(bronze_df) + 1)
    bronze_df["source_file_name"] = raw_path.name
    bronze_df["source_file_sha256"] = source_file_hash
    bronze_df["ingestion_timestamp_utc"] = ingestion_timestamp_utc
    bronze_df["pipeline_run_id"] = pipeline_run_id

    batch_number = ((bronze_df["UDI"].astype(int) - 1) // batch_size) + 1
    batch_start = ((batch_number - 1) * batch_size) + 1
    batch_end = batch_number * batch_size
    bronze_df["ingestion_batch_id"] = [
        f"{pipeline_run_id}-UDI-{start:05d}-{end:05d}"
        for start, end in zip(batch_start, batch_end, strict=True)
    ]

    batch_summary = (
        bronze_df.groupby("ingestion_batch_id", as_index=False)
        .agg(
            udi_min=("UDI", "min"),
            udi_max=("UDI", "max"),
            source_rows=("UDI", "count"),
            bronze_rows=("UDI", "count"),
            source_file_name=("source_file_name", "first"),
            source_file_sha256=("source_file_sha256", "first"),
            ingestion_timestamp_utc=("ingestion_timestamp_utc", "first"),
            pipeline_run_id=("pipeline_run_id", "first"),
        )
        .sort_values("udi_min")
    )
    batch_summary["batch_status"] = "loaded"
    batch_summary["reconciliation_status"] = batch_summary.apply(
        lambda row: "pass" if row["source_rows"] == row["bronze_rows"] else "fail",
        axis=1,
    )

    return bronze_df, batch_summary
