from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.config import RAW_DATA_PATH
from src.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the Enterprise Manufacturing Data Platform batch flow."
    )
    parser.add_argument(
        "--raw-path",
        default=str(RAW_DATA_PATH),
        help="Path to the AI4I raw CSV source file.",
    )
    parser.add_argument(
        "--summary-json",
        action="store_true",
        help="Print the pipeline summary as formatted JSON for orchestrators.",
    )
    return parser.parse_args()


def execute_flow(raw_path: str | Path = RAW_DATA_PATH) -> dict[str, Any]:
    return run_pipeline(raw_path=Path(raw_path))


def main() -> None:
    args = parse_args()
    summary = execute_flow(args.raw_path)
    if args.summary_json:
        print(json.dumps(summary, indent=2))
        return
    print(
        "Manufacturing pipeline completed: "
        f"status={summary['status']}, "
        f"records_processed={summary['records_processed']:,}, "
        f"data_quality_score={summary['data_quality_score']:.2f}%"
    )


if __name__ == "__main__":
    main()
