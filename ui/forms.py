"""Add, Edit, and Delete risk forms with validation and delete confirmation."""

from __future__ import annotations

from datetime import date
from typing import Any

import streamlit as st

from config import (
    CATEGORY_OPTIONS,
    IMPACT_LABELS,
    LIKELIHOOD_LABELS,
    NIST_CSF_FUNCTIONS,
    NIST_FUNCTION_DESCRIPTIONS,
    STATUS_OPTIONS,
    TREATMENT_OPTIONS,
)
from database import add_risk, delete_risk, update_risk
from scoring import calculate_score, get_risk_level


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
    p1.info(
        f"**Calculated Inherent Risk:** `{likelihood} × {impact} = {inherent_score}` "
        f"(**{inherent_level}**)"
    )
    p2.success(
        f"**Calculated Residual Risk:** `{residual_likelihood} × {residual_impact} = {residual_score}` "
        f"(**{residual_level}**)"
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
        placeholder="Briefly explain the risk in plain English.",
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

    st.markdown("**Inherent Risk Ratings (Before New Controls)**")
    r1, r2 = st.columns(2)
    with r1:
        likelihood = st.selectbox(
            "Likelihood (1–5) *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("likelihood", 3)) - 1,
            format_func=lambda v: _rating_format(v, LIKELIHOOD_LABELS),
            key=f"{key_prefix}_likelihood",
        )
    with r2:
        impact = st.selectbox(
            "Impact (1–5) *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("impact", 3)) - 1,
            format_func=lambda v: _rating_format(v, IMPACT_LABELS),
            key=f"{key_prefix}_impact",
        )

    st.markdown("**Residual Risk Ratings (Expected After Controls)**")
    rr1, rr2 = st.columns(2)
    with rr1:
        residual_likelihood = st.selectbox(
            "Residual Likelihood (1–5) *",
            [1, 2, 3, 4, 5],
            index=int(initial.get("residual_likelihood", 2)) - 1,
            format_func=lambda v: _rating_format(v, LIKELIHOOD_LABELS),
            key=f"{key_prefix}_res_likelihood",
        )
    with rr2:
        residual_impact = st.selectbox(
            "Residual Impact (1–5) *",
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
    st.header("Manage Risks")
    st.caption(
        "Scores and risk levels are calculated automatically from likelihood × impact. "
        "Fields marked * are required."
    )

    flash_message = st.session_state.pop("flash_success", None)
    if flash_message:
        st.success(flash_message)

    add_tab, edit_tab, delete_tab = st.tabs(["Add Risk", "Edit Risk", "Delete Risk"])

    with add_tab:
        st.subheader("Add a New Risk")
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
        st.subheader("Edit an Existing Risk")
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
        st.subheader("Delete a Risk")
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
                st.markdown(f"**{target['risk_code']}: {target['title']}**")
                st.write(target["description"])
                st.caption(
                    f"Category: {target['category']} | NIST CSF 2.0: {target['nist_function']} | "
                    f"Owner: {target['owner']} | Inherent Score: {target['score']} ({target['level']})"
                )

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

