import numpy as np
import pandas as pd


def calculate_demand_trend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Porovná predaj za posledných 30 dní s mesačným priemerom za posledných 90 dní.
    Pridá stĺpce 'trend_pct' (zmena v %) a 'demand_trend' (kategória trendu).
    """
    df = df.copy()

    sales_30d = pd.to_numeric(df.get("sales_30d", 0), errors="coerce").fillna(0)
    sales_90d = pd.to_numeric(df.get("sales_90d", 0), errors="coerce").fillna(0)
    avg_monthly_90d = sales_90d / 3.0

    # Výpočet percentuálnej zmeny
    df["trend_pct"] = np.where(
        avg_monthly_90d > 0,
        ((sales_30d - avg_monthly_90d) / avg_monthly_90d) * 100,
        np.where(sales_30d > 0, 100.0, 0.0),
    )

    # Klasifikácia trendu
    conditions = [
        (avg_monthly_90d == 0) & (sales_30d == 0),
        (avg_monthly_90d == 0) & (sales_30d > 0),
        df["trend_pct"] >= 20,
        df["trend_pct"] <= -20,
    ]
    choices = [
        "⏸️ Bez predaja",
        "🚀 Nový dopyt",
        "📈 Rastúci",
        "📉 Klesajúci",
    ]
    df["demand_trend"] = np.select(conditions, choices, default="➡️ Stabilný")

    return df