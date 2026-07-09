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


st.set_page_config(page_title="Failure Mode Intelligence", layout="wide", initial_sidebar_state="collapsed")
palette = apply_theme()
availability_check()

page_header(
    "Failure Mode Intelligence",
    "Failure-mode distribution, rate, and operating-risk context for predictive maintenance analytics readiness.",
)

failure_modes = load_mart("mart_failure_mode_analysis")
risk_profile = load_mart("mart_operating_risk_profile")
overview = load_mart("mart_production_overview").iloc[0]

top_mode = failure_modes.iloc[0]

kpi_grid(
    [
        ("Failure Mode Flags", format_int(overview["total_failure_mode_flags"]), "All mode indicators"),
        ("Top Failure Mode", str(top_mode["failure_mode_code"]), str(top_mode["failure_mode_name"])),
        ("Top Mode Count", format_int(top_mode["failure_mode_count"]), "Highest frequency"),
        ("Advisory Records", format_int(overview["advisory_record_count"]), "Consistency audit"),
    ],
    columns=2,
)

section_heading("Failure Mode Distribution", "Bars include explicit count and rate labels for fast interpretation.")
left, right = st.columns([1, 1])
with left:
    mode_count_chart = failure_modes.assign(count_label=failure_modes["failure_mode_count"].map(format_int))
    fig = px.bar(
        mode_count_chart,
        x="failure_mode_code",
        y="failure_mode_count",
        color="failure_mode_code",
        text="count_label",
        color_discrete_sequence=[
            palette["red"],
            palette["amber"],
            palette["accent"],
            palette["teal"],
            palette["gray"],
        ],
        title="Failure Mode Count",
        labels={"failure_mode_code": "Failure Mode", "failure_mode_count": "Count"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

with right:
    mode_rate_chart = failure_modes.assign(rate_label=failure_modes["failure_mode_rate_pct"].map(format_pct))
    fig = px.bar(
        mode_rate_chart,
        x="failure_mode_code",
        y="failure_mode_rate_pct",
        color="failure_mode_code",
        text="rate_label",
        color_discrete_sequence=[
            palette["red"],
            palette["amber"],
            palette["accent"],
            palette["teal"],
            palette["gray"],
        ],
        title="Failure Mode Rate",
        labels={"failure_mode_code": "Failure Mode", "failure_mode_rate_pct": "Rate (%)"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

section_heading("Risk Band Context", "Failure-mode flags are grouped by product type and engineered operating-risk band.")
risk_chart = risk_profile.assign(flag_label=risk_profile["failure_mode_flag_count"].map(format_int))
fig = px.bar(
    risk_chart,
    x="operating_risk_band",
    y="failure_mode_flag_count",
    color="product_quality_type",
    text="flag_label",
    barmode="group",
    color_discrete_map={"L": palette["accent"], "M": palette["teal"], "H": palette["amber"]},
    title="Failure Mode Flags by Product Type and Risk Band",
    labels={"operating_risk_band": "Risk Band", "failure_mode_flag_count": "Failure Mode Flags"},
)
fig.update_xaxes(tickangle=-15)
st.plotly_chart(style_figure(label_bars(fig), palette, 450), width="stretch")

section_heading("Failure Mode Analysis Mart", "Curated gold table for downstream predictive maintenance analytics.")
show_dataframe(failure_modes)
