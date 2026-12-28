from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import streamlit as st

from core.loader import load_clothing_report
from core.validator import validate_weights
from core.calculator import calculate_weights, summarize_by_country, breakdown_for_country
from exporters.hungary_nowi import HungaryNowiExporter
from exporters.generic_bdo import build_summary_xlsx_bytes

st.set_page_config(page_title="EPR / BDO — Odzież", layout="wide")
st.title("Raportowanie EPR / BDO — Odzież")

WEIGHTS_PATH = Path(__file__).parent / "config" / "weights_clothing.json"


@st.cache_data
def load_default_weights() -> dict[str, float]:
    with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


default_weights = load_default_weights()

with st.sidebar:
    st.header("Ustawienia")
    company_name = st.text_input("Nazwa firmy", value="Skalnik Sp. z o.o.")
    zero_negative = st.checkbox("Zeruj ujemne ilości / zwroty (jak w elektronice)", value=True)
    weights_override_file = st.file_uploader("Opcjonalny słownik wag (.json)", type=["json"])

weights_kg = dict(default_weights)
if weights_override_file is not None:
    weights_kg.update(json.loads(weights_override_file.getvalue().decode("utf-8")))

uploaded_file = st.file_uploader("Wgraj plik źródłowy (Raportowanie BDO - Odzież.xlsx)", type=["xlsx"])
if uploaded_file is None:
    st.info("Wgraj plik `Raportowanie BDO - Odzież.xlsx`, aby przeliczyć wagi i wygenerować raport dla Węgier.")
    st.stop()

loaded = load_clothing_report(uploaded_file.getvalue())
st.caption(f"Źródło: {loaded.report_date} | Wykryte kwartały: {', '.join(loaded.quarters)}")

validation = validate_weights(loaded.rows["category_clean"], weights_kg)
if not validation.is_clean:
    st.warning(
        f"Kategorie bez wagi w słowniku (liczone jako 0 kg do czasu uzupełnienia): "
        f"{', '.join(validation.missing_categories + validation.zero_weight_categories)}"
    )

selected_quarter = st.selectbox("Kwartał raportowy", loaded.quarters, index=len(loaded.quarters) - 1)

calc_df = calculate_weights(loaded.rows, loaded.quarters, weights_kg, zero_negative=zero_negative)
summary_df = summarize_by_country(calc_df, loaded.quarters)

col1, col2 = st.columns([2, 1])
with col1:
    st.subheader("Zbiorcze zestawienie wag [kg] — wszystkie rynki")
    st.dataframe(summary_df.round(3), use_container_width=True)

with col2:
    st.subheader("Węgry (.hu) — podgląd pod Nowi Consulting")
    hu_exporter = HungaryNowiExporter()
    hu_report = hu_exporter.build_dataframe(calc_df, selected_quarter, company_name=company_name)
    st.dataframe(hu_report, use_container_width=True)
    st.download_button(
        label="Pobierz raport Węgry (.xlsx)",
        data=hu_exporter.to_xlsx_bytes(calc_df, selected_quarter, company_name=company_name),
        file_name=f"wegry_epr_odziez_{selected_quarter.replace(', ', '_').replace(' ', '_')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

st.subheader(f"Rozbicie kategorii dla Węgier (.hu) — {selected_quarter}")
st.dataframe(breakdown_for_country(calc_df, ".hu", selected_quarter).round(3), use_container_width=True)

st.download_button(
    label="Pobierz zbiorczy raport wszystkich krajów (.xlsx)",
    data=build_summary_xlsx_bytes(summary_df, calc_df),
    file_name="epr_odziez_wszystkie_kraje.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
