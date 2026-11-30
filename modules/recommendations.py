import numpy as np
import pandas as pd

def generate_recommendations(
    df: pd.DataFrame,
    safety_buffer_pct: float = 0.30,
    target_cover_days: int = 30
) -> pd.DataFrame:
    """
    Vypočíta Safety Stock, Reorder Point a odporúčané objednávky.
    - safety_buffer_pct: bezpečnostná rezerva ako % dopytu počas dodacej lehoty (napr. 0.30 = 30 %)
    - target_cover_days: na koľko dní dopredu chceme mať po naskladnení pokrytý dopyt
    """
    result = df.copy()

    # Dopyt počas dodacej lehoty (Lead Time Demand)
    lead_time_demand = result["avg_daily_sales"] * result["lead_time_days"]

    # Bezpečnostná zásoba (Safety Stock)
    result["safety_stock"] = np.ceil(lead_time_demand * safety_buffer_pct)

    # Bod opätovného objednania (Reorder Point)
    result["reorder_point"] = np.ceil(lead_time_demand + result["safety_stock"])

    # Cieľový stav skladu (pokrytie na target_cover_days + bezpečnostná zásoba)
    target_stock = np.ceil((result["avg_daily_sales"] * target_cover_days) + result["safety_stock"])

    # Výpočet odporúčaného množstva na objednanie
    def calc_order_qty(row, tgt):
        if row["avg_daily_sales"] <= 0:
            return 0
        if row["stock_qty"] <= row["reorder_point"]:
            needed = max(0, tgt - row["stock_qty"])
            return int(max(needed, row["min_order_qty"]))
        return 0

    result["recommended_order_qty"] = [
        calc_order_qty(row, tgt)
        for (_, row), tgt in zip(result.iterrows(), target_stock)
    ]

    # Odhadovaná hodnota objednávky (€)
    result["order_cost"] = result["recommended_order_qty"] * result["unit_cost"]

    # Konkrétna akcia pre nákupcu
    def recommend_action(row):
        if row["recommended_order_qty"] > 0:
            return f"Objednať {row['recommended_order_qty']} ks"
        if row["stock_status"] == "Dead Stock":
            return "Dead Stock – zvážiť výpredaj / vyradenie"
        if row["stock_status"] == "Overstock (Nadmerná zásoba)":
            return "Pozastaviť nákup – nadmerná zásoba"
        return "Stav v poriadku"

    result["action"] = result.apply(recommend_action, axis=1)

    return result
