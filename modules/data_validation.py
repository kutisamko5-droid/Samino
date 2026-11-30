import pandas as pd

REQUIRED_COLUMNS = [
    "sku",
    "product_name",
    "category",
    "stock_qty",
    "unit_cost",
    "sales_30d",
    "sales_90d",
    "last_sale_date",
    "lead_time_days",
    "min_order_qty",
]

NUMERIC_COLUMNS = [
    "stock_qty",
    "unit_cost",
    "sales_30d",
    "sales_90d",
    "lead_time_days",
    "min_order_qty",
]

def validate_inventory_data(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], list[str]]:
    """
    Skontroluje a vyčistí skladové dáta.
    Vracia: (vyčistený DataFrame, zoznam kritických chýb, zoznam upozornení)
    """
    errors = []
    warnings = []
    clean_df = df.copy()

    # Normalizácia názvov stĺpcov (malé písmená, bez medzier navyše)
    clean_df.columns = [c.strip().lower() for c in clean_df.columns]

    # 1. Kontrola povinných stĺpcov
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in clean_df.columns]
    if missing_cols:
        errors.append(f"Chýbajú povinné stĺpce: {', '.join(missing_cols)}")
        return clean_df, errors, warnings

    # 2. Kontrola duplicitných SKU
    duplicate_skus = clean_df["sku"].duplicated().sum()
    if duplicate_skus > 0:
        warnings.append(f"Nájdených {duplicate_skus} duplicitných SKU kódov.")

    # 3. Prevod číselných stĺpcov a kontrola chýbajúcich hodnôt
    for col in NUMERIC_COLUMNS:
        clean_df[col] = pd.to_numeric(clean_df[col], errors="coerce")
        missing_count = clean_df[col].isna().sum()
        if missing_count > 0:
            warnings.append(f"Stĺpec '{col}' má {missing_count} chýbajúcich alebo nečíselných hodnôt (nahradené nulou).")
            clean_df[col] = clean_df[col].fillna(0)

    # 4. Prevod dátumu posledného predaja
    clean_df["last_sale_date"] = pd.to_datetime(clean_df["last_sale_date"], errors="coerce")

    # 5. Kontrola záporných hodnôt skladu alebo ceny
    if (clean_df["stock_qty"] < 0).any():
        warnings.append("Niektoré položky majú záporný stav skladu.")
    if (clean_df["unit_cost"] < 0).any():
        warnings.append("Niektoré položky majú zápornú obstarávaciu cenu.")

    return clean_df, errors, warnings
