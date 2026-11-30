import pandas as pd

def calculate_abc_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Priradí produktom ABC triedu podľa hodnoty predaja za posledných 90 dní."""
    result = df.copy()
    result["sales_value_90d"] = result["sales_90d"] * result["unit_cost"]

    result = result.sort_values(by="sales_value_90d", ascending=False).reset_index(drop=True)

    total_sales_value = result["sales_value_90d"].sum()
    if total_sales_value > 0:
        result["cumulative_pct"] = (result["sales_value_90d"].cumsum() / total_sales_value) * 100
    else:
        result["cumulative_pct"] = 100.0

    def assign_abc(pct):
        if pct <= 80:
            return "A"
        elif pct <= 95:
            return "B"
        return "C"

    result["abc_class"] = result["cumulative_pct"].apply(assign_abc)
    return result
