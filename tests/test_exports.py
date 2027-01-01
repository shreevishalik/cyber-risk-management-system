"""Unit tests for Excel and Word exports."""

import io

import pytest
from docx import Document
from openpyxl import load_workbook

from export_excel import export_risks_to_excel_bytes, sanitize_excel_text
from export_word import export_report_to_word_bytes
from scoring import enrich_risks
from seed_data import INITIAL_RISKS


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("=SUM(1,2)", "'=SUM(1,2)"),
        ("+CMD|' /C calc'!A0", "'+CMD|' /C calc'!A0"),
        ("-2+3", "'-2+3"),
        ("@HYPERLINK('http://evil')", "'@HYPERLINK('http://evil')"),
        ("\tleading tab", "'\tleading tab"),
        ("\rleading cr", "'\rleading cr"),
        ("Normal risk description", "Normal risk description"),
        ("", ""),
        (None, ""),
    ],
)
def test_sanitize_excel_text_escapes_formula_prefixes(raw, expected):
    assert sanitize_excel_text(raw) == expected


def test_excel_export_sheets_colors_and_formula_safety(tmp_path):
    risks = enrich_risks(INITIAL_RISKS)
    risks.append(
        enrich_risks(
            [
                {
                    "risk_code": "RSK-099",
                    "title": "=SUM(1,2)",
                    "description": "@IMPORTDATA('http://example.com')",
                    "category": "Application Security",
                    "asset_affected": "Portal",
                    "threat": "+Malicious formula",
                    "vulnerability": "-Unescaped export",
                    "likelihood": 5,
                    "impact": 5,
                    "existing_controls": "None",
                    "recommended_controls": "Escape spreadsheet formulas",
                    "nist_function": "Protect",
                    "treatment": "Mitigate",
                    "owner": "Security Lead",
                    "status": "Open",
                    "review_date": "2027-08-01",
                    "residual_likelihood": 1,
                    "residual_impact": 3,
                }
            ]
        )[0]
    )

    out_file = tmp_path / "register.xlsx"
    xlsx_bytes = export_risks_to_excel_bytes(risks, output_path=out_file)
    assert out_file.exists()
    assert len(xlsx_bytes) > 0

    wb = load_workbook(io.BytesIO(xlsx_bytes), data_only=False)
    assert wb.sheetnames == ["Risk Register", "Summary"]

    ws = wb["Risk Register"]
    assert ws.max_row == 20  # 1 header + 19 risks
    assert ws.freeze_panes == "A2"
    assert ws.auto_filter.ref.startswith("A1:")

    # Top row after sort is RSK-099 (score 25, High)
    title_cell = ws.cell(row=2, column=2)
    desc_cell = ws.cell(row=2, column=3)
    score_cell = ws.cell(row=2, column=10)
    level_cell = ws.cell(row=2, column=11)
    res_level_cell = ws.cell(row=2, column=22)

    assert title_cell.value == "'=SUM(1,2)"
    assert title_cell.data_type == "s"
    assert desc_cell.value == "'@IMPORTDATA('http://example.com')"
    assert desc_cell.data_type == "s"
    assert score_cell.value == 25
    assert isinstance(score_cell.value, int)
    assert level_cell.value == "High"
    assert level_cell.fill.fgColor.rgb.endswith("FADBD8")
    assert res_level_cell.value == "Low"
    assert res_level_cell.fill.fgColor.rgb.endswith("D5F5E3")


def test_word_report_contains_all_sections_and_live_data(tmp_path):
    risks = enrich_risks(INITIAL_RISKS)
    custom = enrich_risks(
        [
            {
                "risk_code": "RSK-077",
                "title": "Live Export Verification Risk",
                "description": "Added dynamically to confirm report uses current data.",
                "category": "Cloud Security",
                "asset_affected": "Test bucket",
                "threat": "Exposure",
                "vulnerability": "Misconfiguration",
                "likelihood": 5,
                "impact": 5,
                "existing_controls": "None",
                "recommended_controls": "Lock down bucket policy",
                "nist_function": "Protect",
                "treatment": "Mitigate",
                "owner": "QA Owner",
                "status": "Open",
                "review_date": "2027-08-15",
                "residual_likelihood": 1,
                "residual_impact": 2,
            }
        ]
    )[0]
    risks.append(custom)

    out_file = tmp_path / "report.docx"
    docx_bytes = export_report_to_word_bytes(risks, output_path=out_file)
    assert out_file.exists()
    assert len(docx_bytes) > 0

    doc = Document(io.BytesIO(docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                full_text += "\n" + cell.text

    expected_headings = [
        "1. Executive Summary",
        "2. Scope",
        "3. Methodology",
        "4. Risk Matrix",
        "5. Risk Register",
        "6. Top Risks",
        "7. Recommendations",
        "8. Conclusion",
    ]
    for heading in expected_headings:
        assert heading in full_text

    assert "RSK-077" in full_text
    assert "Live Export Verification Risk" in full_text
    assert "fictional" in full_text.lower()
    # Expect both 6x6 matrix tables (5x5 + header row/col)
    matrix_tables = [t for t in doc.tables if len(t.rows) == 6 and len(t.columns) == 6]
    assert len(matrix_tables) == 2

