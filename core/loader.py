from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import pandas as pd
from config.country_rules import map_source_to_country


@dataclass
class LoadedReport:
    report_date: str
    quarters: list[str]
    rows: pd.DataFrame


def load_clothing_report(file_bytes: bytes | BytesIO, sheet_name: str = "Raportowanie BDO - Odzież") -> LoadedReport:
    buf = BytesIO(file_bytes) if isinstance(file_bytes, bytes) else file_bytes
    xls = pd.ExcelFile(buf)
    target_sheet = sheet_name if sheet_name in xls.sheet_names else xls.sheet_names[0]
    raw = pd.read_excel(buf, sheet_name=target_sheet)

    report_date = str(raw.columns[0]) if len(raw.columns) > 0 else ""
    quarters_row = raw.iloc[3, 2:8]
    quarters = [str(q).strip() for q in quarters_row if pd.notna(q)]

    data = raw.iloc[5:].copy()
    expected_cols = ["source", "category"] + quarters + ["suma"]
    data = data.iloc[:, : len(expected_cols)]
    data.columns = expected_cols

    data = data.dropna(subset=["category"]).copy()
    data["source"] = data["source"].astype(str).str.strip()
    data["category_clean"] = data["category"].astype(str).str.strip().str.upper()
    data["country"] = data["source"].apply(map_source_to_country)

    for q in quarters:
        data[q] = pd.to_numeric(data[q], errors="coerce").fillna(0.0)

    return LoadedReport(report_date=report_date, quarters=quarters, rows=data)
