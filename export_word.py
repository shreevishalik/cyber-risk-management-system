"""Word executive risk assessment report generator using python-docx.

Builds a crisp, editable .docx report directly from the live risk register:
1. Cover / Title Block
2. Executive Summary
3. Scope
4. Methodology
5. Risk Matrix (native colour-coded 5×5 Inherent & Residual Word tables)
6. Risk Register (landscape section for readability)
7. Top Risks
8. Recommendations
9. Conclusion
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from config import (
    COMPANY_NAME,
    COMPANY_SUMMARY,
    IMPACT_LABELS,
    LEVEL_BG_COLORS,
    LEVEL_COLORS,
    LEVEL_ORDER,
    LIKELIHOOD_LABELS,
    NIST_CSF_FUNCTIONS,
    NIST_FUNCTION_DESCRIPTIONS,
)
from scoring import calculate_score, enrich_risks, get_risk_level, summarize_levels
from ui.dashboard import build_matrix_data, get_top_risks

NAVY_HEX = "1B365D"
NAVY_RGB = RGBColor(0x1B, 0x36, 0x5D)
SLATE_RGB = RGBColor(0x4A, 0x55, 0x68)
BODY_RGB = RGBColor(0x1F, 0x29, 0x33)


def _hex_to_rgb(hex_color: str) -> RGBColor:
    clean = hex_color.lstrip("#")
    return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _set_cell_shading(cell: Any, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex.lstrip("#").upper()}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_repeat_table_header(row: Any) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tr_pr.append(tbl_header)


def _set_cell_margins(cell: Any, top: int = 80, bottom: int = 80, left: int = 100, right: int = 100) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _style_paragraph_text(run: Any, size: int = 10, bold: bool = False, color: RGBColor = BODY_RGB) -> None:
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def _add_section_heading(doc: Document, text: str) -> None:
    heading = doc.add_heading(text, level=1)
    for run in heading.runs:
        run.font.name = "Calibri"
        run.font.color.rgb = NAVY_RGB


def _add_5x5_matrix_table(
    doc: Document,
    risks: list[dict[str, Any]],
    use_residual: bool,
    caption: str,
) -> None:
    p = doc.add_paragraph()
    cap_run = p.add_run(caption)
    _style_paragraph_text(cap_run, size=11, bold=True, color=NAVY_RGB)

    buckets = build_matrix_data(risks, use_residual=use_residual)
    table = doc.add_table(rows=6, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Corner cell
    corner = table.cell(0, 0)
    corner.text = "Likelihood \\ Impact"
    _set_cell_shading(corner, NAVY_HEX)
    _set_cell_margins(corner)
    corner.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for run in corner.paragraphs[0].runs:
        _style_paragraph_text(run, size=8, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    corner.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Column headers (Impact 1..5)
    for impact in range(1, 6):
        hdr = table.cell(0, impact)
        hdr.text = f"{impact}\n{IMPACT_LABELS[impact]}"
        _set_cell_shading(hdr, NAVY_HEX)
        _set_cell_margins(hdr)
        hdr.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        hdr.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in hdr.paragraphs[0].runs:
            _style_paragraph_text(run, size=8, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    # Rows (Likelihood 5 down to 1 so highest risk appears at top-right)
    for row_idx, likelihood in enumerate(range(5, 0, -1), start=1):
        row_hdr = table.cell(row_idx, 0)
        row_hdr.text = f"{likelihood}\n{LIKELIHOOD_LABELS[likelihood]}"
        _set_cell_shading(row_hdr, "E8EEF5")
        _set_cell_margins(row_hdr)
        row_hdr.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        row_hdr.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in row_hdr.paragraphs[0].runs:
            _style_paragraph_text(run, size=8, bold=True, color=NAVY_RGB)

        for impact in range(1, 6):
            score = calculate_score(likelihood, impact)
            level = get_risk_level(score)
            cell_risks = buckets[(likelihood, impact)]
            cell = table.cell(row_idx, impact)
            _set_cell_shading(cell, LEVEL_BG_COLORS[level])
            _set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

            p_cell = cell.paragraphs[0]
            p_cell.alignment = WD_ALIGN_PARAGRAPH.CENTER
            score_run = p_cell.add_run(f"Score: {score}\n")
            _style_paragraph_text(score_run, size=8, bold=False, color=SLATE_RGB)

            if cell_risks:
                codes = ", ".join(r["risk_code"] for r in cell_risks)
                count_run = p_cell.add_run(f"{len(cell_risks)} risk(s)\n{codes}")
                _style_paragraph_text(count_run, size=8, bold=True, color=_hex_to_rgb(LEVEL_COLORS[level]))
            else:
                empty_run = p_cell.add_run("0")
                _style_paragraph_text(empty_run, size=8, color=SLATE_RGB)


def _add_styled_kv_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> Any:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_row = table.rows[0]
    _set_repeat_table_header(hdr_row)
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.text = text
        _set_cell_shading(cell, NAVY_HEX)
        _set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            _style_paragraph_text(run, size=9, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_idx, row_values in enumerate(rows, start=1):
        row = table.rows[r_idx]
        for c_idx, val in enumerate(row_values):
            cell = row.cells[c_idx]
            cell.text = str(val)
            _set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for run in cell.paragraphs[0].runs:
                _style_paragraph_text(run, size=8.5, color=BODY_RGB)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    return table


def build_word_document(risks: list[dict[str, Any]]) -> Document:
    """Build a python-docx Document reflecting the live risk register."""
    enriched = sorted(enrich_risks(risks), key=lambda r: (-r["score"], r["risk_code"]))
    inherent_counts = summarize_levels(enriched, use_residual=False)
    residual_counts = summarize_levels(enriched, use_residual=True)

    avg_inherent = (sum(r["score"] for r in enriched) / len(enriched)) if enriched else 0.0
    avg_residual = (sum(r["residual_score"] for r in enriched) / len(enriched)) if enriched else 0.0
    reduction_pct = ((avg_inherent - avg_residual) / avg_inherent * 100) if avg_inherent > 0 else 0.0
    generated_str = datetime.now().strftime("%d %B %Y")

    doc = Document()

    # Normal font default
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = BODY_RGB

    # Configure portrait margins
    first_section = doc.sections[0]
    first_section.top_margin = Inches(0.8)
    first_section.bottom_margin = Inches(0.8)
    first_section.left_margin = Inches(0.8)
    first_section.right_margin = Inches(0.8)

    # --- Title / Cover Header ---
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_run = title_p.add_run("Cybersecurity Risk Assessment Report")
    _style_paragraph_text(title_run, size=24, bold=True, color=NAVY_RGB)

    sub_p = doc.add_paragraph()
    sub_run = sub_p.add_run(f"Organisation: {COMPANY_NAME}")
    _style_paragraph_text(sub_run, size=14, bold=True, color=SLATE_RGB)

    meta_p = doc.add_paragraph()
    meta_run = meta_p.add_run(
        f"Assessment Date: {generated_str}\n"
        "Framework Reference: NIST Cybersecurity Framework (CSF) 2.0 (Function-level mapping)\n"
        "Total Risks Assessed: "
        f"{len(enriched)}"
    )
    _style_paragraph_text(meta_run, size=10, color=SLATE_RGB)

    notice_tbl = doc.add_table(rows=1, cols=1)
    notice_tbl.style = "Table Grid"
    notice_cell = notice_tbl.cell(0, 0)
    _set_cell_shading(notice_cell, "E8EEF5")
    _set_cell_margins(notice_cell, top=100, bottom=100, left=140, right=140)
    np = notice_cell.paragraphs[0]
    nr1 = np.add_run("Portfolio Notice: ")
    _style_paragraph_text(nr1, size=9.5, bold=True, color=NAVY_RGB)
    nr2 = np.add_run(
        "All organisation details, risk records, owners, and figures in this report are "
        "100% fictional and generated for educational and portfolio demonstration purposes."
    )
    _style_paragraph_text(nr2, size=9.5, color=BODY_RGB)

    doc.add_page_break()

    # --- 1. Executive Summary ---
    _add_section_heading(doc, "1. Executive Summary")
    doc.add_paragraph(
        f"This report presents the current cybersecurity risk posture of {COMPANY_NAME}, "
        f"a {COMPANY_SUMMARY.lower()} A total of {len(enriched)} distinct risks were identified, "
        "scored automatically using likelihood × impact, mapped to the NIST CSF 2.0 Functions, "
        "and evaluated both before (inherent) and after (residual) recommended controls."
    )

    summary_rows = [
        [level, str(inherent_counts[level]), str(residual_counts[level])]
        for level in LEVEL_ORDER
    ]
    summary_rows.append(["Total", str(len(enriched)), str(len(enriched))])
    sum_tbl = _add_styled_kv_table(
        doc,
        ["Risk Level", "Inherent Count", "Residual Count"],
        summary_rows,
        col_widths=[2.5, 2.0, 2.0],
    )
    for idx, level in enumerate(LEVEL_ORDER, start=1):
        lvl_cell = sum_tbl.rows[idx].cells[0]
        _set_cell_shading(lvl_cell, LEVEL_BG_COLORS[level])
        for run in lvl_cell.paragraphs[0].runs:
            _style_paragraph_text(run, size=9, bold=True, color=_hex_to_rgb(LEVEL_COLORS[level]))
        sum_tbl.rows[idx].cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        sum_tbl.rows[idx].cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for c_idx in range(3):
        cell = sum_tbl.rows[4].cells[c_idx]
        _set_cell_shading(cell, "E8EEF5")
        if c_idx > 0:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            _style_paragraph_text(run, size=9, bold=True, color=NAVY_RGB)

    doc.add_paragraph(
        f"\nKey Finding: Average inherent risk score is {avg_inherent:.1f} out of 25. "
        f"With the recommended controls implemented, average residual risk drops to "
        f"{avg_residual:.1f} — an estimated {reduction_pct:.0f}% overall reduction in risk score."
    )

    # --- 2. Scope ---
    _add_section_heading(doc, "2. Scope")
    doc.add_paragraph(
        f"The assessment covers {COMPANY_NAME}'s core systems that store, process, or protect "
        "customer information, including:"
    )
    scope_items = [
        "Customer-facing e-commerce storefront, portal, and API gateway",
        "Primary customer SQL database, order histories, and cloud object storage",
        "Staff identity, email, single sign-on (SSO), and administrative access portals",
        "Employee laptops, office workstations, and endpoint malware defences",
        "Third-party vendors receiving shipping or marketing contact lists",
        "On-premise office server room, network switches, and backup processes",
    ]
    for item in scope_items:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph(
        "Out of scope: Raw payment card processing is handled by an external payment processor "
        "(only payment tokens are stored internally). Physical warehouse safety and non-IT "
        "financial risks are excluded from this assessment."
    )

    # --- 3. Methodology ---
    _add_section_heading(doc, "3. Methodology")
    doc.add_paragraph(
        "Each risk is scored automatically using the formula Score = Likelihood × Impact, "
        "where both inputs are whole numbers from 1 to 5. Multiplying two integers from 1 to 5 "
        "never produces 13 or 14, so every score maps cleanly into one of three risk levels:"
    )
    band_tbl = _add_styled_kv_table(
        doc,
        ["Risk Level", "Score Range", "Interpretation"],
        [
            ["High", "15–25", "Priority risk requiring urgent mitigation and close oversight."],
            ["Medium", "5–12", "Significant risk requiring planned controls and scheduled review."],
            ["Low", "1–4", "Minor risk that can be maintained, monitored, or formally accepted."],
        ],
        col_widths=[1.4, 1.4, 4.0],
    )
    for idx, level in enumerate(LEVEL_ORDER, start=1):
        cell = band_tbl.rows[idx].cells[0]
        _set_cell_shading(cell, LEVEL_BG_COLORS[level])
        for run in cell.paragraphs[0].runs:
            _style_paragraph_text(run, size=9, bold=True, color=_hex_to_rgb(LEVEL_COLORS[level]))

    doc.add_paragraph("\nRating Scales (1–5):")
    scale_rows = [
        [str(val), LIKELIHOOD_LABELS[val], IMPACT_LABELS[val]] for val in range(1, 6)
    ]
    _add_styled_kv_table(
        doc,
        ["Rating", "Likelihood Label", "Impact Label"],
        scale_rows,
        col_widths=[1.0, 2.8, 2.8],
    )

    doc.add_paragraph(
        "\nNIST CSF 2.0 Control Mapping: Each risk is mapped to its primary NIST Cybersecurity "
        "Framework 2.0 Function (Govern, Identify, Protect, Detect, Respond, or Recover) at the "
        "Function level only. No specific control IDs are invented."
    )

    # --- 4. Risk Matrix ---
    doc.add_page_break()
    _add_section_heading(doc, "4. Risk Matrix")
    _add_5x5_matrix_table(
        doc,
        enriched,
        use_residual=False,
        caption="4.1 Inherent Risk Matrix (Before Recommended Controls)",
    )
    doc.add_paragraph("")
    _add_5x5_matrix_table(
        doc,
        enriched,
        use_residual=True,
        caption="4.2 Residual Risk Matrix (After Recommended Controls)",
    )

    # --- 5. Full Risk Register (Landscape Section) ---
    landscape = doc.add_section(WD_SECTION.NEW_PAGE)
    landscape.orientation = WD_ORIENT.LANDSCAPE
    landscape.page_width, landscape.page_height = landscape.page_height, landscape.page_width
    landscape.top_margin = Inches(0.5)
    landscape.bottom_margin = Inches(0.5)
    landscape.left_margin = Inches(0.5)
    landscape.right_margin = Inches(0.5)

    _add_section_heading(doc, "5. Risk Register")
    reg_headers = [
        "ID",
        "Title",
        "Category",
        "NIST CSF 2.0",
        "L×I",
        "Score",
        "Level",
        "Res. Score",
        "Res. Level",
        "Treatment",
        "Owner",
        "Status",
    ]
    reg_rows = [
        [
            r["risk_code"],
            r["title"],
            r["category"],
            r["nist_function"],
            f"{r['likelihood']}×{r['impact']}",
            str(r["score"]),
            r["level"],
            str(r["residual_score"]),
            r["residual_level"],
            r["treatment"],
            r["owner"],
            r["status"],
        ]
        for r in enriched
    ]
    reg_widths = [0.65, 2.0, 1.25, 0.85, 0.5, 0.5, 0.65, 0.6, 0.7, 0.75, 1.0, 0.75]
    reg_tbl = _add_styled_kv_table(doc, reg_headers, reg_rows, col_widths=reg_widths)

    for idx, risk in enumerate(enriched, start=1):
        row = reg_tbl.rows[idx]
        for col_idx, lvl_key in ((6, "level"), (8, "residual_level")):
            lvl = risk[lvl_key]
            cell = row.cells[col_idx]
            _set_cell_shading(cell, LEVEL_BG_COLORS[lvl])
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in cell.paragraphs[0].runs:
                _style_paragraph_text(run, size=8, bold=True, color=_hex_to_rgb(LEVEL_COLORS[lvl]))
        for c_idx in (4, 5, 7):
            row.cells[c_idx].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Return to Portrait for remaining sections
    portrait = doc.add_section(WD_SECTION.NEW_PAGE)
    portrait.orientation = WD_ORIENT.PORTRAIT
    portrait.page_width, portrait.page_height = portrait.page_height, portrait.page_width
    portrait.top_margin = Inches(0.8)
    portrait.bottom_margin = Inches(0.8)
    portrait.left_margin = Inches(0.8)
    portrait.right_margin = Inches(0.8)

    # --- 6. Top Risks ---
    _add_section_heading(doc, "6. Top Risks")
    top_risks = get_top_risks(enriched, limit=5)
    for risk in top_risks:
        sub = doc.add_heading(
            f"{risk['risk_code']} — {risk['title']} (Inherent: {risk['score']} / {risk['level']})",
            level=2,
        )
        for run in sub.runs:
            run.font.name = "Calibri"
            run.font.color.rgb = _hex_to_rgb(LEVEL_COLORS[risk["level"]])

        detail_tbl = _add_styled_kv_table(
            doc,
            ["Field", "Details"],
            [
                ["Description", risk["description"]],
                ["Asset Affected", risk["asset_affected"]],
                ["Threat", risk["threat"]],
                ["Vulnerability", risk["vulnerability"]],
                ["NIST CSF 2.0 Function", risk["nist_function"]],
                ["Existing Controls", risk["existing_controls"]],
                ["Recommended Controls", risk["recommended_controls"]],
                [
                    "Treatment / Owner / Status",
                    f"{risk['treatment']} | {risk['owner']} | {risk['status']} (Review: {risk['review_date']})",
                ],
                [
                    "Residual Risk",
                    f"{risk['residual_likelihood']} × {risk['residual_impact']} = "
                    f"{risk['residual_score']} ({risk['residual_level']})",
                ],
            ],
            col_widths=[1.8, 5.0],
        )
        for row in detail_tbl.rows[1:]:
            for run in row.cells[0].paragraphs[0].runs:
                _style_paragraph_text(run, size=8.5, bold=True, color=NAVY_RGB)
        doc.add_paragraph("")

    # --- 7. Recommendations ---
    _add_section_heading(doc, "7. Recommendations")
    doc.add_paragraph(
        "The following prioritised action plan focuses limited resources on the highest-scoring "
        "risks first, aligned to the six NIST CSF 2.0 Functions:"
    )
    high_risks = [r for r in enriched if r["level"] == "High"]
    med_risks = [r for r in enriched if r["level"] == "Medium"]

    rec_items = [
        (
            "Immediate (0–30 days — High Risks)",
            f"Address {len(high_risks)} High-rated risks first: "
            + (
                ", ".join(f"{r['risk_code']} ({r['title']})" for r in high_risks)
                if high_risks
                else "none currently rated High."
            ),
        ),
        (
            "Short Term (30–90 days — Medium Risks)",
            f"Implement planned controls for {len(med_risks)} Medium-rated risks to reduce exposure "
            "across patching, vendor governance, detection, and incident response readiness.",
        ),
        (
            "Ongoing Governance (Low Risks & Review Cycle)",
            "Monitor accepted Low risks, keep the risk register up to date after system or vendor "
            "changes, and complete formal reviews on each risk's scheduled review date.",
        ),
    ]
    for label, text in rec_items:
        p = doc.add_paragraph(style="List Bullet")
        r_bold = p.add_run(f"{label}: ")
        _style_paragraph_text(r_bold, size=10, bold=True, color=NAVY_RGB)
        r_text = p.add_run(text)
        _style_paragraph_text(r_text, size=10, color=BODY_RGB)

    doc.add_paragraph("\nCoverage by NIST CSF 2.0 Function:")
    func_counts = {f: 0 for f in NIST_CSF_FUNCTIONS}
    for risk in enriched:
        if risk["nist_function"] in func_counts:
            func_counts[risk["nist_function"]] += 1

    func_rows = [
        [func, str(func_counts[func]), NIST_FUNCTION_DESCRIPTIONS[func]]
        for func in NIST_CSF_FUNCTIONS
    ]
    _add_styled_kv_table(
        doc,
        ["NIST CSF 2.0 Function", "Risks", "Focus Area"],
        func_rows,
        col_widths=[1.6, 0.7, 4.5],
    )

    # --- 8. Conclusion ---
    _add_section_heading(doc, "8. Conclusion")
    doc.add_paragraph(
        f"This assessment gives {COMPANY_NAME} a clear, evidence-based baseline of its "
        f"{len(enriched)} key cybersecurity risks. By prioritising the {inherent_counts['High']} "
        f"High-rated risks (reducing the average score from {avg_inherent:.1f} to "
        f"{avg_residual:.1f}, a {reduction_pct:.0f}% improvement), leadership can substantially "
        "lower the likelihood and business impact of a customer data breach or outage."
    )
    doc.add_paragraph(
        "Risk management is a continuous process: this report should be regenerated whenever new "
        "risks are added, controls are deployed, or scheduled review dates arrive. "
        "All data in this report is fictional and created for portfolio demonstration."
    )

    return doc


def export_report_to_word_bytes(
    risks: list[dict[str, Any]],
    output_path: Path | str | None = None,
) -> bytes:
    """Generate the Word assessment report as bytes (and optionally save to disk)."""
    document = build_word_document(risks)
    buffer = io.BytesIO()
    document.save(buffer)
    content = buffer.getvalue()

    if output_path is not None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    return content

