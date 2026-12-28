from __future__ import annotations

from io import BytesIO
import pandas as pd
from exporters.base import CountryExporter

HUNGARY_CLOTHING_CODE = "20111015"


class HungaryNowiExporter(CountryExporter):
    country_code = ".hu"
    label = "Węgry (Nowi Consulting — kod 20111015)"

    def build_dataframe(self, df: pd.DataFrame, quarter: str, company_name: str = "Skalnik Sp. z o.o.") -> pd.DataFrame:
        hu_df = df[df["country"] == self.country_code]
        total_kg = float(hu_df[f"{quarter}__kg"].sum())
        total_qty = float(hu_df[f"{quarter}__qty"].sum())
        return pd.DataFrame(
            [
                {
                    "Firma": company_name,
                    "Kraj": "Węgry (.hu)",
                    "Kwartał": quarter,
                    "Opis": "Odzież",
                    "Kod KF": HUNGARY_CLOTHING_CODE,
                    "Ilość [szt.]": round(total_qty, 0),
                    "Ilości [kg]": round(total_kg, 3),
                }
            ]
        )

    def to_xlsx_bytes(self, df: pd.DataFrame, quarter: str, company_name: str = "Skalnik Sp. z o.o.") -> bytes:
        report_df = self.build_dataframe(df, quarter, company_name)
        buf = BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            report_df.to_excel(writer, index=False, sheet_name="Wegry_EPR")
        return buf.getvalue()
