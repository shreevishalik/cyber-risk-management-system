"""Streamlit entry point for RiskMiden — Cybersecurity Risk Management System."""

import streamlit as st

from config import APP_TITLE, BASE_DIR, COMPANY_NAME, NIST_FUNCTION_DESCRIPTIONS
from database import get_all_risks, seed_if_empty
from ui.dashboard import render_dashboard_page
from ui.exports import render_exports_page
from ui.forms import render_manage_risks_page
from ui.landing import render_landing_page
from ui.register import render_register_page
from ui.theme import inject_theme, render_sidebar_brand

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=str(BASE_DIR / "assets" / "favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_SLUGS = {
    "home": "Home",
    "dashboard": "Dashboard",
    "register": "Risk Register",
    "manage": "Manage Risks",
    "reports": "Reports",
}
LABEL_TO_SLUG = {label: slug for slug, label in PAGE_SLUGS.items()}

NAV_ITEMS = (
    ("Home", ":material/home:"),
    ("Dashboard", ":material/dashboard:"),
    ("Risk Register", ":material/table_chart:"),
    ("Manage Risks", ":material/edit_note:"),
    ("Reports", ":material/description:"),
)


def _sync_nav_from_query_params() -> str:
    """Resolve current page from URL ?page= param or session state."""
    raw_param = st.query_params.get("page")
    if isinstance(raw_param, str):
        slug = raw_param.strip().lower()
        if slug in PAGE_SLUGS:
            st.session_state["nav_page"] = PAGE_SLUGS[slug]

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Home"

    return str(st.session_state["nav_page"])


def main() -> None:
    seed_if_empty()
    risks = get_all_risks()
    current_page = _sync_nav_from_query_params()
    is_landing = current_page == "Home"

    inject_theme(is_landing=is_landing)

    if is_landing:
        render_landing_page(risks)
        return

    with st.sidebar:
        render_sidebar_brand(COMPANY_NAME)
        st.divider()
        st.caption("NAVIGATION")
        for label, icon in NAV_ITEMS:
            is_active = current_page == label
            if st.button(
                label,
                icon=icon,
                type="primary" if is_active else "secondary",
                key=f"nav_btn_{label.lower().replace(' ', '_')}",
                width="stretch",
            ):
                st.session_state["nav_page"] = label
                st.query_params["page"] = LABEL_TO_SLUG[label]
                st.rerun()

        st.divider()
        with st.expander("Scoring Scale"):
            st.markdown(
                "`Score = Likelihood × Impact`\n\n"
                "- **High:** 15–25\n"
                "- **Medium:** 5–12\n"
                "- **Low:** 1–4\n\n"
                "Always computed in `scoring.py`, never entered manually."
            )
        with st.expander("NIST CSF 2.0 Functions"):
            for function_name, description in NIST_FUNCTION_DESCRIPTIONS.items():
                st.markdown(f"**{function_name}** — {description}")
        st.divider()
        st.caption("LOCAL SQLITE · FICTIONAL DATA")

    if current_page == "Dashboard":
        render_dashboard_page(risks)
    elif current_page == "Risk Register":
        render_register_page(risks)
    elif current_page == "Manage Risks":
        render_manage_risks_page(risks)
    elif current_page == "Reports":
        render_exports_page(risks)


if __name__ == "__main__":
    main()
