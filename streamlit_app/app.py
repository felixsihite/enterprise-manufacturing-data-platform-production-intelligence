from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent))

from utils import (
    apply_theme,
    availability_check,
    format_int,
    format_pct,
    format_seconds,
    kpi_grid,
    label_bars,
    load_mart,
    page_header,
    section_heading,
    show_dataframe,
    status_pill,
    style_figure,
)


st.set_page_config(
    page_title="Enterprise Manufacturing Data Platform",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed",
)

palette = apply_theme()
availability_check()

page_header(
    "Pipeline Health Overview",
    "Operational view of the latest governed batch run, source-to-target reconciliation, validation status, and production KPI readiness.",
)

pipeline_health = load_mart("mart_pipeline_health")
production_overview = load_mart("mart_production_overview")
batch_history = load_mart("mart_ingestion_batch_history")
quality_scorecard = load_mart("mart_data_quality_scorecard")

latest = pipeline_health.iloc[0]
overview = production_overview.iloc[0]

status_pill(str(latest["pipeline_status"]))

kpi_grid(
    [
        ("Records Processed", format_int(latest["records_processed"]), "Silver layer output"),
        ("Data Quality Score", format_pct(latest["data_quality_score"]), "Blocking checks"),
        ("Failed Checks", format_int(latest["failed_validation_count"]), "Blocking validations"),
        ("Pipeline Duration", format_seconds(latest["duration_seconds"]), "Latest run"),
        ("Machine Failures", format_int(overview["machine_failure_count"]), "Failure target count"),
        ("Failure Rate", format_pct(overview["machine_failure_rate_pct"]), "All observations"),
        ("High Risk Records", format_int(overview["high_operating_risk_count"]), "Engineered risk band"),
        ("Advisory Records", format_int(overview["advisory_record_count"]), "Source label audit"),
    ],
    columns=2,
)

section_heading("Batch and Validation Monitoring", "Every bar includes explicit value labels for fast reviewer scanning.")
left, right = st.columns([1.15, 1])
with left:
    batch_chart = batch_history.assign(row_label=batch_history["bronze_rows"].map(format_int))
    fig = px.bar(
        batch_chart,
        x="ingestion_batch_id",
        y="bronze_rows",
        color="reconciliation_status",
        text="row_label",
        color_discrete_map={"pass": palette["green"], "fail": palette["red"]},
        title="Batch Ingestion Reconciliation",
        labels={"ingestion_batch_id": "Batch", "bronze_rows": "Rows"},
    )
    fig.update_xaxes(tickangle=-20)
    st.plotly_chart(style_figure(label_bars(fig), palette, 430), width="stretch")

with right:
    status_counts = quality_scorecard["status"].value_counts().reset_index()
    status_counts.columns = ["status", "checks"]
    status_counts["check_label"] = status_counts["checks"].map(format_int)
    fig = px.bar(
        status_counts,
        x="status",
        y="checks",
        color="status",
        text="check_label",
        color_discrete_map={"PASS": palette["green"], "WARN": palette["amber"], "FAIL": palette["red"]},
        title="Validation Status Distribution",
        labels={"status": "Status", "checks": "Checks"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 430), width="stretch")

section_heading("Latest Pipeline Run", "Persisted observability record written by the batch runner.")
show_dataframe(pipeline_health)
