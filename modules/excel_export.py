import io
import pandas as pd


def _auto_fit_columns(worksheet, df: pd.DataFrame) -> None:
    """Automaticky prispôsobí šírku stĺpcov podľa najdlhšieho textu."""
    for idx, col in enumerate(df.columns, start=1):
        max_len = len(str(col))
        if not df.empty:
            col_max = max(len(str(val)) for val in df[col].fillna(""))
            max_len = max(max_len, col_max)
        col_letter = worksheet.cell(row=1, column=idx).column_letter
        worksheet.column_dimensions[col_letter].width = min(max_len + 4, 42)


def build_excel_report(
    full_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    excess_df: pd.DataFrame,
) -> bytes:
    """Vygeneruje multi-sheet Excel (.xlsx) report do pamäte."""
    output = io.BytesIO()

    order_cols = [
        c for c in [
            "sku", "product_name", "abc_class", "demand_trend", "stock_qty",
            "reorder_point", "safety_stock", "lead_time_days",
            "recommended_order_qty", "order_cost"
        ] if c in orders_df.columns
    ]

    excess_cols = [
        c for c in [
            "sku", "product_name", "category", "stock_status",
            "stock_qty", "stock_value", "sales_90d", "action"
        ] if c in excess_df.columns
    ]

    overview_cols = [
        c for c in [
            "sku", "product_name", "category", "abc_class", "demand_trend",
            "trend_pct", "stock_status", "stock_qty", "stock_value",
            "sales_30d", "sales_90d", "days_of_supply", "annual_turnover"
        ] if c in full_df.columns
    ]

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        sheets = [
            ("Nakupny_plan", orders_df[order_cols]),
            ("Dead_a_Overstock", excess_df[excess_cols]),
            ("Kompletny_prehlad", full_df[overview_cols]),
        ]

        for sheet_name, sheet_df in sheets:
            sheet_df.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"  # Zmrazí hlavičku pri scrollovaní
            _auto_fit_columns(ws, sheet_df)

    return output.getvalue()