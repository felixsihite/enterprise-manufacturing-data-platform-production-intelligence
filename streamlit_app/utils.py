from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

GOLD_DIR = PROJECT_ROOT / "data" / "gold"
SILVER_PATH = PROJECT_ROOT / "data" / "silver" / "ai4i2020_silver.csv"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
THEME_CSS_PATH = PROJECT_ROOT / "streamlit_app" / "assets" / "theme.css"

LIGHT_PALETTE = {
    "background": "#D6E4F0",
    "surface": "#F7FAFC",
    "secondary_surface": "#E2E2E2",
    "text": "#172033",
    "muted": "#52616B",
    "navy": "#0B1F33",
    "accent": "#2563EB",
    "teal": "#1F7A8C",
    "green": "#2E7D32",
    "amber": "#B7791F",
    "red": "#C62828",
    "gray": "#64748B",
}

DARK_PALETTE = {
    "background": "#0B1F33",
    "surface": "#132F4C",
    "secondary_surface": "#1E4266",
    "text": "#F8FAFC",
    "muted": "#CBD5E1",
    "navy": "#0B1F33",
    "accent": "#38BDF8",
    "teal": "#2DD4BF",
    "green": "#22C55E",
    "amber": "#F59E0B",
    "red": "#EF4444",
    "gray": "#94A3B8",
}


def format_int(value: float | int) -> str:
    return f"{int(round(float(value))):,}"


def format_pct(value: float | int, decimals: int = 2) -> str:
    return f"{float(value):.{decimals}f}%"


def format_seconds(value: float | int) -> str:
    return f"{float(value):.2f}s"


def apply_theme() -> dict[str, str]:
    base_css = THEME_CSS_PATH.read_text(encoding="utf-8")
    dark_mode = st.sidebar.toggle("Dark mode", value=False)
    palette = DARK_PALETTE if dark_mode else LIGHT_PALETTE
    variable_css = f"""
    :root {{
      --app-bg: {palette["background"]};
      --surface: {palette["surface"]};
      --surface-2: {palette["secondary_surface"]};
      --text: {palette["text"]};
      --text-muted: {palette["muted"]};
      --navy: {palette["navy"]};
      --accent: {palette["accent"]};
      --teal: {palette["teal"]};
      --green: {palette["green"]};
      --amber: {palette["amber"]};
      --red: {palette["red"]};
      --gray: {palette["gray"]};
      --border: rgba(148, 163, 184, 0.28);
    }}
    """
    st.markdown(f"<style>{base_css}\n{variable_css}</style>", unsafe_allow_html=True)
    return palette


def page_header(title: str, subtitle: str | None = None) -> None:
    subtitle_html = f"<p class='page-subtitle'>{html.escape(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f"""
        <header class="page-header">
          <h1>{html.escape(title)}</h1>
          {subtitle_html}
        </header>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_mart(mart_name: str) -> pd.DataFrame:
    return pd.read_csv(GOLD_DIR / f"{mart_name}.csv")


@st.cache_data(show_spinner=False)
def load_silver() -> pd.DataFrame:
    return pd.read_csv(SILVER_PATH)


@st.cache_data(show_spinner=False)
def load_latest_summary() -> dict[str, Any]:
    path = REPORT_DIR / "latest_pipeline_run.json"
    return json.loads(path.read_text(encoding="utf-8"))


def kpi_card(label: str, value: str, footnote: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-card">
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-footnote">{footnote}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_grid(cards: list[tuple[str, str, str]], columns: int = 4) -> None:
    for offset in range(0, len(cards), columns):
        cols = st.columns(columns)
        for index, card in enumerate(cards[offset : offset + columns]):
            with cols[index]:
                kpi_card(*card)


def status_pill(status: str) -> None:
    normalized = status.lower()
    css_class = "status-success" if normalized == "success" else "status-failed"
    st.markdown(
        f'<span class="status-pill {css_class}">{status}</span>',
        unsafe_allow_html=True,
    )


def section_heading(title: str, caption: str | None = None) -> None:
    caption_html = f"<div class='section-caption'>{html.escape(caption)}</div>" if caption else ""
    st.markdown(
        f"""
        <div class="section-heading">
          <div class="section-title">{html.escape(title)}</div>
          {caption_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(
    fig: go.Figure,
    palette: dict[str, str],
    height: int = 380,
    *,
    show_legend: bool = True,
) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor=palette["surface"],
        plot_bgcolor=palette["surface"],
        font={"color": palette["text"], "family": "Inter, Segoe UI, Arial, sans-serif"},
        title={"font": {"color": palette["text"], "size": 18}, "x": 0.02, "xanchor": "left"},
        margin={"l": 72, "r": 52, "t": 72, "b": 58},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": palette["text"], "size": 12},
        },
        showlegend=show_legend,
        hoverlabel={
            "bgcolor": palette["surface"],
            "bordercolor": palette["accent"],
            "font": {"color": palette["text"]},
        },
        uniformtext={"mode": "hide", "minsize": 10},
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(100,116,139,0.20)",
        zeroline=False,
        color=palette["text"],
        title_font={"color": palette["text"], "size": 13},
        tickfont={"color": palette["text"], "size": 12},
    )
    fig.update_yaxes(
        gridcolor="rgba(100,116,139,0.18)",
        zeroline=False,
        color=palette["text"],
        title_font={"color": palette["text"], "size": 13},
        tickfont={"color": palette["text"], "size": 12},
    )
    fig.update_traces(
        marker_line_color="rgba(11,31,51,0.22)",
        marker_line_width=0.8,
        textfont={"color": palette["text"], "size": 12},
        cliponaxis=False,
        selector={"type": "bar"},
    )
    fig.update_traces(
        textfont={"color": palette["text"], "size": 12},
        cliponaxis=False,
        selector={"type": "scatter"},
    )
    return fig


def label_bars(
    fig: go.Figure,
    *,
    texttemplate: str = "%{text}",
    position: str = "outside",
) -> go.Figure:
    fig.update_traces(texttemplate=texttemplate, textposition=position, insidetextanchor="middle")
    return fig


def show_dataframe(frame: pd.DataFrame, *, height: int | str | None = "content") -> None:
    dataframe_options: dict[str, Any] = {
        "hide_index": True,
        "width": "stretch",
    }
    if height is not None:
        dataframe_options["height"] = height
    st.dataframe(frame, **dataframe_options)


@st.cache_resource(show_spinner=False)
def _build_dashboard_outputs() -> dict[str, Any]:
    from src.pipeline import run_pipeline

    return run_pipeline()


def availability_check() -> None:
    required = [
        GOLD_DIR / "mart_pipeline_health.csv",
        GOLD_DIR / "mart_production_overview.csv",
        GOLD_DIR / "mart_data_quality_scorecard.csv",
        SILVER_PATH,
    ]
    missing = [path.name for path in required if not path.exists()]
    if missing:
        with st.spinner("Preparing governed manufacturing data outputs..."):
            try:
                _build_dashboard_outputs()
                load_mart.clear()
                load_silver.clear()
                load_latest_summary.clear()
            except Exception as exc:
                st.error(
                    "Pipeline outputs are not available and automatic preparation failed. "
                    "Run `python -m src.pipeline` from the project root."
                )
                st.caption(str(exc))
                st.stop()

    missing_after_bootstrap = [path.name for path in required if not path.exists()]
    if missing_after_bootstrap:
        st.error(
            "Pipeline outputs are not available after preparation: "
            + ", ".join(missing_after_bootstrap)
        )
        st.stop()
