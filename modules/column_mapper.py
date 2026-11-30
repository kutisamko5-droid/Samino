import pandas as pd
import streamlit as st
from modules.data_validation import REQUIRED_COLUMNS

COLUMN_CONFIG = {
    "sku": {
        "label": "SKU / Kód produktu",
        "required": True,
        "aliases": ["sku", "kod", "kód", "kod_produktu", "kód položky", "artikl", "product_id", "id", "cislo"],
    },
    "product_name": {
        "label": "Názov produktu",
        "required": True,
        "aliases": ["product_name", "nazov", "názov", "nazov_produktu", "názov položky", "name", "produkt", "popis"],
    },
    "category": {
        "label": "Kategória",
        "required": False,
        "default": "Nezaradené",
        "aliases": ["category", "kategoria", "kategória", "skupina", "sortiment", "group"],
    },
    "stock_qty": {
        "label": "Stav skladu (ks)",
        "required": True,
        "aliases": ["stock_qty", "stav", "stav_skladu", "stav skladu", "mnozstvo", "množstvo", "qty", "quantity", "ks", "sklad"],
    },
    "unit_cost": {
        "label": "Obstarávacia cena (€/ks)",
        "required": True,
        "aliases": ["unit_cost", "cena", "nakupna_cena", "nákupná cena", "obstaravacia_cena", "cost", "price", "jednotkova_cena"],
    },
    "sales_30d": {
        "label": "Predaj za 30 dní (ks)",
        "required": False,
        "default": 0,
        "aliases": ["sales_30d", "predaj_30d", "predaj 30", "predaj_mesiac", "sales_month"],
    },
    "sales_90d": {
        "label": "Predaj za 90 dní (ks)",
        "required": True,
        "aliases": ["sales_90d", "predaj_90d", "predaj 90", "predaj", "predane", "predané", "sales", "vydaj", "výdaj"],
    },
    "last_sale_date": {
        "label": "Dátum posledného predaja",
        "required": False,
        "default": None,
        "aliases": ["last_sale_date", "posledny_predaj", "posledný predaj", "datum_predaja", "last_sale"],
    },
    "lead_time_days": {
        "label": "Dodacia lehota (dni)",
        "required": False,
        "default": 14,
        "aliases": ["lead_time_days", "lead_time", "dodacia_lehota", "dodacia lehota", "dodanie", "dni_dodania"],
    },
    "min_order_qty": {
        "label": "Min. objednávacie množstvo (MOQ)",
        "required": False,
        "default": 1,
        "aliases": ["min_order_qty", "moq", "min_objednavka", "min_mnozstvo", "balenie"],
    },
}

NONE_OPTION = "— Nemám tento stĺpec —"


def _guess_column(df_columns: list[str], aliases: list[str]) -> str | None:
    lower_map = {col.strip().lower(): col for col in df_columns}
    for alias in aliases:
        if alias in lower_map:
            return lower_map[alias]
    for col_lower, original_col in lower_map.items():
        for alias in aliases:
            if alias in col_lower:
                return original_col
    return None


def _build_mapped_df(raw_df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    mapped_df = pd.DataFrame()
    for target_col, cfg in COLUMN_CONFIG.items():
        source_col = mapping.get(target_col)
        if source_col is not None and source_col in raw_df.columns:
            mapped_df[target_col] = raw_df[source_col]
        else:
            mapped_df[target_col] = cfg.get("default", 0)
    return mapped_df


def apply_column_mapping(raw_df: pd.DataFrame) -> pd.DataFrame | None:
    # Ak súbor už má presné stĺpce StockPilotu, mapovanie netreba
    normalized_cols = [c.strip().lower() for c in raw_df.columns]
    if all(col in normalized_cols for col in REQUIRED_COLUMNS):
        return raw_df

    # Ak používateľ nahral iný súbor (iné stĺpce), resetuj potvrdenie
    current_cols = tuple(raw_df.columns)
    if st.session_state.get("last_mapped_cols") != current_cols:
        st.session_state["last_mapped_cols"] = current_cols
        st.session_state["mapping_confirmed"] = False
        st.session_state["saved_mapping"] = {}

    # Ak je mapovanie už potvrdené, skry formulár a vráť dáta
    if st.session_state.get("mapping_confirmed", False):
        if st.sidebar.button("⚙️ Upraviť mapovanie stĺpcov"):
            st.session_state["mapping_confirmed"] = False
            st.rerun()
        return _build_mapped_df(raw_df, st.session_state["saved_mapping"])

    # Inak zobraz formulár s tlačidlom na potvrdenie
    st.subheader("🔗 Mapovanie stĺpcov")
    st.info("Skontroluj priradenie stĺpcov a potvrď tlačidlom nižšie. Povinné polia sú označené hviezdičkou (*).")

    df_cols = list(raw_df.columns)
    options = [NONE_OPTION] + df_cols
    saved = st.session_state.get("saved_mapping", {})

    with st.form("column_mapping_form"):
        col_left, col_right = st.columns(2)
        mapping = {}

        for idx, (target_col, cfg) in enumerate(COLUMN_CONFIG.items()):
            container = col_left if idx % 2 == 0 else col_right
            default_col = saved.get(target_col) or _guess_column(df_cols, cfg["aliases"])
            default_idx = options.index(default_col) if default_col in options else 0

            label = f"{cfg['label']} *" if cfg["required"] else cfg["label"]
            selected = container.selectbox(label, options=options, index=default_idx)
            mapping[target_col] = None if selected == NONE_OPTION else selected

        submitted = st.form_submit_button("✅ Potvrdiť a spustiť analýzu", type="primary")

    if submitted:
        missing_required = [
            COLUMN_CONFIG[col]["label"]
            for col, cfg in COLUMN_CONFIG.items()
            if cfg["required"] and mapping[col] is None
        ]
        if missing_required:
            st.error(f"Chýbajú povinné stĺpce: {', '.join(missing_required)}")
            return None

        st.session_state["saved_mapping"] = mapping
        st.session_state["mapping_confirmed"] = True
        st.rerun()

    return None
