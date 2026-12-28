from __future__ import annotations

from io import BytesIO
import pandas as pd


def build_summary_xlsx_bytes(summary_df: pd.DataFrame, detail_df: pd.DataFrame) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Podsumowanie_kg")
        detail_df.to_excel(writer, index=False, sheet_name="Szczegoly")
    return buf.getvalue()
