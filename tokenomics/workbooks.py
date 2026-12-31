"""Excel formatting shared by the API and plan workbooks."""

from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .config import TIERS


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    signed = "+0.00;-0.00;0.00"
    num_formats = {
        "Rank_Shift_vs_API": "+0;-0;0",
        "Subsidy_Multiplier": '0.0"x"',
        **{f"Sub_Mult_{t}": '0.0"x"' for t in TIERS},
        "Weight": "0.00%",
        "Budget Share": "0.00%",
        "Average Score": "0.000",
        "Average Cost": "$0.00000",
        "Cost": "$0.0000",
        "Value": "0.00",
        "Sub_Value": "0.00",
        "Sub_Cost": "$0.0000",
        **{
            col: "#,##0.00" for col in ("Score", "Expected Score", "Sub_Expected_Score", "Score per Doubling")
        },
        **{
            col: signed
            for col in (
                "Score Above Expected",
                "Mean_SAE",
                "Median_SAE",
                "Max_SAE",
                "Min_SAE",
                "Sub_SAE",
                *(f"SAE_{tier}" for tier in TIERS),
                "API_Mean_SAE",
                "Sub_Mean_SAE",
                "Sub_Median_SAE",
                "Sub_Max_SAE",
            )
        },
    }
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet_name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            # These reports contain values only. Excel must preserve feed labels verbatim,
            # including strings openpyxl recognizes as formulas or error literals.
            for row in ws.iter_rows():
                for cell in row:
                    if cell.data_type in {"f", "e"} and isinstance(cell.value, str):
                        cell.data_type = "s"
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col_idx, col_name in enumerate(frame.columns, start=1):
                col_letter = get_column_letter(col_idx)
                fmt = num_formats.get(col_name)
                if fmt:
                    for r_idx in range(2, len(frame) + 2):
                        ws[f"{col_letter}{r_idx}"].number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    max((len(str(v)) for v in frame[col_name].dropna()), default=0),
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)
