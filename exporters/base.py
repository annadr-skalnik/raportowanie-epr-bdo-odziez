from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class CountryExporter(ABC):
    country_code: str
    label: str

    @abstractmethod
    def build_dataframe(self, df: pd.DataFrame, quarter: str, company_name: str = "Skalnik Sp. z o.o.") -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def to_xlsx_bytes(self, df: pd.DataFrame, quarter: str, company_name: str = "Skalnik Sp. z o.o.") -> bytes:
        raise NotImplementedError
