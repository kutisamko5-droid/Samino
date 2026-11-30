import numpy as np
import pandas as pd


def calculate_roi_simulation(
    df: pd.DataFrame,
    discount_pct: float = 0.30,
    liquidation_rate: float = 0.60,
    gross_margin_pct: float = 0.25,
    carrying_cost_pct: float = 0.20,
) -> dict:
    """
    Vypočíta finančný dopad optimalizácie zásob:
    - uvoľnenú hotovosť z Dead/Overstocku,
    - ročnú úsporu na nákladoch držania zásob,
    - ohrozené tržby a maržu pri položkách s rizikom výpadku.
    """
    data = df.copy()

    # 1. Dead Stock & Overstock (uvoľnenie kapitálu)
    excess_mask = data["stock_status"].isin(["Dead Stock", "Overstock (Nadmerná zásoba)"])
    excess_value = float(data.loc[excess_mask, "stock_value"].sum())

    liquidated_stock_value = excess_value * liquidation_rate
    cash_recovered = liquidated_stock_value * (1.0 - discount_pct)
    annual_carrying_savings = liquidated_stock_value * carrying_cost_pct

    # 2. Riziko výpadku (ohrozené tržby počas dodacej lehoty)
    low_stock_df = data[data["stock_status"] == "Low Stock (Riziko výpadku)"].copy()

    if not low_stock_df.empty:
        stock_qty = pd.to_numeric(low_stock_df["stock_qty"], errors="coerce").fillna(0)
        stock_val = pd.to_numeric(low_stock_df["stock_value"], errors="coerce").fillna(0)
        unit_cost = np.where(stock_qty > 0, stock_val / stock_qty, 0.0)

        daily_sales = pd.to_numeric(low_stock_df["sales_90d"], errors="coerce").fillna(0) / 90.0
        dos = pd.to_numeric(low_stock_df["days_of_supply"], errors="coerce").fillna(0)
        lead_time = pd.to_numeric(low_stock_df.get("lead_time_days", 14), errors="coerce").fillna(14)

        missing_days = np.maximum(0, lead_time - dos)
        lost_units = daily_sales * missing_days
        lost_cogs = lost_units * unit_cost

        # Prepočet nákladov na predajnú cenu (tržby) podľa hrubej marže
        margin_factor = max(1.0 - gross_margin_pct, 0.05)
        at_risk_revenue = float((lost_cogs / margin_factor).sum())
        at_risk_profit = at_risk_revenue * gross_margin_pct
    else:
        at_risk_revenue = 0.0
        at_risk_profit = 0.0

    total_financial_impact = cash_recovered + annual_carrying_savings + at_risk_profit

    return {
        "excess_value": excess_value,
        "cash_recovered": cash_recovered,
        "annual_carrying_savings": annual_carrying_savings,
        "at_risk_revenue": at_risk_revenue,
        "at_risk_profit": at_risk_profit,
        "total_financial_impact": total_financial_impact,
    }