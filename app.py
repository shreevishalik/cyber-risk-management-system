"""Streamlit entry point for the Cybersecurity Risk Assessment & Management System."""

import streamlit as st

from config import APP_TITLE, COMPANY_NAME, COMPANY_SUMMARY, NIST_FUNCTION_DESCRIPTIONS
from database import get_all_risks, seed_if_empty
from ui.dashboard import render_dashboard_page
from ui.exports import render_exports_page
from ui.forms import render_manage_risks_page
from ui.register import render_register_page

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🛡️",
    layout="wide",
)


def main() -> None:
    seed_if_empty()
    risks = get_all_risks()

    with st.sidebar:
        st.title("🛡️ Risk Manager")
        st.caption(f"Organisation: **{COMPANY_NAME}** (fictional)")
        st.divider()
        page = st.radio(
            "Navigate",
            options=["Dashboard", "Risk Register", "Add / Edit / Delete", "Exports"],
            index=0,
        )
        st.divider()
        with st.expander("Scoring Scale"):
            st.markdown(
                "`Score = Likelihood × Impact`\n\n"
                "- **High:** 15–25\n"
                "- **Medium:** 5–12\n"
                "- **Low:** 1–4\n\n"
                "Scores are always calculated in Python (`scoring.py`), never typed by hand."
            )
        with st.expander("NIST CSF 2.0 Functions"):
            for function_name, description in NIST_FUNCTION_DESCRIPTIONS.items():
                st.markdown(f"- **{function_name}:** {description}")
        st.divider()
        st.caption("Coming next:\n- Phase 5: UI polish, README & final checks")

    st.title(APP_TITLE)
    st.caption(f"{COMPANY_NAME} — {COMPANY_SUMMARY} All data shown is fictional.")

    if page == "Dashboard":
        render_dashboard_page(risks)
    elif page == "Risk Register":
        render_register_page(risks)
    elif page == "Add / Edit / Delete":
        render_manage_risks_page(risks)
    elif page == "Exports":
        render_exports_page(risks)


if __name__ == "__main__":
    main()
