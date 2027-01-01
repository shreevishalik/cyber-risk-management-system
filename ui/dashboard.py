"""Executive Dashboard (calmer dark crimson theme) built with Plotly."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    COMPANY_NAME,
    IMPACT_LABELS,
    LEVEL_ORDER,
    LIKELIHOOD_LABELS,
)
from scoring import calculate_score, get_risk_level, summarize_levels
from ui.theme import (
    CRIMSON_COLORS,
    STATUS_COLORS,
    apply_plotly_style,
    render_kpi_row,
    render_page_header,
    render_section_heading,
)

PLOTLY_CONFIG = {"displayModeBar": False}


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
    """Create a calm dark 5×5 risk matrix using positioned annotations (zero overlap)."""
    buckets = build_matrix_data(risks, use_residual=use_residual)

    x_labels = [f"{i} · {IMPACT_LABELS[i]}" for i in range(1, 6)]
    y_labels = [f"{l} · {LIKELIHOOD_LABELS[l]}" for l in range(1, 6)]

    level_to_band = {"Low": 0, "Medium": 1, "High": 2}
    z_values: list[list[int]] = []
    hover_texts: list[list[str]] = []
    annotations: list[dict[str, Any]] = []

    for likelihood in range(1, 6):
        z_row: list[int] = []
        hover_row: list[str] = []
        y_label = y_labels[likelihood - 1]
        for impact in range(1, 6):
            score = calculate_score(likelihood, impact)
            level = get_risk_level(score)
            cell_risks = buckets[(likelihood, impact)]
            count = len(cell_risks)
            x_label = x_labels[impact - 1]

            z_row.append(level_to_band[level])
            if count > 0:
                if count <= 2:
                    codes = ", ".join(r["risk_code"] for r in cell_risks)
                else:
                    codes = f"{cell_risks[0]['risk_code']} +{count - 1} more"
                annotations.append(
                    dict(
                        x=x_label,
                        y=y_label,
                        text=f"<b>{count}</b>",
                        showarrow=False,
                        yshift=12,
                        font=dict(
                            family="Space Grotesk, sans-serif",
                            size=17,
                            color=CRIMSON_COLORS[level]["hex"],
                        ),
                    )
                )
                annotations.append(
                    dict(
                        x=x_label,
                        y=y_label,
                        text=codes,
                        showarrow=False,
                        yshift=-12,
                        font=dict(
                            family="Manrope, sans-serif",
                            size=10,
                            color="#E5E0E2",
                        ),
                    )
                )
            else:
                annotations.append(
                    dict(
                        x=x_label,
                        y=y_label,
                        text=str(score),
                        showarrow=False,
                        font=dict(
                            family="Space Grotesk, sans-serif",
                            size=11,
                            color="#786F74",
                        ),
                    )
                )

            if cell_risks:
                items = "<br>".join(f"• {r['risk_code']} — {r['title']}" for r in cell_risks)
            else:
                items = "No risks in this cell"

            hover_row.append(
                f"<b>L{likelihood} ({LIKELIHOOD_LABELS[likelihood]}) × "
                f"I{impact} ({IMPACT_LABELS[impact]})</b><br>"
                f"Score: {score} · {level}<br>"
                f"Risks: {count}<br>{items}"
            )
        z_values.append(z_row)
        hover_texts.append(hover_row)

    colorscale = [
        [0.0, CRIMSON_COLORS["Low"]["cell"]],
        [0.33, CRIMSON_COLORS["Low"]["cell"]],
        [0.34, CRIMSON_COLORS["Medium"]["cell"]],
        [0.66, CRIMSON_COLORS["Medium"]["cell"]],
        [0.67, CRIMSON_COLORS["High"]["cell"]],
        [1.0, CRIMSON_COLORS["High"]["cell"]],
    ]

    fig = go.Figure(
        data=go.Heatmap(
            z=z_values,
            x=x_labels,
            y=y_labels,
            hovertext=hover_texts,
            hoverinfo="text",
            colorscale=colorscale,
            zmin=0,
            zmax=2,
            showscale=False,
            xgap=6,
            ygap=6,
        )
    )
    mode_label = "Residual Risk Matrix" if use_residual else "Inherent Risk Matrix"
    apply_plotly_style(fig, f"{mode_label} (5×5)", height=470)
    fig.update_layout(
        xaxis_title="Impact",
        yaxis_title="Likelihood",
        annotations=annotations,
        margin=dict(l=20, r=20, t=56, b=42),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, tickfont=dict(color="#D4CED2", family="Space Grotesk, sans-serif", size=11))
    fig.update_yaxes(showgrid=False, zeroline=False, tickfont=dict(color="#D4CED2", family="Space Grotesk, sans-serif", size=11))
    return fig


def _make_level_bar_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Create a calm dark bar chart showing inherent counts by risk level."""
    counts = summarize_levels(risks)
    levels = list(LEVEL_ORDER)
    values = [counts[level] for level in levels]

    fig = go.Figure(
        data=go.Bar(
            x=levels,
            y=values,
            width=0.5,
            marker=dict(
                color=[CRIMSON_COLORS[level]["hex"] for level in levels],
                line=dict(color="rgba(255,255,255,0.10)", width=1),
            ),
            text=values,
            textposition="outside",
            textfont=dict(size=12, color="#FFFFFF", family="Space Grotesk, sans-serif"),
            hovertemplate="<b>%{x}</b><br>Risks: %{y}<extra></extra>",
        )
    )
    apply_plotly_style(fig, "Risks by Severity (Inherent)", height=350)
    fig.update_layout(xaxis_title="", yaxis_title="Count", margin=dict(l=20, r=20, t=54, b=30))
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#FFFFFF", family="Space Grotesk, sans-serif"))
    fig.update_yaxes(dtick=2, rangemode="tozero", gridcolor=CRIMSON_COLORS["grid"], zeroline=False)
    return fig


def _make_category_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Create a stacked horizontal bar chart showing risks by category and severity."""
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
                marker=dict(color=CRIMSON_COLORS[level]["hex"]),
                hovertemplate="<b>%{y}</b><br>" + level + ": %{x}<extra></extra>",
            )
        )

    apply_plotly_style(fig, "Exposure by Category", height=350)
    fig.update_layout(
        barmode="stack",
        xaxis_title="Risks",
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, title=None),
        margin=dict(l=16, r=20, t=58, b=30),
    )
    fig.update_xaxes(dtick=1, rangemode="tozero", gridcolor=CRIMSON_COLORS["grid"], zeroline=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color="#D4CED2"))
    return fig


def _make_inherent_vs_residual_levels_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Compare inherent (#E11D2E) vs residual (#34D399) counts by level."""
    inherent = summarize_levels(risks, use_residual=False)
    residual = summarize_levels(risks, use_residual=True)
    levels = list(LEVEL_ORDER)

    fig = go.Figure(
        data=[
            go.Bar(
                name="Inherent",
                x=levels,
                y=[inherent[level] for level in levels],
                marker=dict(color=CRIMSON_COLORS["accent"]),
                text=[inherent[level] for level in levels],
                textposition="outside",
                textfont=dict(size=11.5, color="#FFFFFF", family="Space Grotesk, sans-serif"),
            ),
            go.Bar(
                name="Residual",
                x=levels,
                y=[residual[level] for level in levels],
                marker=dict(color=CRIMSON_COLORS["Low"]["hex"]),
                text=[residual[level] for level in levels],
                textposition="outside",
                textfont=dict(size=11.5, color="#FFFFFF", family="Space Grotesk, sans-serif"),
            ),
        ]
    )
    apply_plotly_style(fig, "Inherent vs Residual by Level", height=375)
    fig.update_layout(
        barmode="group",
        xaxis_title="",
        yaxis_title="Risks",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=58, b=30),
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(color="#FFFFFF", family="Space Grotesk, sans-serif"))
    fig.update_yaxes(dtick=2, rangemode="tozero", gridcolor=CRIMSON_COLORS["grid"], zeroline=False)
    return fig


def _make_inherent_vs_residual_scores_figure(risks: list[dict[str, Any]]) -> go.Figure:
    """Compare inherent (#FF4D5E) and residual (#34D399) scores via dumbbell chart."""
    ordered = sorted(risks, key=lambda r: (r["score"], r["risk_code"]))
    labels = [r["risk_code"] for r in ordered]
    titles = [r["title"] for r in ordered]

    fig = go.Figure()
    for r in ordered:
        fig.add_trace(
            go.Scatter(
                x=[r["residual_score"], r["score"]],
                y=[r["risk_code"], r["risk_code"]],
                mode="lines",
                line=dict(color="rgba(255,255,255,0.18)", width=2.3),
                showlegend=False,
                hoverinfo="skip",
            )
        )

    fig.add_trace(
        go.Scatter(
            name="Residual Score",
            x=[r["residual_score"] for r in ordered],
            y=labels,
            mode="markers",
            marker=dict(color=CRIMSON_COLORS["Low"]["hex"], size=9, line=dict(color="#0B0204", width=1.2)),
            customdata=titles,
            hovertemplate="<b>%{y}</b>: %{customdata}<br>Residual Score: %{x}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Inherent Score",
            x=[r["score"] for r in ordered],
            y=labels,
            mode="markers",
            marker=dict(color=CRIMSON_COLORS["High"]["hex"], size=9, line=dict(color="#0B0204", width=1.2)),
            customdata=titles,
            hovertemplate="<b>%{y}</b>: %{customdata}<br>Inherent Score: %{x}<extra></extra>",
        )
    )

    apply_plotly_style(fig, "Score Reduction per Risk", height=max(375, len(ordered) * 23 + 75))
    fig.update_layout(
        xaxis_title="Score (1–25)",
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        margin=dict(l=16, r=20, t=58, b=36),
    )
    fig.update_xaxes(range=[0, 26], dtick=5, gridcolor=CRIMSON_COLORS["grid"], zeroline=False)
    fig.update_yaxes(showgrid=False, tickfont=dict(color="#D4CED2", family="Space Grotesk, sans-serif", size=10.5))
    return fig


def _style_level_badge(value: Any) -> str:
    if value in ("High", "Medium", "Low"):
        p = CRIMSON_COLORS[value]
        return f"background-color: {p['bg']}; color: {p['hex']}; font-weight: 700;"
    return ""


def _style_status_badge(value: Any) -> str:
    if value in STATUS_COLORS:
        p = STATUS_COLORS[value]
        return f"background-color: {p['bg']}; color: {p['hex']}; font-weight: 600;"
    return ""


def render_dashboard_page(risks: list[dict[str, Any]]) -> None:
    """Render the executive dashboard."""
    render_page_header(
        title="Dashboard",
        subtitle="Calmer analytical view of risk posture computed directly from SQLite.",
        org_badge=f"{COMPANY_NAME} · Fictional Data",
        eyebrow="ANALYTICS · RISK POSTURE",
    )

    if not risks:
        st.info("No risks found in the register yet. Add a risk under **Manage Risks**.")
        return

    inherent_counts = summarize_levels(risks, use_residual=False)
    residual_counts = summarize_levels(risks, use_residual=True)
    avg_inherent = sum(r["score"] for r in risks) / len(risks)
    avg_residual = sum(r["residual_score"] for r in risks) / len(risks)
    reduction_pct = ((avg_inherent - avg_residual) / avg_inherent * 100) if avg_inherent > 0 else 0.0
    open_count = sum(1 for r in risks if r["status"] == "Open")
    in_prog_count = sum(1 for r in risks if r["status"] == "In Progress")

    render_kpi_row(
        [
            {
                "label": "Total Risks",
                "value": str(len(risks)),
                "meta": f"{open_count} open · {in_prog_count} in progress",
                "variant": "crimson",
            },
            {
                "label": "High (15–25)",
                "value": str(inherent_counts["High"]),
                "meta": f"{residual_counts['High']} residual after controls",
                "variant": "high",
            },
            {
                "label": "Medium (5–12)",
                "value": str(inherent_counts["Medium"]),
                "meta": f"{residual_counts['Medium']} residual after controls",
                "variant": "medium",
            },
            {
                "label": "Low (1–4)",
                "value": str(inherent_counts["Low"]),
                "meta": f"{residual_counts['Low']} total after controls",
                "variant": "low",
            },
            {
                "label": "Mean Reduction",
                "value": f"{reduction_pct:.0f}%",
                "meta": f"Avg {avg_inherent:.1f} → {avg_residual:.1f}",
                "variant": "crimson",
            },
        ]
    )

    head_left, head_right = st.columns([3, 2])
    with head_left:
        render_section_heading(
            "Likelihood × Impact Matrix",
            "Hover any cell to inspect assigned risks. Toggle between inherent and residual views.",
        )
    with head_right:
        matrix_mode = st.radio(
            "Matrix View",
            options=["Inherent (Before Controls)", "Residual (After Controls)"],
            horizontal=True,
            label_visibility="collapsed",
        )
    st.plotly_chart(
        _make_heatmap_figure(risks, use_residual=matrix_mode.startswith("Residual")),
        width="stretch",
        config=PLOTLY_CONFIG,
    )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    render_section_heading(
        "Risk Distribution",
        "Breakdown of identified inherent risks across severity bands and security categories.",
    )
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(_make_level_bar_figure(risks), width="stretch", config=PLOTLY_CONFIG)
    with c2:
        st.plotly_chart(_make_category_figure(risks), width="stretch", config=PLOTLY_CONFIG)

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    render_section_heading(
        "Control Effectiveness",
        "Comparison of exposure before (inherent) and after (residual) planned controls.",
    )
    comp1, comp2 = st.columns([1, 1.15])
    with comp1:
        st.plotly_chart(
            _make_inherent_vs_residual_levels_figure(risks),
            width="stretch",
            config=PLOTLY_CONFIG,
        )
    with comp2:
        st.plotly_chart(
            _make_inherent_vs_residual_scores_figure(risks),
            width="stretch",
            config=PLOTLY_CONFIG,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    render_section_heading(
        "Top 5 Priority Risks",
        "Highest-scoring inherent risks requiring immediate attention and tracking.",
    )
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
            "score": "Inherent",
            "level": "Level",
            "residual_score": "Residual",
            "residual_level": "Res. Level",
            "treatment": "Treatment",
            "owner": "Owner",
            "status": "Status",
        }
    )
    styled_top = (
        top_df.style
        .map(_style_level_badge, subset=["Level", "Res. Level"])
        .map(_style_status_badge, subset=["Status"])
    )
    st.dataframe(styled_top, width="stretch", hide_index=True)
