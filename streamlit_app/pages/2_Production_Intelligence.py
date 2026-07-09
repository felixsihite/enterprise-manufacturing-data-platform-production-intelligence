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


st.set_page_config(page_title="Production Intelligence", layout="wide", initial_sidebar_state="collapsed")
palette = apply_theme()
availability_check()

page_header(
    "Manufacturing Production Intelligence",
    "Business-facing manufacturing KPIs by product type, operating risk band, sensor conditions, and failure behavior.",
)

overview = load_mart("mart_production_overview").iloc[0]
product_type = load_mart("mart_product_type_performance")
sensor_summary = load_mart("mart_sensor_condition_summary")
risk_profile = load_mart("mart_operating_risk_profile")

kpi_grid(
    [
        ("Machine Observations", format_int(overview["total_machine_observations"]), "Curated silver rows"),
        ("Failure Count", format_int(overview["machine_failure_count"]), "Machine failure target"),
        ("Failure Rate", format_pct(overview["machine_failure_rate_pct"]), "Portfolio-wide"),
        ("Unique Products", format_int(overview["unique_products"]), "Product IDs"),
    ],
    columns=2,
)

section_heading("Product Type Performance", "Labels expose exact volume and failure-rate values directly on the charts.")
left, right = st.columns([1, 1])
with left:
    product_type_chart = product_type.assign(observation_label=product_type["observations"].map(format_int))
    fig = px.bar(
        product_type_chart,
        x="product_quality_type",
        y="observations",
        color="product_quality_type",
        text="observation_label",
        color_discrete_map={"L": palette["accent"], "M": palette["teal"], "H": palette["amber"]},
        title="Product Type Distribution",
        labels={"product_quality_type": "Product Type", "observations": "Observations"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

with right:
    product_type_rate = product_type.assign(
        failure_rate_label=product_type["machine_failure_rate_pct"].map(format_pct)
    )
    fig = px.bar(
        product_type_rate,
        x="product_quality_type",
        y="machine_failure_rate_pct",
        color="product_quality_type",
        text="failure_rate_label",
        color_discrete_map={"L": palette["accent"], "M": palette["teal"], "H": palette["amber"]},
        title="Failure Rate by Product Type",
        labels={"product_quality_type": "Product Type", "machine_failure_rate_pct": "Failure Rate (%)"},
    )
    st.plotly_chart(style_figure(label_bars(fig), palette, 410), width="stretch")

section_heading("Operating Condition Analysis", "Risk bands summarize engineered sensor patterns for production intelligence.")
left2, right2 = st.columns([1, 1])
with left2:
    sensor_chart = sensor_summary.assign(observation_label=sensor_summary["observations"].map(format_int))
    fig = px.bar(
        sensor_chart,
        x="operating_risk_band",
        y="observations",
        color="machine_failure_rate_pct",
        text="observation_label",
        color_continuous_scale=["#2E7D32", "#B7791F", "#C62828"],
        title="Operating Risk Band Volume",
        labels={"operating_risk_band": "Risk Band", "observations": "Observations"},
    )
    fig.update_xaxes(tickangle=-15)
    st.plotly_chart(style_figure(label_bars(fig), palette, 430), width="stretch")

with right2:
    risk_chart = risk_profile.assign(
        failure_rate_label=risk_profile["machine_failure_rate_pct"].map(format_pct),
        observation_label=risk_profile["observations"].map(format_int),
    )
    fig = px.scatter(
        risk_chart,
        x="avg_operating_risk_score",
        y="machine_failure_rate_pct",
        size="observations",
        color="product_quality_type",
        text="failure_rate_label",
        color_discrete_map={"L": palette["accent"], "M": palette["teal"], "H": palette["amber"]},
        title="Risk Score vs Failure Rate",
        labels={
            "avg_operating_risk_score": "Avg Risk Score",
            "machine_failure_rate_pct": "Failure Rate (%)",
        },
    )
    fig.update_traces(textposition="top center")
    st.plotly_chart(style_figure(fig, palette, 430), width="stretch")

section_heading("Product Type Performance Mart", "Curated gold output consumed by the dashboard and warehouse.")
show_dataframe(product_type)
