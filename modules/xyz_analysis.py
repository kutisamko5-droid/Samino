import numpy as np
import pandas as pd


def calculate_xyz_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Priradí produktom XYZ triedu podľa stability dopytu (30d vs. 90d priemer)
    a vytvorí kombinovanú triedu ABC-XYZ (napr. AX, BY, CZ).
    """
    df = df.copy()

    sales_90d = pd.to_numeric(df.get("sales_90d", 0), errors="coerce").fillna(0)
    abs_trend = pd.to_numeric(df.get("trend_pct", 0), errors="coerce").fillna(0).abs()

    conditions = [
        (sales_90d > 0) & (abs_trend <= 20),
        (sales_90d > 0) & (abs_trend <= 50),
    ]
    choices = ["X", "Y"]
    df["xyz_class"] = np.select(conditions, choices, default="Z")
    df["abc_xyz"] = df["abc_class"].astype(str) + df["xyz_class"].astype(str)

    return df