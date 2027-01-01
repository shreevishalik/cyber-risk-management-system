"""Add, Edit, and Delete risk forms with validation and delete confirmation."""

from __future__ import annotations

import html
from datetime import date
from typing import Any

import streamlit as st

from config import (
    CATEGORY_OPTIONS,
    COMPANY_NAME,
    IMPACT_LABELS,
    LIKELIHOOD_LABELS,
    NIST_CSF_FUNCTIONS,
    NIST_FUNCTION_DESCRIPTIONS,
    STATUS_OPTIONS,
    TREATMENT_OPTIONS,
)
from database import add_risk, delete_risk, update_risk
from scoring import calculate_score, get_risk_level
from ui.theme import badge_html, compact_html, render_page_header, status_badge_html


def _rating_format(value: int, labels: dict[int, str]) -> str:
    return f"{value} — {labels[value]}"


def _render_score_preview(
    likelihood: int,
    impact: int,
    residual_likelihood: int,
    residual_impact: int,
) -> None:
    inherent_score = calculate_score(likelihood, impact)
    inherent_level = get_risk_level(inherent_score)
    residual_score = calculate_score(residual_likelihood, residual_impact)
    residual_level = get_risk_level(residual_score)

    p1, p2 = st.columns(2)
    with p1:
        st.markdown(
            f'<div class="nr-score-preview">'
            f'<span>Inherent Risk: <strong>{likelihood} × {impact} = {inherent_score}</strong></span>'
            f'{badge_html(inherent_level)}'
            f'</div>',
            unsafe_allow_html=True,
        )
    with p2:
        st.markdown(
            f'<div class="nr-score-preview">'
            f'<span>Residual Risk: <strong>{residual_likelihood} × {residual_impact} = {residual_score}</strong></span>'
            f'{badge_html(residual_level)}'
            f'</div>',
            unsafe_allow_html=True,
        )


def _render_risk_fields(
    key_prefix: str,
    defaults: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Render shared input controls for Add and Edit screens."""
    initial = defaults or {}

    title = st.text_input(
        "Risk Title *",
        value=initial.get("title", ""),
        placeholder="e.g. Unsecured Customer Export Folder",
        key=f"{key_prefix}_title",
    )
    description = st.text_area(
        "Description *",
        value=initial.get("description", ""),
        placeholder="Briefly explain the risk scenario and potential impact on customer data.",
        key=f"{key_prefix}_description",
    )

    col1, col2, col3 = st.columns(3)
    category_choices = list(CATEGORY_OPTIONS)
    default_category = initial.get("category", category_choices[0])
    if default_category not in category_choices:
        category_choices.append(default_category)
    with col1:
        category = st.selectbox(
            "Category *",
            category_choices,
            index=category_choices.index(default_category),
            key=f"{key_prefix}_category",
        )
    with col2:
        default_func = initial.get("nist_function", "Protect")
        nist_function = st.selectbox(
            "NIST CSF 2.0 Function *",
            list(NIST_CSF_FUNCTIONS),
            index=NIST_CSF_FUNCTIONS.index(default_func),
            help="Function-level mapping only (no invented control IDs).",
            key=f"{key_prefix}_nist",
        )
        st.caption(NIST_FUNCTION_DESCRIPTIONS[nist_function])
    with col3:
        default_treatment = initial.get("treatment", "Mitigate")
        treatment = st.selectbox(
            "Treatment *",
            list(TREATMENT_OPTIONS),
            index=TREATMENT_OPTIONS.index(default_treatment),
            key=f"{key_prefix}_treatment",
        )

    asset_affected = st.text_input(
        "Asset Affected *",
        value=initial.get("asset_affected", ""),
        placeholder="e.g. Customer database, staff laptops, cloud storage bucket",
        key=f"{key_prefix}_asset",
    )

    t1, t2 = st.columns(2)
    with t1:
        threat = st.text_area(
            "Threat *",
            value=initial.get("threat", ""),
            placeholder="What event or attacker could cause harm?",
            key=f"{key_prefix}_threat",
        )
    with t2:
        vulnerability = st.text_area(
            "Vulnerability *",
            value=initial.get("vulnerability", ""),
            placeholder="What weakness allows the threat to succeed?",
            key=f"{key_prefix}_vulnerability",
        )

    st.divider()
    r1, r2, rr1, rr2 = st.columns(4)
    with r1:
        likelihood = st.selectbox(
            "Inherent Likelihood *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("likelihood", 3)) - 1,
            format_func=lambda v: _rating_format(v, LIKELIHOOD_LABELS),
            key=f"{key_prefix}_likelihood",
        )
    with r2:
        impact = st.selectbox(
            "Inherent Impact *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("impact", 3)) - 1,
            format_func=lambda v: _rating_format(v, IMPACT_LABELS),
            key=f"{key_prefix}_impact",
        )
    with rr1:
        residual_likelihood = st.selectbox(
            "Residual Likelihood *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("residual_likelihood", 2)) - 1,
            format_func=lambda v: _rating_format(v, LIKELIHOOD_LABELS),
            key=f"{key_prefix}_res_likelihood",
        )
    with rr2:
        residual_impact = st.selectbox(
            "Residual Impact *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("residual_impact", 2)) - 1,
            format_func=lambda v: _rating_format(v, IMPACT_LABELS),
            key=f"{key_prefix}_res_impact",
        )

    _render_score_preview(likelihood, impact, residual_likelihood, residual_impact)

    c1, c2 = st.columns(2)
    with c1:
        existing_controls = st.text_area(
            "Existing Controls *",
            value=initial.get("existing_controls", ""),
            placeholder="Controls currently in place.",
            key=f"{key_prefix}_existing",
        )
    with c2:
        recommended_controls = st.text_area(
            "Recommended Controls *",
            value=initial.get("recommended_controls", ""),
            placeholder="Proposed controls to reduce this risk.",
            key=f"{key_prefix}_recommended",
        )

    m1, m2, m3 = st.columns(3)
    with m1:
        owner = st.text_input(
            "Owner *",
            value=initial.get("owner", ""),
            placeholder="e.g. IT Manager, Security Lead",
            key=f"{key_prefix}_owner",
        )
    with m2:
        default_status = initial.get("status", "Open")
        status = st.selectbox(
            "Status *",
            list(STATUS_OPTIONS),
            index=STATUS_OPTIONS.index(default_status),
            key=f"{key_prefix}_status",
        )
    with m3:
        raw_date = initial.get("review_date")
        default_date = date.fromisoformat(raw_date) if raw_date else date.today()
        review_date = st.date_input(
            "Review Date *",
            value=default_date,
            key=f"{key_prefix}_review_date",
        )

    return {
        "title": title,
        "description": description,
        "category": category,
        "asset_affected": asset_affected,
        "threat": threat,
        "vulnerability": vulnerability,
        "likelihood": int(likelihood),
        "impact": int(impact),
        "existing_controls": existing_controls,
        "recommended_controls": recommended_controls,
        "nist_function": nist_function,
        "treatment": treatment,
        "owner": owner,
        "status": status,
        "review_date": review_date.isoformat(),
        "residual_likelihood": int(residual_likelihood),
        "residual_impact": int(residual_impact),
    }


def _show_validation_errors(exc: ValueError) -> None:
    messages = [msg.strip() for msg in str(exc).split("|") if msg.strip()]
    st.error("Please fix the following before saving:\n" + "\n".join(f"- {m}" for m in messages))


def render_manage_risks_page(risks: list[dict[str, Any]]) -> None:
    """Render tabs for Adding, Editing, and Deleting risks."""
    render_page_header(
        title="Manage Risks",
        subtitle="Add new assessments, update existing records, or remove retired entries safely.",
        org_badge=f"{COMPANY_NAME} · Auto-Scored",
        eyebrow="LIFECYCLE · CREATE / UPDATE / DELETE",
    )

    flash_message = st.session_state.pop("flash_success", None)
    if flash_message:
        st.success(flash_message)

    add_tab, edit_tab, delete_tab = st.tabs(["Add Risk", "Edit Risk", "Delete Risk"])

    with add_tab:
        with st.container(border=True):
            payload = _render_risk_fields("add")
            if st.button("Save New Risk", type="primary", key="btn_save_new_risk"):
                try:
                    created = add_risk(payload)
                    st.session_state["flash_success"] = (
                        f"Added {created['risk_code']} ({created['title']}) — "
                        f"Inherent Score: {created['score']} ({created['level']})."
                    )
                    st.rerun()
                except ValueError as exc:
                    _show_validation_errors(exc)

    with edit_tab:
        if not risks:
            st.info("No risks are available to edit yet. Add a risk first.")
        else:
            risk_map = {
                f"{r['risk_code']} — {r['title']} ({r['level']}, {r['score']})": r
                for r in risks
            }
            chosen_label = st.selectbox(
                "Choose a risk to edit",
                list(risk_map.keys()),
                key="edit_risk_selector",
            )
            chosen = risk_map[chosen_label]
            with st.container(border=True):
                payload = _render_risk_fields(f"edit_{chosen['id']}", defaults=chosen)
                if st.button("Save Changes", type="primary", key="btn_save_edit_risk"):
                    try:
                        updated = update_risk(chosen["id"], payload)
                        st.session_state["flash_success"] = (
                            f"Updated {updated['risk_code']} ({updated['title']}) — "
                            f"Inherent Score: {updated['score']} ({updated['level']})."
                        )
                        st.rerun()
                    except (ValueError, LookupError) as exc:
                        _show_validation_errors(ValueError(str(exc)))

    with delete_tab:
        if not risks:
            st.info("No risks are available to delete.")
        else:
            risk_map = {
                f"{r['risk_code']} — {r['title']} ({r['level']}, {r['score']})": r
                for r in risks
            }
            chosen_label = st.selectbox(
                "Choose a risk to delete",
                list(risk_map.keys()),
                key="delete_risk_selector",
            )
            target = risk_map[chosen_label]

            with st.container(border=True):
                target_badge = badge_html(target["level"], f"{target['score']} · {target['level']}")
                target_status = status_badge_html(target["status"])
                st.markdown(
                    compact_html(
                        f"""
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;flex-wrap:wrap;">
                            <div style="flex:1;min-width:240px;">
                                <div class="nr-meta-key" style="color:#FF4D5E;">{html.escape(target['risk_code'])}</div>
                                <div style="font-family:Space Grotesk,sans-serif;font-size:1.12rem;font-weight:700;color:#FFFFFF;margin:0.12rem 0 0.4rem 0;">
                                    {html.escape(target['title'])}
                                </div>
                                <div style="font-size:0.88rem;color:#C8C2C7;margin-bottom:0.55rem;">
                                    {html.escape(target['description'])}
                                </div>
                                <div style="font-size:0.8rem;color:#9C9499;">
                                    {html.escape(target['category'])} · NIST CSF 2.0: {html.escape(target['nist_function'])} · Owner: {html.escape(target['owner'])}
                                </div>
                            </div>
                            <div style="display:flex;flex-direction:column;gap:0.45rem;align-items:flex-end;">
                                {target_badge}{target_status}
                            </div>
                        </div>
                        """
                    ),
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)

                pending_id = st.session_state.get("pending_delete_id")
                if pending_id != target["id"]:
                    if st.button("Delete Risk", type="secondary", key="btn_arm_delete"):
                        st.session_state["pending_delete_id"] = target["id"]
                        st.rerun()
                else:
                    st.warning(
                        f"Are you sure you want to permanently delete **{target['risk_code']} — "
                        f"{target['title']}**? This action cannot be undone."
                    )
                    c_yes, c_no = st.columns([1, 1])
                    with c_yes:
                        if st.button("Confirm Permanent Delete", type="primary", key="btn_confirm_delete"):
                            removed = delete_risk(target["id"])
                            st.session_state.pop("pending_delete_id", None)
                            if removed:
                                st.session_state["flash_success"] = (
                                    f"Deleted {target['risk_code']} — {target['title']}."
                                )
                            else:
                                st.error("Risk was already removed.")
                            st.rerun()
                    with c_no:
                        if st.button("Cancel", key="btn_cancel_delete"):
                            st.session_state.pop("pending_delete_id", None)
                            st.rerun()
