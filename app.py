"""Streamlit entry point for the Cybersecurity Risk Assessment & Management System."""

import pandas as pd
import streamlit as st

from config import APP_TITLE, COMPANY_NAME, COMPANY_SUMMARY, NIST_FUNCTION_DESCRIPTIONS
from database import get_all_risks, seed_if_empty
from scoring import summarize_levels

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🛡️",
    layout="wide",
)


def main() -> None:
    seed_if_empty()
    risks = get_all_risks()
    counts = summarize_levels(risks)

    with st.sidebar:
        st.title("🛡️ Risk Manager")
        st.caption(f"Organisation: **{COMPANY_NAME}** (fictional)")
        st.divider()
        st.markdown(
            "**Phase 1 Preview**\n\n"
            "Setup, SQLite database, 18 starter risks, automatic scoring, and unit tests are active.\n\n"
            "Coming next:\n"
            "- Phase 2: Search, filters & Add/Edit/Delete\n"
            "- Phase 3: Dashboard charts & 5×5 heatmap\n"
            "- Phase 4: Excel & Word exports"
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

    st.title(APP_TITLE)
    st.caption(f"{COMPANY_NAME} — {COMPANY_SUMMARY} All data shown is fictional.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Risks", len(risks))
    col2.metric("High (15–25)", counts["High"])
    col3.metric("Medium (5–12)", counts["Medium"])
    col4.metric("Low (1–4)", counts["Low"])

    st.subheader("Preloaded Risk Register (Calculated Scores)")
    df = pd.DataFrame(risks)
    display_columns = [
        "risk_code",
        "title",
        "category",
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
    st.dataframe(df[display_columns], width="stretch", hide_index=True)

    with st.expander("NIST CSF 2.0 Functions Reference (Function-level mapping)"):
        for function_name, description in NIST_FUNCTION_DESCRIPTIONS.items():
            st.markdown(f"- **{function_name}:** {description}")


if __name__ == "__main__":
    main()

