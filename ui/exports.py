"""Export screen providing Excel (.xlsx) and Word (.docx) downloads."""

from __future__ import annotations

from datetime import date
from typing import Any

import streamlit as st

from config import COMPANY_NAME
from export_excel import export_risks_to_excel_bytes
from export_word import export_report_to_word_bytes
from scoring import summarize_levels
from ui.theme import compact_html, render_kpi_row, render_page_header


def render_exports_page(risks: list[dict[str, Any]]) -> None:
    """Render download cards for Excel and Word exports generated from live DB data."""
    render_page_header(
        title="Reports",
        subtitle="Generate audit-ready Excel and Word deliverables directly from the live SQLite register.",
        org_badge=f"{COMPANY_NAME} · Live Snapshot",
        eyebrow="DELIVERABLES · EXPORT ENGINE",
    )

    if not risks:
        st.info("Your risk register is empty. Add at least one risk before exporting.")
        return

    counts = summarize_levels(risks)
    today_stamp = date.today().isoformat()

    render_kpi_row(
        [
            {"label": "Records Included", "value": str(len(risks)), "meta": f"Snapshot {today_stamp}", "variant": "crimson"},
            {"label": "High Severity", "value": str(counts["High"]), "meta": "Score 15–25", "variant": "high"},
            {"label": "Medium Severity", "value": str(counts["Medium"]), "meta": "Score 5–12", "variant": "medium"},
            {"label": "Low Severity", "value": str(counts["Low"]), "meta": "Score 1–4", "variant": "low"},
        ]
    )

    col_excel, col_word = st.columns(2)

    with col_excel:
        with st.container(border=True):
            st.markdown(
                compact_html(
                    """
                    <span class="nr-file-tag">XLSX · EXCEL &amp; GOOGLE SHEETS</span>
                    <div style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:700;color:#FFFFFF;margin-bottom:0.25rem;">
                        Risk Register Workbook
                    </div>
                    <div style="font-size:0.86rem;color:#A59EA3;">
                        Structured workbook compatible with Microsoft Excel and Google Sheets.
                    </div>
                    <ul class="nr-file-spec">
                        <li>Full 22-column Risk Register with frozen headers &amp; auto-filters</li>
                        <li>Colour-coded inherent and residual risk levels</li>
                        <li>Summary sheet with severity counts &amp; NIST CSF 2.0 breakdown</li>
                        <li>Formula-injection escaping on all text cells</li>
                    </ul>
                    """
                ),
                unsafe_allow_html=True,
            )
            excel_bytes = export_risks_to_excel_bytes(risks)
            st.download_button(
                label="Download Excel Register (.xlsx)",
                data=excel_bytes,
                file_name=f"riskmiden_risk_register_{today_stamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                width="stretch",
            )

    with col_word:
        with st.container(border=True):
            st.markdown(
                compact_html(
                    """
                    <span class="nr-file-tag">DOCX · MICROSOFT WORD</span>
                    <div style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:700;color:#FFFFFF;margin-bottom:0.25rem;">
                        Executive Assessment Report
                    </div>
                    <div style="font-size:0.86rem;color:#A59EA3;">
                        Editable assessment report reflecting current database records.
                    </div>
                    <ul class="nr-file-spec">
                        <li>Cover block, Executive Summary, Scope &amp; Methodology</li>
                        <li>Colour-coded 5×5 Inherent &amp; Residual Risk Matrices</li>
                        <li>Full Risk Register table formatted on a landscape page</li>
                        <li>Top 5 Risk spotlights, Recommendations &amp; Conclusion</li>
                    </ul>
                    """
                ),
                unsafe_allow_html=True,
            )
            word_bytes = export_report_to_word_bytes(risks)
            st.download_button(
                label="Download Word Report (.docx)",
                data=word_bytes,
                file_name=f"riskmiden_risk_assessment_report_{today_stamp}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                type="primary",
                width="stretch",
            )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    with st.expander("Technical note: spreadsheet formula-injection protection"):
        st.markdown(
            "Any text cell beginning with `=`, `+`, `-`, `@`, tab (`\\t`), or carriage return (`\\r`) "
            "is prefixed with a single quote (`'`) and explicitly marked as plain text (`data_type = 's'`) "
            "before writing to the `.xlsx` file. This stops Excel and Google Sheets from evaluating "
            "untrusted user input as an executable formula."
        )
