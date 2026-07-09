from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
LOG_DIR = PROJECT_ROOT / "logs"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
REPORT_DIR = OUTPUT_DIR / "reports"
WAREHOUSE_DIR = OUTPUT_DIR / "warehouse"

RAW_DATA_PATH = RAW_DIR / "ai4i2020.csv"
BRONZE_DATA_PATH = BRONZE_DIR / "ai4i2020_bronze.csv"
SILVER_DATA_PATH = SILVER_DIR / "ai4i2020_silver.csv"
BATCH_SUMMARY_PATH = BRONZE_DIR / "ingestion_batch_summary.csv"
WAREHOUSE_DB_PATH = WAREHOUSE_DIR / "manufacturing_intelligence.duckdb"
LATEST_RUN_SUMMARY_PATH = REPORT_DIR / "latest_pipeline_run.json"
DATA_QUALITY_REPORT_PATH = REPORT_DIR / "data_quality_report.csv"
DATA_QUALITY_REPORT_JSON_PATH = REPORT_DIR / "data_quality_report.json"
PIPELINE_RUN_LOG_PATH = LOG_DIR / "pipeline_runs.csv"

BATCH_SIZE = 2500

EXPECTED_RAW_COLUMNS = [
    "UDI",
    "Product ID",
    "Type",
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
    "Machine failure",
    "TWF",
    "HDF",
    "PWF",
    "OSF",
    "RNF",
]

COLUMN_RENAME_MAP = {
    "UDI": "production_record_id",
    "Product ID": "product_id",
    "Type": "product_quality_type",
    "Air temperature [K]": "air_temperature_k",
    "Process temperature [K]": "process_temperature_k",
    "Rotational speed [rpm]": "rotational_speed_rpm",
    "Torque [Nm]": "torque_nm",
    "Tool wear [min]": "tool_wear_min",
    "Machine failure": "machine_failure_flag",
    "TWF": "twf_flag",
    "HDF": "hdf_flag",
    "PWF": "pwf_flag",
    "OSF": "osf_flag",
    "RNF": "rnf_flag",
}

RAW_FLAG_COLUMNS = ["Machine failure", "TWF", "HDF", "PWF", "OSF", "RNF"]
SILVER_FLAG_COLUMNS = [
    "machine_failure_flag",
    "twf_flag",
    "hdf_flag",
    "pwf_flag",
    "osf_flag",
    "rnf_flag",
]
FAILURE_MODE_COLUMNS = ["twf_flag", "hdf_flag", "pwf_flag", "osf_flag", "rnf_flag"]

PRODUCT_TYPE_DIMENSION = {
    "L": {
        "product_type_name": "Low quality variant",
        "portfolio_segment": "Volume product segment",
    },
    "M": {
        "product_type_name": "Medium quality variant",
        "portfolio_segment": "Standard product segment",
    },
    "H": {
        "product_type_name": "High quality variant",
        "portfolio_segment": "Premium product segment",
    },
}

FAILURE_MODE_DIMENSION = {
    "TWF": {
        "failure_mode_name": "Tool Wear Failure",
        "flag_column": "twf_flag",
        "business_definition": "Failure associated with tool wear threshold behavior.",
    },
    "HDF": {
        "failure_mode_name": "Heat Dissipation Failure",
        "flag_column": "hdf_flag",
        "business_definition": "Failure associated with low temperature delta and low speed.",
    },
    "PWF": {
        "failure_mode_name": "Power Failure",
        "flag_column": "pwf_flag",
        "business_definition": "Failure associated with abnormal mechanical power demand.",
    },
    "OSF": {
        "failure_mode_name": "Overstrain Failure",
        "flag_column": "osf_flag",
        "business_definition": "Failure associated with tool wear and torque overstrain.",
    },
    "RNF": {
        "failure_mode_name": "Random Failure",
        "flag_column": "rnf_flag",
        "business_definition": "Random failure indicator provided by the source dataset.",
    },
}

NUMERIC_RANGE_RULES = {
    "Air temperature [K]": (295.0, 305.0),
    "Process temperature [K]": (305.0, 314.0),
    "Rotational speed [rpm]": (1000, 3000),
    "Torque [Nm]": (0.0, 80.0),
    "Tool wear [min]": (0, 260),
}

APPROVED_DASHBOARD_THEME = {
    "light_background": "#D6E4F0",
    "card_background": "#F7FAFC",
    "secondary_surface": "#E2E2E2",
    "primary_text": "#172033",
    "secondary_text": "#52616B",
    "industrial_navy": "#0B1F33",
    "accent_blue": "#2563EB",
    "machine_teal": "#1F7A8C",
    "healthy_green": "#2E7D32",
    "warning_amber": "#B7791F",
    "failure_red": "#C62828",
    "neutral_gray": "#64748B",
    "dark_background": "#0B1F33",
    "dark_surface": "#132F4C",
    "dark_primary_text": "#F8FAFC",
    "dark_secondary_text": "#CBD5E1",
}


def ensure_project_directories() -> None:
    for path in [
        BRONZE_DIR,
        SILVER_DIR,
        GOLD_DIR,
        LOG_DIR,
        REPORT_DIR,
        WAREHOUSE_DIR,
        OUTPUT_DIR / "dashboard_screenshots",
    ]:
        path.mkdir(parents=True, exist_ok=True)
