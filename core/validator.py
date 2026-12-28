from __future__ import annotations

from dataclasses import dataclass
import pandas as pd


@dataclass
class ValidationResult:
    missing_categories: list[str]
    zero_weight_categories: list[str]

    @property
    def is_clean(self) -> bool:
        return not self.missing_categories and not self.zero_weight_categories


def validate_weights(categories: pd.Series, weights_kg: dict[str, float]) -> ValidationResult:
    unique_cats = sorted({str(c).strip().upper() for c in categories.dropna()})
    missing = [c for c in unique_cats if c not in weights_kg or weights_kg[c] is None]
    zeros = [c for c in unique_cats if c in weights_kg and weights_kg[c] == 0]
    return ValidationResult(missing_categories=missing, zero_weight_categories=zeros)
