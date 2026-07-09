from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))

from utils import (
    apply_theme,
    availability_check,
    format_int,
    format_pct,
    kpi_grid,
    label_bars,
    load_mart,
    page_header,
    section_heading,
    show_dataframe,
    style_figure,
)


st.set_page_config(page_title="Data Quality Monitoring", layout="wide", initial_sidebar_state="collapsed")
palette = apply_theme()
availability_check()

page_header(
    "Data Quality Monitoring",
    "Validation scorecard for schema, completeness, uniqueness, binary flags, range checks, reconciliation, and advisory source-label audits.",
)

scorecard = load_mart("mart_data_quality_scorecard")
pipeline_health = load_mart("mart_pipeline_health").iloc[0]

passes = int((scorecard["status"] == "PASS").sum())
warnings = int((scorecard["status"] == "WARN").sum())
failures = int((scorecard["status"] == "FAIL").sum())

kpi_grid(
    [
        ("Quality Score", format_pct(pipeline_health["data_quality_score"]), "Blocking checks"),
        ("Passed Checks", format_int(passes), "Automated validations"),
        ("Failed Checks", format_int(failures), "Blocking failures"),
        ("Advisory Warnings", format_int(warnings), "Non-blocking audits"),
    ],
    columns=2,
)

section_heading("Validation Coverage", "Blocking controls drive the score; advisory controls remain visible for governance review.")
left, right = st.columns([1, 1])
with left:
    by_layer = scorecard.groupby(["layer", "status"], as_index=False).size()
    by_layer["check_label"] = by_layer["size"].map(format_int)
    fig = px.bar(
        by_layer,
        x="layer",
        y="size",
        color="status",
        text="check_label",
        barmode="group",
        color_discrete_map={"PASS": palette["green"], "WARN": palette["amber"], "FAIL": palette["red"]},
        title="Validation Results by Layer",
        labels={"layer": "Layer", "size": "Checks"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

with right:
    severity = scorecard.groupby(["severity", "status"], as_index=False).size()
    severity["check_label"] = severity["size"].map(format_int)
    fig = px.bar(
        severity,
        x="severity",
        y="size",
        color="status",
        text="check_label",
        barmode="group",
        color_discrete_map={"PASS": palette["green"], "WARN": palette["amber"], "FAIL": palette["red"]},
        title="Blocking vs Advisory Controls",
        labels={"severity": "Severity", "size": "Checks"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

section_heading("Data Quality Scorecard", "Detailed validation evidence persisted from the latest pipeline run.")
filters = st.multiselect(
    "Status filter",
    options=sorted(scorecard["status"].unique()),
    default=sorted(scorecard["status"].unique()),
)
filtered = scorecard[scorecard["status"].isin(filters)]
show_dataframe(
    filtered[
        [
            "layer",
            "check_name",
            "severity",
            "status",
            "expected_value",
            "actual_value",
            "failed_row_count",
            "details",
        ]
    ],
)
