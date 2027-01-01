"""Export screen providing Excel (.xlsx) and Word (.docx) downloads."""

from __future__ import annotations

from datetime import date
from typing import Any

import streamlit as st

from export_excel import export_risks_to_excel_bytes
from export_word import export_report_to_word_bytes
from scoring import summarize_levels


def render_exports_page(risks: list[dict[str, Any]]) -> None:
    """Render download cards for Excel and Word exports generated from live DB data."""
    st.header("Export Reports")
    st.caption(
        "Exports are generated fresh from the current SQLite risk register so any risk you "
        "add, edit, or delete is immediately reflected."
    )

    if not risks:
        st.info("Your risk register is empty. Add at least one risk before exporting.")
        return

    counts = summarize_levels(risks)
    today_stamp = date.today().isoformat()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Risks Included", len(risks))
    m2.metric("High", counts["High"])
    m3.metric("Medium", counts["Medium"])
    m4.metric("Low", counts["Low"])

    st.divider()

    col_excel, col_word = st.columns(2)

    with col_excel:
        with st.container(border=True):
            st.subheader("Excel Risk Register (.xlsx)")
            st.markdown(
                "Formatted spreadsheet ready for **Microsoft Excel** and **Google Sheets**:\n"
                "- **Risk Register** sheet with all 22 columns, frozen headers, and auto-filters\n"
                "- Colour-coded **Level** and **Residual Level** cells\n"
                "- **Summary** sheet with level counts & NIST CSF 2.0 Function breakdown\n"
                "- **Formula-injection escaping** on every text cell (`=`, `+`, `-`, `@`, tab, CR)"
            )
            excel_bytes = export_risks_to_excel_bytes(risks)
            st.download_button(
                label="Download Excel Register (.xlsx)",
                data=excel_bytes,
                file_name=f"novacart_risk_register_{today_stamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                width="stretch",
            )

    with col_word:
        with st.container(border=True):
            st.subheader("Word Assessment Report (.docx)")
            st.markdown(
                "Editable executive report reflecting your **current live data**:\n"
                "- Cover header & fictional-data notice\n"
                "- Executive Summary, Scope, and Scoring Methodology\n"
                "- Colour-coded **5×5 Inherent & Residual Risk Matrices**\n"
                "- Full **Risk Register** (landscape page), **Top 5 Risks**, "
                "**Recommendations**, and **Conclusion**"
            )
            word_bytes = export_report_to_word_bytes(risks)
            st.download_button(
                label="Download Word Report (.docx)",
                data=word_bytes,
                file_name=f"novacart_risk_assessment_report_{today_stamp}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                type="primary",
                width="stretch",
            )

    with st.expander("Why escape Excel formulas?"):
        st.markdown(
            "If a user enters text like `=SUM(A1:A2)` or `=HYPERLINK(...)` in a risk title or "
            "description, Excel and Google Sheets might treat it as a live formula instead of plain "
            "text (a vulnerability known as *formula injection*). `export_excel.py` prefixes any "
            "text cell starting with `=`, `+`, `-`, `@`, tab, or carriage return with a single "
            "quote (`'`) and marks the cell as plain text (`data_type = 's'`) so it stays safe."
        )

