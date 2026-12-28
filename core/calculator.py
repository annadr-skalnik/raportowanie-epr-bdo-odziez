from __future__ import annotations

import pandas as pd


def calculate_weights(
    rows: pd.DataFrame,
    quarters: list[str],
    weights_kg: dict[str, float],
    zero_negative: bool = True,
) -> pd.DataFrame:
    df = rows.copy()
    df["weight_kg"] = df["category_clean"].map(lambda c: float(weights_kg.get(c, 0.0) or 0.0))

    for q in quarters:
        qty = pd.to_numeric(df[q], errors="coerce").fillna(0.0)
        if zero_negative:
            qty = qty.clip(lower=0.0)
        df[f"{q}__qty"] = qty
        df[f"{q}__kg"] = qty * df["weight_kg"]

    return df


def summarize_by_country(df: pd.DataFrame, quarters: list[str]) -> pd.DataFrame:
    kg_cols = [f"{q}__kg" for q in quarters]
    summary = df.groupby("country", as_index=True)[kg_cols].sum()
    summary.columns = quarters
    return summary.sort_index()


def breakdown_for_country(df: pd.DataFrame, country: str, quarter: str) -> pd.DataFrame:
    sub = df[df["country"] == country].copy()
    grouped = (
        sub.groupby("category_clean", as_index=False)[[f"{quarter}__qty", f"{quarter}__kg"]]
        .sum()
        .rename(columns={"category_clean": "Kategoria", f"{quarter}__qty": "Ilość [szt.]", f"{quarter}__kg": "Waga [kg]"})
    )
    return grouped.sort_values("Kategoria")
