"""Interactive Plotly Dashboard for the Cybersecurity Risk Register."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    IMPACT_LABELS,
    LEVEL_BG_COLORS,
    LEVEL_COLORS,
    LEVEL_ORDER,
    LIKELIHOOD_LABELS,
)
from scoring import calculate_score, get_risk_level, summarize_levels


def build_matrix_data(
    risks: list[dict[str, Any]],
    use_residual: bool = False,
) -> dict[tuple[int, int], list[dict[str, Any]]]:
    """Group risks into (likelihood, impact) buckets for a 5×5 risk matrix."""
    l_key = "residual_likelihood" if use_residual else "likelihood"
    i_key = "residual_impact" if use_residual else "impact"

    buckets: dict[tuple[int, int], list[dict[str, Any]]] = {
        (likelihood, impact): []
        for likelihood in range(1, 6)
        for impact in range(1, 6)
    }
    for risk in risks:
        buckets[(risk[l_key], risk[i_key])].append(risk)
    return buckets


def get_top_risks(risks: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    """Return the top N highest-scoring inherent risks (ties broken by risk_code)."""
    sorted_risks = sorted(risks, key=lambda r: (-r["score"], r["risk_code"]))
    return sorted_risks[:limit]


def _make_heatmap_figure(risks: list[dict[str, Any]], use_residual: bool = False) -> go.Figure:
    """Create a 5×5 Plotly risk matrix coloured by Low / Medium / High bands."""
    buckets = build_matrix_data(risks, use_residual=use_residual)

    # Colour band codes: 0 = Low (1-4), 1 = Medium (5-12), 2 = High (15-25)
    level_to_band = {"Low": 0, "Medium": 1, "High": 2}
    z_values: list[list[int]] = []
    text_labels: list[list[str]] = []
    hover_texts: list[list[str]] = []

    for likelihood in range(1, 6):
        z_row: list[int] = []
        text_row: list[str] = []
        hover_row: list[str] = []
        for impact in range(1, 6):
            score = calculate_score(likelihood, impact)
            level = get_risk_level(score)
            cell_risks = buckets[(likelihood, impact)]
            count = len(cell_risks)

            z_row.append(level_to_band[level])
            if count > 0:
                text_row.append(f"<b>{count} risk{'s' if count != 1 else ''}</b><br>Score: {score}")
            else:
                text_row.append(f"<span style='color:#666;'>Score: {score}</span>")

            if cell_risks:
                items = "<br>".join(f"• {r['risk_code']}: {r['title']}" for r in cell_risks)
            else:
                items = "No risks in this cell"

            hover_row.append(
                f"<b>Likelihood {likelihood} ({LIKELIHOOD_LABELS[likelihood]}) × "
                f"Impact {impact} ({IMPACT_LABELS[impact]})</b><br>"
                f"Score: {score} ({level})<br>"
                f"Count: {count}<br>{items}"
            )
        z_values.append(z_row)
        text_labels.append(text_row)
        hover_texts.append(hover_row)

    colorscale = [
        [0.0, LEVEL_BG_COLORS["Low"]],
        [0.33, LEVEL_BG_COLORS["Low"]],
        [0.34, LEVEL_BG_COLORS["Medium"]],
        [0.66, LEVEL_BG_COLORS["Medium"]],
        [0.67, LEVEL_BG_COLORS["High"]],
        [1.0, LEVEL_BG_COLORS["High"]],
    ]

    fig = go.Figure(
        data=go.Heatmap(
            z=z_values,
            x=[f"{i} — {IMPACT_LABELS[i]}" for i in range(1, 6)],
            y=[f"{l} — {LIKELIHOOD_LABELS[l]}" for l in range(1, 6)],
            text=text_labels,
            texttemplate="%{text}",
            textfont={"size": 12, "color": "#1F2933"},
            hovertext=hover_texts,
            hoverinfo="text",
            colorscale=colorscale,
            zmin=0,
            zmax=2,
            showscale=False,
            xgap=4,
            ygap=4,
        )
    )
    mode_label = "Residual" if use_residual else "Inherent"
    fig.update_layout(
        title=f"5×5 {mode_label} Risk Matrix",
        xaxis_title="Impact",
        yaxis_title="Likelihood",
        height=440,
        margin=dict(l=20, r=20, t=50, b=30),
        plot_bgcolor="white",
    )
    return fig


def _make_level_bar_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Create a horizontal or vertical bar chart showing counts by inherent risk level."""
    counts = summarize_levels(risks)
    levels = list(LEVEL_ORDER)
    values = [counts[level] for level in levels]

    fig = go.Figure(
        data=go.Bar(
            x=levels,
            y=values,
            marker_color=[LEVEL_COLORS[level] for level in levels],
            text=values,
            textposition="outside",
        )
    )
    fig.update_layout(
        title="Distribution by Risk Level (Inherent)",
        xaxis_title="Risk Level",
        yaxis_title="Number of Risks",
        yaxis=dict(dtick=1, rangemode="tozero"),
        height=360,
        margin=dict(l=20, r=20, t=50, b=30),
    )
    return fig


def _make_category_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Create a stacked horizontal bar chart showing risks by category and level."""
    df = pd.DataFrame(risks)
    pivot = (
        df.pivot_table(
            index="category",
            columns="level",
            values="risk_code",
            aggfunc="count",
            fill_value=0,
        )
        .reindex(columns=list(LEVEL_ORDER), fill_value=0)
    )
    pivot["total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("total", ascending=True)

    fig = go.Figure()
    for level in LEVEL_ORDER:
        fig.add_trace(
            go.Bar(
                name=level,
                y=pivot.index.tolist(),
                x=pivot[level].tolist(),
                orientation="h",
                marker_color=LEVEL_COLORS[level],
            )
        )

    fig.update_layout(
        title="Distribution by Category & Level",
        barmode="stack",
        xaxis_title="Number of Risks",
        xaxis=dict(dtick=1, rangemode="tozero"),
        yaxis_title="",
        legend_title="Level",
        height=360,
        margin=dict(l=20, r=20, t=50, b=30),
    )
    return fig


def _make_inherent_vs_residual_levels_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Compare risk counts per level before and after recommended controls."""
    inherent = summarize_levels(risks, use_residual=False)
    residual = summarize_levels(risks, use_residual=True)
    levels = list(LEVEL_ORDER)

    fig = go.Figure(
        data=[
            go.Bar(
                name="Inherent (Before Controls)",
                x=levels,
                y=[inherent[level] for level in levels],
                marker_color="#B71C1C",
                text=[inherent[level] for level in levels],
                textposition="outside",
            ),
            go.Bar(
                name="Residual (After Controls)",
                x=levels,
                y=[residual[level] for level in levels],
                marker_color="#1E88E5",
                text=[residual[level] for level in levels],
                textposition="outside",
            ),
        ]
    )
    fig.update_layout(
        title="Inherent vs Residual Counts by Level",
        barmode="group",
        xaxis_title="Risk Level",
        yaxis_title="Number of Risks",
        yaxis=dict(dtick=1, rangemode="tozero"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=380,
        margin=dict(l=20, r=20, t=70, b=30),
    )
    return fig


def _make_inherent_vs_residual_scores_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Compare inherent and residual scores for each risk sorted by inherent score."""
    ordered = sorted(risks, key=lambda r: (r["score"], r["risk_code"]))
    labels = [r["risk_code"] for r in ordered]
    titles = [r["title"] for r in ordered]

    fig = go.Figure(
        data=[
            go.Bar(
                name="Inherent Score",
                y=labels,
                x=[r["score"] for r in ordered],
                orientation="h",
                marker_color="#E53935",
                customdata=titles,
                hovertemplate="<b>%{y}</b>: %{customdata}<br>Inherent Score: %{x}<extra></extra>",
            ),
            go.Bar(
                name="Residual Score",
                y=labels,
                x=[r["residual_score"] for r in ordered],
                orientation="h",
                marker_color="#43A047",
                customdata=titles,
                hovertemplate="<b>%{y}</b>: %{customdata}<br>Residual Score: %{x}<extra></extra>",
            ),
        ]
    )
    fig.update_layout(
        title="Inherent vs Residual Score per Risk",
        barmode="group",
        xaxis_title="Risk Score (1–25)",
        xaxis=dict(range=[0, 26], dtick=5),
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=max(380, len(ordered) * 24 + 80),
        margin=dict(l=20, r=20, t=70, b=30),
    )
    return fig


def _style_level_badge(value: Any) -> str:
    if value in LEVEL_BG_COLORS:
        return (
            f"background-color: {LEVEL_BG_COLORS[value]}; "
            f"color: {LEVEL_COLORS[value]}; font-weight: 600;"
        )
    return ""


def render_dashboard_page(risks: list[dict[str, Any]]) -> None:
    """Render the executive risk dashboard."""
    st.header("Executive Dashboard")
    st.caption(
        "Live overview calculated automatically from your SQLite risk register. "
        "Add, edit, or delete risks to see every chart update instantly."
    )

    if not risks:
        st.info("No risks found in the register yet. Add a risk under **Add / Edit / Delete**.")
        return

    inherent_counts = summarize_levels(risks, use_residual=False)
    residual_counts = summarize_levels(risks, use_residual=True)

    avg_inherent = sum(r["score"] for r in risks) / len(risks)
    avg_residual = sum(r["residual_score"] for r in risks) / len(risks)
    reduction_pct = ((avg_inherent - avg_residual) / avg_inherent * 100) if avg_inherent > 0 else 0.0

    # Row 1: KPI summary metrics
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Risks", len(risks))
    k2.metric(
        "High (15–25)",
        inherent_counts["High"],
        delta=f"{residual_counts['High'] - inherent_counts['High']} residual",
        delta_color="inverse",
    )
    k3.metric(
        "Medium (5–12)",
        inherent_counts["Medium"],
        delta=f"{residual_counts['Medium'] - inherent_counts['Medium']} residual",
        delta_color="off",
    )
    k4.metric(
        "Low (1–4)",
        inherent_counts["Low"],
        delta=f"{residual_counts['Low'] - inherent_counts['Low']} residual",
        delta_color="normal",
    )
    k5.metric(
        "Avg. Score Reduction",
        f"{reduction_pct:.0f}%",
        delta=f"{avg_inherent:.1f} → {avg_residual:.1f}",
        delta_color="normal",
    )

    st.divider()

    # Row 2: 5×5 Risk Matrix Heatmap (toggle Inherent / Residual)
    matrix_mode = st.radio(
        "Matrix View",
        options=["Inherent Risk (Before Controls)", "Residual Risk (After Controls)"],
        horizontal=True,
    )
    use_residual_matrix = matrix_mode.startswith("Residual")
    st.plotly_chart(
        _make_heatmap_figure(risks, use_residual=use_residual_matrix),
        width="stretch",
    )

    st.divider()

    # Row 3: Distribution by Level & Category
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(_make_level_bar_figure(risks), width="stretch")
    with c2:
        st.plotly_chart(_make_category_figure(risks), width="stretch")

    st.divider()

    # Row 4: Inherent vs Residual Comparison
    st.subheader("Inherent vs Residual Risk Comparison")
    comp1, comp2 = st.columns(2)
    with comp1:
        st.plotly_chart(_make_inherent_vs_residual_levels_figure(risks), width="stretch")
    with comp2:
        st.plotly_chart(_make_inherent_vs_residual_scores_figure(risks), width="stretch")

    st.divider()

    # Row 5: Top 5 Risks
    st.subheader("Top 5 Highest Risks")
    top_risks = get_top_risks(risks, limit=5)
    top_df = pd.DataFrame(top_risks)[
        [
            "risk_code",
            "title",
            "nist_function",
            "score",
            "level",
            "residual_score",
            "residual_level",
            "treatment",
            "owner",
            "status",
        ]
    ].rename(
        columns={
            "risk_code": "ID",
            "title": "Risk Title",
            "nist_function": "NIST CSF 2.0",
            "score": "Inherent Score",
            "level": "Level",
            "residual_score": "Residual Score",
            "residual_level": "Residual Level",
            "treatment": "Treatment",
            "owner": "Owner",
            "status": "Status",
        }
    )
    styled_top = top_df.style.map(_style_level_badge, subset=["Level", "Residual Level"])
    st.dataframe(styled_top, width="stretch", hide_index=True)

