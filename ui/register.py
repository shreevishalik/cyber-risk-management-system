"""Searchable and filterable Risk Register view."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from config import (
    LEVEL_BG_COLORS,
    LEVEL_COLORS,
    LEVEL_ORDER,
    NIST_CSF_FUNCTIONS,
    STATUS_OPTIONS,
    TREATMENT_OPTIONS,
)
from scoring import summarize_levels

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
    if value in LEVEL_BG_COLORS:
        bg = LEVEL_BG_COLORS[value]
        fg = LEVEL_COLORS[value]
        return f"background-color: {bg}; color: {fg}; font-weight: 600;"
    return ""


def render_register_page(risks: list[dict[str, Any]]) -> None:
    """Render the searchable, filterable Risk Register screen."""
    st.header("Risk Register")
    st.caption(
        "Search across titles, assets, threats, vulnerabilities, controls, and owners, "
        "then combine filters to narrow down priorities."
    )

    all_categories = sorted({risk["category"] for risk in risks})

    search_query = st.text_input(
        "Search risks",
        placeholder="e.g. password, cloud, RSK-003, IT Manager, ransomware...",
    )

    f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns(5)
    with f_col1:
        selected_levels = st.multiselect("Risk Level", list(LEVEL_ORDER))
    with f_col2:
        selected_categories = st.multiselect("Category", all_categories)
    with f_col3:
        selected_functions = st.multiselect("NIST CSF 2.0", list(NIST_CSF_FUNCTIONS))
    with f_col4:
        selected_statuses = st.multiselect("Status", list(STATUS_OPTIONS))
    with f_col5:
        selected_treatments = st.multiselect("Treatment", list(TREATMENT_OPTIONS))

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
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    m_col1.metric("Showing Risks", f"{len(filtered_risks)} / {len(risks)}")
    m_col2.metric("High (15–25)", counts["High"])
    m_col3.metric("Medium (5–12)", counts["Medium"])
    m_col4.metric("Low (1–4)", counts["Low"])

    if not filtered_risks:
        st.info("No risks match your current search and filter selections. Clear one or more filters to view records.")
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
    styled_df = table_df.style.map(_style_level_cell, subset=["Level", "Res. Level"])
    st.dataframe(styled_df, width="stretch", hide_index=True)

    st.subheader("Inspect Risk Details")
    risk_options = {
        f"{risk['risk_code']} — {risk['title']} ({risk['level']}, {risk['score']})": risk
        for risk in filtered_risks
    }
    selected_label = st.selectbox("Select a risk to view full details", list(risk_options.keys()))
    detail = risk_options[selected_label]

    with st.container(border=True):
        top_left, top_right = st.columns([3, 1])
        with top_left:
            st.markdown(f"### {detail['risk_code']}: {detail['title']}")
            st.write(detail["description"])
        with top_right:
            st.metric("Inherent Score", f"{detail['score']} ({detail['level']})")
            st.metric("Residual Score", f"{detail['residual_score']} ({detail['residual_level']})")

        d1, d2, d3 = st.columns(3)
        d1.markdown(f"**Category:** {detail['category']}")
        d1.markdown(f"**Asset Affected:** {detail['asset_affected']}")
        d2.markdown(f"**NIST CSF 2.0 Function:** {detail['nist_function']}")
        d2.markdown(f"**Treatment:** {detail['treatment']}")
        d3.markdown(f"**Owner:** {detail['owner']}")
        d3.markdown(f"**Status:** {detail['status']} | **Review Date:** {detail['review_date']}")

        c1, c2 = st.columns(2)
        c1.markdown(f"**Threat**\n\n{detail['threat']}")
        c2.markdown(f"**Vulnerability**\n\n{detail['vulnerability']}")

        k1, k2 = st.columns(2)
        k1.markdown(f"**Existing Controls**\n\n{detail['existing_controls']}")
        k2.markdown(f"**Recommended Controls**\n\n{detail['recommended_controls']}")

