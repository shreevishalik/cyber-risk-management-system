"""Searchable and filterable Risk Register view (calm dark crimson theme)."""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from config import (
    COMPANY_NAME,
    LEVEL_ORDER,
    NIST_CSF_FUNCTIONS,
    STATUS_OPTIONS,
    TREATMENT_OPTIONS,
)
from scoring import summarize_levels
from ui.theme import (
    CRIMSON_COLORS,
    STATUS_COLORS,
    badge_html,
    compact_html,
    render_kpi_row,
    render_page_header,
    render_section_heading,
    status_badge_html,
)

SEARCHABLE_FIELDS = (
    "risk_code",
    "title",
    "description",
    "category",
    "asset_affected",
    "threat",
    "vulnerability",
    "owner",
    "nist_function",
    "existing_controls",
    "recommended_controls",
)


def filter_risks(
    risks: list[dict[str, Any]],
    search_query: str = "",
    levels: list[str] | None = None,
    categories: list[str] | None = None,
    nist_functions: list[str] | None = None,
    statuses: list[str] | None = None,
    treatments: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Filter risk records using free-text search and dropdown selections.

    Kept free of Streamlit calls so filtering behaviour can be unit-tested.
    """
    query = search_query.strip().lower()
    level_set = set(levels or [])
    category_set = set(categories or [])
    function_set = set(nist_functions or [])
    status_set = set(statuses or [])
    treatment_set = set(treatments or [])

    filtered: list[dict[str, Any]] = []
    for risk in risks:
        if level_set and risk["level"] not in level_set:
            continue
        if category_set and risk["category"] not in category_set:
            continue
        if function_set and risk["nist_function"] not in function_set:
            continue
        if status_set and risk["status"] not in status_set:
            continue
        if treatment_set and risk["treatment"] not in treatment_set:
            continue
        if query:
            haystack = " ".join(str(risk.get(field, "")) for field in SEARCHABLE_FIELDS).lower()
            if query not in haystack:
                continue
        filtered.append(risk)
    return filtered


def _style_level_cell(value: Any) -> str:
    if value in ("High", "Medium", "Low"):
        p = CRIMSON_COLORS[value]
        return f"background-color: {p['bg']}; color: {p['hex']}; font-weight: 700;"
    return ""


def _style_status_cell(value: Any) -> str:
    if value in STATUS_COLORS:
        p = STATUS_COLORS[value]
        return f"background-color: {p['bg']}; color: {p['hex']}; font-weight: 600;"
    return ""


def render_register_page(risks: list[dict[str, Any]]) -> None:
    """Render the searchable, filterable Risk Register screen."""
    render_page_header(
        title="Risk Register",
        subtitle="Full inventory of identified risks, calculated scores, NIST CSF 2.0 mapping, and status.",
        org_badge=f"{COMPANY_NAME} · {len(risks)} Records",
        eyebrow="INVENTORY · SEARCH & FILTER",
    )

    all_categories = sorted({risk["category"] for risk in risks})

    with st.container(border=True):
        search_query = st.text_input(
            "Search register",
            placeholder="Search ID, title, asset, threat, vulnerability, control, or owner...",
            label_visibility="collapsed",
        )
        f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns(5)
        with f_col1:
            selected_levels = st.multiselect("Risk Level", list(LEVEL_ORDER), placeholder="All levels")
        with f_col2:
            selected_categories = st.multiselect("Category", all_categories, placeholder="All categories")
        with f_col3:
            selected_functions = st.multiselect("NIST CSF 2.0", list(NIST_CSF_FUNCTIONS), placeholder="All functions")
        with f_col4:
            selected_statuses = st.multiselect("Status", list(STATUS_OPTIONS), placeholder="All statuses")
        with f_col5:
            selected_treatments = st.multiselect("Treatment", list(TREATMENT_OPTIONS), placeholder="All treatments")

    filtered_risks = filter_risks(
        risks,
        search_query=search_query,
        levels=selected_levels,
        categories=selected_categories,
        nist_functions=selected_functions,
        statuses=selected_statuses,
        treatments=selected_treatments,
    )

    counts = summarize_levels(filtered_risks)
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    render_kpi_row(
        [
            {"label": "Matching Risks", "value": f"{len(filtered_risks)} / {len(risks)}", "meta": "Filtered register view", "variant": "crimson"},
            {"label": "High", "value": str(counts["High"]), "meta": "Score 15–25", "variant": "high"},
            {"label": "Medium", "value": str(counts["Medium"]), "meta": "Score 5–12", "variant": "medium"},
            {"label": "Low", "value": str(counts["Low"]), "meta": "Score 1–4", "variant": "low"},
        ]
    )

    if not filtered_risks:
        st.info("No risks match your current search and filter selections. Clear a filter to view records.")
        return

    df = pd.DataFrame(filtered_risks)
    display_columns = [
        "risk_code",
        "title",
        "category",
        "asset_affected",
        "nist_function",
        "likelihood",
        "impact",
        "score",
        "level",
        "treatment",
        "owner",
        "status",
        "review_date",
        "residual_likelihood",
        "residual_impact",
        "residual_score",
        "residual_level",
    ]
    column_labels = {
        "risk_code": "ID",
        "title": "Title",
        "category": "Category",
        "asset_affected": "Asset Affected",
        "nist_function": "NIST CSF 2.0",
        "likelihood": "L",
        "impact": "I",
        "score": "Score",
        "level": "Level",
        "treatment": "Treatment",
        "owner": "Owner",
        "status": "Status",
        "review_date": "Review Date",
        "residual_likelihood": "Res. L",
        "residual_impact": "Res. I",
        "residual_score": "Res. Score",
        "residual_level": "Res. Level",
    }

    table_df = df[display_columns].rename(columns=column_labels)
    styled_df = (
        table_df.style
        .map(_style_level_cell, subset=["Level", "Res. Level"])
        .map(_style_status_cell, subset=["Status"])
    )
    st.dataframe(styled_df, width="stretch", hide_index=True)

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    render_section_heading(
        "Risk Inspector",
        "Select any record below to review full context, threat analysis, and control plan.",
    )
    risk_options = {
        f"{risk['risk_code']} — {risk['title']} ({risk['level']}, {risk['score']})": risk
        for risk in filtered_risks
    }
    selected_label = st.selectbox("Select risk", list(risk_options.keys()), label_visibility="collapsed")
    detail = risk_options[selected_label]

    with st.container(border=True):
        top_left, top_right = st.columns([3.0, 1.5])
        with top_left:
            st.markdown(
                compact_html(
                    f"""
                    <div style="font-family:Space Grotesk,sans-serif;font-size:0.75rem;font-weight:700;color:#FF4D5E;letter-spacing:0.08em;">
                        {html.escape(detail['risk_code'])}
                    </div>
                    <div style="font-family:Space Grotesk,sans-serif;font-size:1.22rem;font-weight:700;color:#FFFFFF;margin:0.18rem 0 0.45rem 0;">
                        {html.escape(detail['title'])}
                    </div>
                    <div style="font-size:0.9rem;color:#C8C2C7;line-height:1.55;">
                        {html.escape(detail['description'])}
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
        with top_right:
            inh_badge = badge_html(detail["level"], f"{detail['score']} · {detail['level']}")
            res_badge = badge_html(detail["residual_level"], f"{detail['residual_score']} · {detail['residual_level']}")
            sts_badge = status_badge_html(detail["status"])
            st.markdown(
                compact_html(
                    f"""
                    <div style="text-align:right;">
                        <div class="nr-meta-key">Inherent Risk</div>
                        <div style="margin-bottom:0.55rem;">{inh_badge}</div>
                        <div class="nr-meta-key">Residual Risk</div>
                        <div style="margin-bottom:0.55rem;">{res_badge}</div>
                        <div class="nr-meta-key">Status</div>
                        <div>{sts_badge}</div>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )

        st.markdown(
            compact_html(
                f"""
                <div class="nr-detail-meta">
                    <div><div class="nr-meta-key">Category</div><div class="nr-meta-val">{html.escape(detail['category'])}</div></div>
                    <div><div class="nr-meta-key">NIST CSF 2.0 Function</div><div class="nr-meta-val">{html.escape(detail['nist_function'])}</div></div>
                    <div><div class="nr-meta-key">Owner</div><div class="nr-meta-val">{html.escape(detail['owner'])}</div></div>
                    <div><div class="nr-meta-key">Asset Affected</div><div class="nr-meta-val">{html.escape(detail['asset_affected'])}</div></div>
                    <div><div class="nr-meta-key">Treatment</div><div class="nr-meta-val">{html.escape(detail['treatment'])}</div></div>
                    <div><div class="nr-meta-key">Review Date</div><div class="nr-meta-val">{html.escape(detail['review_date'])}</div></div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        c1.markdown(f"<div class='nr-meta-key'>Threat</div><div style='font-size:0.88rem;color:#C8C2C7;line-height:1.5;'>{html.escape(detail['threat'])}</div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='nr-meta-key'>Vulnerability</div><div style='font-size:0.88rem;color:#C8C2C7;line-height:1.5;'>{html.escape(detail['vulnerability'])}</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        k1, k2 = st.columns(2)
        k1.markdown(f"<div class='nr-meta-key'>Existing Controls</div><div style='font-size:0.88rem;color:#C8C2C7;line-height:1.5;'>{html.escape(detail['existing_controls'])}</div>", unsafe_allow_html=True)
        k2.markdown(f"<div class='nr-meta-key'>Recommended Controls</div><div style='font-size:0.88rem;color:#C8C2C7;line-height:1.5;'>{html.escape(detail['recommended_controls'])}</div>", unsafe_allow_html=True)
