"""Excel export generator using openpyxl.

Designed for both Microsoft Excel and Google Sheets compatibility:
- Standard .xlsx formatting with no macros or Excel-only features.
- Colour-coded inherent and residual risk levels.
- Formula-injection escaping for all text cells so untrusted user input
  starting with =, +, -, @, tab, or carriage return cannot run as a formula.
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import (
    COMPANY_NAME,
    LEVEL_BG_COLORS,
    LEVEL_COLORS,
    LEVEL_ORDER,
    NIST_CSF_FUNCTIONS,
)
from scoring import enrich_risks, summarize_levels

FORMULA_TRIGGER_CHARS = ("=", "+", "-", "@", "\t", "\r")

HEADER_FILL = PatternFill("solid", fgColor="1B365D")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
SUBHEADER_FILL = PatternFill("solid", fgColor="E8EEF5")
SUBHEADER_FONT = Font(name="Calibri", size=11, bold=True, color="1B365D")
BODY_FONT = Font(name="Calibri", size=10, color="1F2933")
TITLE_FONT = Font(name="Calibri", size=16, bold=True, color="1B365D")
NOTE_FONT = Font(name="Calibri", size=9, italic=True, color="52606D")

THIN_BORDER_SIDE = Side(style="thin", color="CBD2D9")
CELL_BORDER = Border(
    left=THIN_BORDER_SIDE,
    right=THIN_BORDER_SIDE,
    top=THIN_BORDER_SIDE,
    bottom=THIN_BORDER_SIDE,
)

REGISTER_COLUMNS = [
    ("risk_code", "ID", 11, False),
    ("title", "Title", 32, False),
    ("description", "Description", 40, False),
    ("category", "Category", 22, False),
    ("asset_affected", "Asset Affected", 28, False),
    ("threat", "Threat", 30, False),
    ("vulnerability", "Vulnerability", 30, False),
    ("likelihood", "Likelihood (1-5)", 15, True),
    ("impact", "Impact (1-5)", 13, True),
    ("score", "Score", 10, True),
    ("level", "Level", 12, False),
    ("nist_function", "NIST CSF 2.0", 14, False),
    ("existing_controls", "Existing Controls", 32, False),
    ("recommended_controls", "Recommended Controls", 36, False),
    ("treatment", "Treatment", 13, False),
    ("owner", "Owner", 18, False),
    ("status", "Status", 13, False),
    ("review_date", "Review Date", 14, False),
    ("residual_likelihood", "Res. Likelihood", 15, True),
    ("residual_impact", "Res. Impact", 13, True),
    ("residual_score", "Res. Score", 12, True),
    ("residual_level", "Res. Level", 12, False),
]


def sanitize_excel_text(value: Any) -> str:
    """Escape text that spreadsheet apps could interpret as a formula.

    Any string beginning with =, +, -, @, tab, or carriage return is prefixed
    with a single quote (') so Excel and Google Sheets treat it strictly as text.
    """
    if value is None:
        return ""
    text = str(value)
    if text.startswith(FORMULA_TRIGGER_CHARS):
        return f"'{text}"
    return text


def _hex_no_hash(color: str) -> str:
    return color.lstrip("#").upper()


def _apply_level_style(cell: Any, level: str) -> None:
    if level in LEVEL_BG_COLORS:
        cell.fill = PatternFill("solid", fgColor=_hex_no_hash(LEVEL_BG_COLORS[level]))
        cell.font = Font(
            name="Calibri",
            size=10,
            bold=True,
            color=_hex_no_hash(LEVEL_COLORS[level]),
        )
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def build_excel_workbook(risks: list[dict[str, Any]]) -> Workbook:
    """Build an openpyxl Workbook containing the Risk Register and Summary sheets."""
    enriched = sorted(enrich_risks(risks), key=lambda r: (-r["score"], r["risk_code"]))

    wb = Workbook()

    # --- Sheet 1: Risk Register ---
    ws = wb.active
    ws.title = "Risk Register"
    ws.views.sheetView[0].showGridLines = True

    for col_idx, (_, header, width, _) in enumerate(REGISTER_COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.row_dimensions[1].height = 30

    zebra_fill = PatternFill("solid", fgColor="F8FAFC")
    for row_idx, risk in enumerate(enriched, start=2):
        for col_idx, (key, _, _, is_numeric) in enumerate(REGISTER_COLUMNS, start=1):
            raw_value = risk.get(key)
            if is_numeric:
                cell = ws.cell(row=row_idx, column=col_idx, value=int(raw_value))
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = BODY_FONT
            else:
                safe_text = sanitize_excel_text(raw_value)
                cell = ws.cell(row=row_idx, column=col_idx, value=safe_text)
                cell.data_type = "s"
                cell.font = BODY_FONT
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

            if row_idx % 2 == 1:
                cell.fill = zebra_fill
            cell.border = CELL_BORDER

            if key in ("level", "residual_level"):
                _apply_level_style(cell, str(raw_value))

        ws.row_dimensions[row_idx].height = 46

    ws.freeze_panes = "A2"
    last_col_letter = get_column_letter(len(REGISTER_COLUMNS))
    ws.auto_filter.ref = f"A1:{last_col_letter}{max(1, len(enriched) + 1)}"

    # --- Sheet 2: Summary ---
    summary = wb.create_sheet(title="Summary")
    summary.column_dimensions["A"].width = 28
    summary.column_dimensions["B"].width = 16
    summary.column_dimensions["C"].width = 16
    summary.column_dimensions["D"].width = 18

    summary["A1"] = f"{COMPANY_NAME} — Risk Assessment Summary"
    summary["A1"].font = TITLE_FONT
    summary.merge_cells("A1:D1")

    summary["A2"] = (
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} | "
        "All data is fictional for portfolio demonstration."
    )
    summary["A2"].font = NOTE_FONT
    summary.merge_cells("A2:D2")

    # Section: Risk Counts by Level
    summary["A4"] = "Risk Level"
    summary["B4"] = "Inherent Count"
    summary["C4"] = "Residual Count"
    summary["D4"] = "Score Band"
    for col in range(1, 5):
        header_cell = summary.cell(row=4, column=col)
        header_cell.fill = HEADER_FILL
        header_cell.font = HEADER_FONT
        header_cell.alignment = Alignment(horizontal="center", vertical="center")
        header_cell.border = CELL_BORDER

    inherent_counts = summarize_levels(enriched, use_residual=False)
    residual_counts = summarize_levels(enriched, use_residual=True)
    score_bands = {"High": "15–25", "Medium": "5–12", "Low": "1–4"}

    for offset, level in enumerate(LEVEL_ORDER, start=5):
        lvl_cell = summary.cell(row=offset, column=1, value=level)
        _apply_level_style(lvl_cell, level)
        lvl_cell.border = CELL_BORDER

        inh_cell = summary.cell(row=offset, column=2, value=inherent_counts[level])
        res_cell = summary.cell(row=offset, column=3, value=residual_counts[level])
        band_cell = summary.cell(row=offset, column=4, value=score_bands[level])
        for c in (inh_cell, res_cell, band_cell):
            c.font = BODY_FONT
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = CELL_BORDER

    total_row = 8
    summary.cell(row=total_row, column=1, value="Total Risks").font = SUBHEADER_FONT
    summary.cell(row=total_row, column=2, value=len(enriched)).font = SUBHEADER_FONT
    summary.cell(row=total_row, column=3, value=len(enriched)).font = SUBHEADER_FONT
    summary.cell(row=total_row, column=4, value="—").font = SUBHEADER_FONT
    for col in range(1, 5):
        cell = summary.cell(row=total_row, column=col)
        cell.fill = SUBHEADER_FILL
        cell.alignment = Alignment(horizontal="center" if col > 1 else "left", vertical="center")
        cell.border = CELL_BORDER

    # Section: NIST CSF 2.0 Function Distribution
    func_start = 10
    summary.cell(row=func_start, column=1, value="NIST CSF 2.0 Function")
    summary.cell(row=func_start, column=2, value="Risk Count")
    for col in (1, 2):
        cell = summary.cell(row=func_start, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = CELL_BORDER

    func_counts = {func: 0 for func in NIST_CSF_FUNCTIONS}
    for risk in enriched:
        func_name = risk["nist_function"]
        if func_name in func_counts:
            func_counts[func_name] += 1

    for idx, func_name in enumerate(NIST_CSF_FUNCTIONS, start=func_start + 1):
        c1 = summary.cell(row=idx, column=1, value=func_name)
        c2 = summary.cell(row=idx, column=2, value=func_counts[func_name])
        c1.font = BODY_FONT
        c2.font = BODY_FONT
        c1.alignment = Alignment(horizontal="left", vertical="center")
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c1.border = CELL_BORDER
        c2.border = CELL_BORDER

    return wb


def export_risks_to_excel_bytes(
    risks: list[dict[str, Any]],
    output_path: Path | str | None = None,
) -> bytes:
    """Export risks to an in-memory .xlsx byte string (and optionally save to disk)."""
    workbook = build_excel_workbook(risks)
    buffer = io.BytesIO()
    workbook.save(buffer)
    content = buffer.getvalue()

    if output_path is not None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    return content

