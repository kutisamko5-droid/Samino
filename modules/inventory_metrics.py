import numpy as np
import pandas as pd

def calculate_inventory_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Vypočíta kľúčové skladové a finančné ukazovatele pre každé SKU."""
    result = df.copy()

    # Hodnota zásob (€)
    result["stock_value"] = result["stock_qty"] * result["unit_cost"]

    # Priemerný denný predaj (z posledných 90 dní)
    result["avg_daily_sales"] = result["sales_90d"] / 90.0

    # Dni zásob (Days of Supply / DIO) – na koľko dní vystačí aktuálny sklad
    result["days_of_supply"] = np.where(
        result["avg_daily_sales"] > 0,
        result["stock_qty"] / result["avg_daily_sales"],
        np.nan
    )

    # Odhadovaná ročná obrátkovosť (Annualized Turnover)
    annual_sales_qty = result["sales_90d"] * 4
    result["annual_turnover"] = np.where(
        result["stock_qty"] > 0,
        annual_sales_qty / result["stock_qty"],
        0.0
    )

    # Klasifikácia stavu zásob
    def classify_status(row):
        if row["sales_90d"] == 0 and row["stock_qty"] > 0:
            return "Dead Stock"
        if pd.notna(row["days_of_supply"]) and row["days_of_supply"] < row["lead_time_days"]:
            return "Low Stock (Riziko výpadku)"
        if pd.notna(row["days_of_supply"]) and row["days_of_supply"] > 180:
            return "Overstock (Nadmerná zásoba)"
        return "Healthy"

    result["stock_status"] = result.apply(classify_status, axis=1)

    return result
