from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))

from utils import (
    PROJECT_ROOT,
    apply_theme,
    availability_check,
    format_int,
    kpi_grid,
    label_bars,
    load_mart,
    page_header,
    section_heading,
    show_dataframe,
    style_figure,
)


st.set_page_config(page_title="Warehouse and Lineage", layout="wide", initial_sidebar_state="collapsed")
palette = apply_theme()
availability_check()

page_header(
    "Data Warehouse & Lineage",
    "Warehouse inventory, medallion lineage, batch history, and curated data dictionary preview for reviewer-friendly traceability.",
)

table_counts = pd.read_csv(PROJECT_ROOT / "data" / "gold" / "warehouse_table_counts.csv")
batch_history = load_mart("mart_ingestion_batch_history")
mart_count = int(table_counts["table_name"].str.startswith("mart_").sum())
fact_count = int(table_counts["table_name"].str.startswith("fact_").sum())
dimension_count = int(table_counts["table_name"].str.startswith("dim_").sum())
observation_rows = int(
    table_counts.loc[table_counts["table_name"] == "fact_machine_observation", "row_count"].iloc[0]
)

kpi_grid(
    [
        ("Warehouse Tables", format_int(len(table_counts)), "DuckDB manufacturing schema"),
        ("Observation Rows", format_int(observation_rows), "Fact machine observation"),
        ("Gold Marts", format_int(mart_count), "Analytics-ready outputs"),
        ("Dimensions / Facts", f"{dimension_count} / {fact_count}", "Modeled warehouse assets"),
    ],
    columns=2,
)

section_heading("Medallion Lineage", "Full-width lineage view from raw CSV ingestion through curated Streamlit intelligence.")
lineage_steps = pd.DataFrame(
    {
        "step": [0, 1, 2, 3, 4, 5],
        "label": [
            "Raw CSV<br>10,000 rows",
            "Bronze<br>ingested",
            "Silver<br>conformed",
            "Gold Marts<br>curated",
            "DuckDB<br>warehouse",
            "Streamlit<br>dashboard",
        ],
        "color": ["#C8D5E6", "#BFD7EA", "#D3E6E0", "#E6DDC6", "#D8D3E8", "#E6D6DE"],
    }
)
lineage_fig = go.Figure()
lineage_fig.add_trace(
    go.Scatter(
        x=lineage_steps["step"],
        y=[0] * len(lineage_steps),
        mode="markers+text",
        marker={
            "size": 54,
            "symbol": "square",
            "color": lineage_steps["color"],
            "line": {"color": palette["text"], "width": 1.1},
        },
        text=lineage_steps["label"],
        textposition="bottom center",
        textfont={"color": palette["text"], "size": 13},
        hoverinfo="skip",
    )
)
for source_step in range(5):
    lineage_fig.add_annotation(
        x=source_step + 0.82,
        y=0,
        ax=source_step + 0.18,
        ay=0,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=3,
        arrowsize=1.2,
        arrowwidth=2,
        arrowcolor=palette["accent"],
    )
lineage_fig.update_layout(title="Warehouse Lineage Flow", margin={"l": 24, "r": 24, "t": 72, "b": 72})
lineage_fig = style_figure(lineage_fig, palette, 330, show_legend=False)
lineage_fig.update_xaxes(visible=False, range=[-0.45, 5.45])
lineage_fig.update_yaxes(visible=False, range=[-0.8, 0.55])
st.plotly_chart(lineage_fig, width="stretch")

section_heading("Warehouse Table Row Counts", "All table names and row-count values are visible in light mode with explicit labels.")
row_count_chart = (
    table_counts.sort_values("row_count", ascending=True)
    .assign(row_label=lambda frame: frame["row_count"].map(format_int))
)
fig = px.bar(
    row_count_chart,
    x="row_count",
    y="table_name",
    orientation="h",
    color="schema_name",
    text="row_label",
    color_discrete_sequence=[palette["accent"], palette["teal"]],
    title="Warehouse Table Row Counts",
    labels={"row_count": "Rows", "table_name": "Warehouse Table"},
)
fig.update_xaxes(range=[0, max(row_count_chart["row_count"]) * 1.18])
st.plotly_chart(style_figure(label_bars(fig), palette, 620), width="stretch")

section_heading("Warehouse Inventory", "Schema-level inventory exported by the DuckDB loading step.")
show_dataframe(table_counts)

section_heading("Simulated Batch Ingestion History", "UDI-based batch simulation because the source dataset has no real timestamp.")
show_dataframe(
    batch_history[
        [
            "ingestion_batch_id",
            "udi_min",
            "udi_max",
            "source_rows",
            "bronze_rows",
            "batch_status",
            "reconciliation_status",
        ]
    ],
)

section_heading("Data Dictionary Preview", "Representative fields and marts for reviewer orientation.")
dictionary_preview = pd.DataFrame(
    [
        ["production_record_id", "Silver", "Unique production observation identifier from UDI."],
        ["product_quality_type", "Silver", "Product quality segment: L, M, or H."],
        ["temperature_difference_k", "Silver", "Process temperature minus air temperature."],
        ["operating_risk_band", "Silver", "Engineered operating risk classification."],
        ["mart_failure_mode_analysis", "Gold", "Failure-mode KPI mart for production intelligence."],
        ["mart_pipeline_health", "Gold", "Pipeline status, duration, DQ score, and reconciliation."],
    ],
    columns=["Asset", "Layer", "Definition"],
)
show_dataframe(dictionary_preview)
