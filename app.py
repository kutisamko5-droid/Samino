import streamlit as st
import pandas as pd
import plotly.express as px
from modules.column_mapper import apply_column_mapping
from modules.recommendations import generate_recommendations
from modules.data_loader import load_inventory_file, load_sample_data
from modules.data_validation import validate_inventory_data
from modules.inventory_metrics import calculate_inventory_metrics
from modules.abc_analysis import calculate_abc_analysis
from modules.demand_trend import calculate_demand_trend
from modules.xyz_analysis import calculate_xyz_analysis
from modules.excel_export import build_excel_report
from modules.roi_simulator import calculate_roi_simulation
from modules.ui_styles import (
    apply_custom_css,
    render_header,
    style_plotly_chart,
    BRAND_COLORS,
)

# Nastavenie aplikácie
st.set_page_config(
    page_title="StockPilot | Inventory Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Aplikácia moderného B2B dizajnu a hlavičky
apply_custom_css()
render_header()

# Bočný panel – navigácia a nahrávanie dát
st.sidebar.markdown("### 🧭 Navigácia")
page = st.sidebar.radio(
    "Sekcia",
    ["Inventory Overview", "Stock Analysis", "Recommendations", "Cashflow & ROI"],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown("### 📂 Skladové dáta")
uploaded_file = st.sidebar.file_uploader(
    "Nahraj CSV alebo Excel",
    type=["csv", "xlsx", "xls"],
)
use_sample = st.sidebar.checkbox(
    "Použiť testovacie dáta (sample_inventory.csv)",
    value=True,
)

# Načítanie dát
raw_df = None
if uploaded_file is not None:
    try:
        raw_df = load_inventory_file(uploaded_file)
    except Exception as e:
        st.error(f"Chyba pri načítaní súboru: {e}")
elif use_sample:
    try:
        raw_df = load_sample_data()
    except FileNotFoundError:
        st.warning("Súbor `data/sample_inventory.csv` neexistuje. Vytvor ho alebo nahraj vlastný súbor.")

# Spracovanie a zobrazenie
if raw_df is None:
    st.info("Nahraj CSV alebo Excel súbor v bočnom paneli, alebo zaškrtni testovacie dáta.")
else:
    mapped_df = apply_column_mapping(raw_df)
    if mapped_df is None:
        st.stop()

    df, errors, warnings = validate_inventory_data(mapped_df)
    if errors:
        for err in errors:
            st.error(err)
    else:
        for warn in warnings:
            st.warning(warn)

        # Výpočet metrík, ABC/XYZ analýzy a trendu dopytu
        df = calculate_inventory_metrics(df)
        df = calculate_abc_analysis(df)
        df = calculate_demand_trend(df)
        df = calculate_xyz_analysis(df)

        if page == "Inventory Overview":
            total_value = df["stock_value"].sum()
            total_skus = df["sku"].nunique()
            low_stock_count = (df["stock_status"] == "Low Stock (Riziko výpadku)").sum()
            dead_stock_value = df.loc[df["stock_status"] == "Dead Stock", "stock_value"].sum()

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Hodnota zásob", f"€{total_value:,.2f}")
            col2.metric("Počet produktov (SKU)", f"{total_skus:,}")
            col3.metric("Riziko výpadku (SKU)", f"{low_stock_count:,}")
            col4.metric("Dead Stock", f"€{dead_stock_value:,.2f}")

            st.markdown("### 📋 Prehľad skladových položiek")
            st.dataframe(df, width="stretch")

        elif page == "Stock Analysis":
            st.markdown("### 📊 Analýza zásob a ABC/XYZ klasifikácia")

            # Grafy vedľa seba
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                cat_df = df.groupby("category", as_index=False)["stock_value"].sum()
                fig_cat = px.bar(
                    cat_df,
                    x="category",
                    y="stock_value",
                    title="Hodnota zásob podľa kategórie (€)",
                    labels={"category": "Kategória", "stock_value": "Hodnota (€)"},
                    text_auto=".2s",
                    color_discrete_sequence=[BRAND_COLORS[0]],
                )
                st.plotly_chart(style_plotly_chart(fig_cat), width="stretch")

            with chart_col2:
                status_df = df.groupby("stock_status", as_index=False)["stock_value"].sum()
                fig_status = px.pie(
                    status_df,
                    names="stock_status",
                    values="stock_value",
                    title="Rozloženie kapitálu podľa stavu zásob",
                    hole=0.45,
                    color_discrete_sequence=BRAND_COLORS,
                )
                st.plotly_chart(style_plotly_chart(fig_status), width="stretch")

            st.divider()

            # ABC / XYZ 3x3 Matica
            st.markdown("### 🧩 ABC / XYZ Matica (Hodnota vs. Stabilita dopytu)")
            matrix_counts = pd.crosstab(df["abc_class"], df["xyz_class"]).reindex(
                index=["A", "B", "C"], columns=["X", "Y", "Z"], fill_value=0
            )
            fig_matrix = px.imshow(
                matrix_counts,
                text_auto=True,
                color_continuous_scale="Blues",
                labels={
                    "x": "XYZ (Stabilita dopytu)",
                    "y": "ABC (Hodnota zásob)",
                    "color": "Počet SKU",
                },
                title="Počet produktov (SKU) v jednotlivých segmentoch",
            )
            st.plotly_chart(style_plotly_chart(fig_matrix), width="stretch")
            st.caption("AX = kľúčové stabilné produkty | CZ = nízka hodnota, chaotický predaj (kandidát na vyradenie)")

            st.divider()

            # Filter podľa ABC triedy a stavu zásob
            filter_col1, filter_col2 = st.columns(2)
            selected_abc = filter_col1.multiselect(
                "Filtrovať podľa ABC triedy",
                options=["A", "B", "C"],
                default=["A", "B", "C"],
            )
            selected_status = filter_col2.multiselect(
                "Filtrovať podľa stavu zásob",
                options=df["stock_status"].unique().tolist(),
                default=df["stock_status"].unique().tolist(),
            )

            filtered_df = df[
                (df["abc_class"].isin(selected_abc)) &
                (df["stock_status"].isin(selected_status))
            ]

            display_cols = [
                "sku", "product_name", "category", "abc_class", "abc_xyz", "demand_trend", "trend_pct",
                "stock_status", "stock_qty", "stock_value", "sales_90d", "days_of_supply", "annual_turnover"
            ]
            st.dataframe(
                filtered_df[display_cols].style.format(
                    {
                        "trend_pct": "{:+.1f}%",
                        "stock_value": "€{:,.2f}",
                        "days_of_supply": "{:.1f} dní",
                        "annual_turnover": "{:.2f}x",
                    },
                    na_rep="∞",
                ),
                width="stretch",
            )

        elif page == "Recommendations":
            st.markdown("### 🎯 Inteligentné odporúčania a nákupný plán")

            # Parametre simulácie
            sim_col1, sim_col2 = st.columns(2)
            safety_pct = sim_col1.slider(
                "Bezpečnostná rezerva (Safety Stock % z dodacej lehoty)",
                min_value=10, max_value=100, value=30, step=5,
            ) / 100.0
            cover_days = sim_col2.slider(
                "Cieľové pokrytie skladu po objednaní (dni)",
                min_value=14, max_value=90, value=30, step=5,
            )

            rec_df = generate_recommendations(
                df,
                safety_buffer_pct=safety_pct,
                target_cover_days=cover_days,
            )

            orders_df = rec_df[rec_df["recommended_order_qty"] > 0].copy()
            excess_df = rec_df[
                rec_df["stock_status"].isin(["Dead Stock", "Overstock (Nadmerná zásoba)"])
            ].copy()

            # KPI karty pre odporúčania
            k1, k2, k3 = st.columns(3)
            k1.metric("Položky na objednanie", f"{len(orders_df)} SKU")
            k2.metric("Odhadovaná cena objednávky", f"€{orders_df['order_cost'].sum():,.2f}")
            k3.metric("Kapitál v Dead / Overstock", f"€{excess_df['stock_value'].sum():,.2f}")

            st.divider()

            # Export kompletného Excel reportu
            excel_data = build_excel_report(rec_df, orders_df, excess_df)
            st.download_button(
                label="📊 Stiahnuť kompletný Excel report (.xlsx)",
                data=excel_data,
                file_name="StockPilot_Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
            )

            st.divider()

            # 1. Nákupný plán
            st.markdown("### 🛒 Odporúčané objednávky")
            if orders_df.empty:
                st.success("Aktuálne netreba nič doobjednávať.")
            else:
                order_cols = [
                    "sku", "product_name", "abc_class", "demand_trend", "stock_qty",
                    "reorder_point", "safety_stock", "lead_time_days",
                    "recommended_order_qty", "order_cost"
                ]
                st.dataframe(
                    orders_df[order_cols].style.format(
                        {
                            "reorder_point": "{:.0f}",
                            "safety_stock": "{:.0f}",
                            "order_cost": "€{:,.2f}",
                        }
                    ),
                    width="stretch",
                )

                # Export objednávky do CSV
                csv_export = orders_df[order_cols].to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Stiahnuť nákupný plán (CSV)",
                    data=csv_export,
                    file_name="stockpilot_purchase_order.csv",
                    mime="text/csv",
                )

            st.divider()

            # 2. Rizikové a nadmerné zásoby
            st.markdown("### ⚠️ Nadmerné zásoby a Dead Stock (uvoľnenie kapitálu)")
            if excess_df.empty:
                st.success("Žiadne nadmerné ani neobrátkové zásoby.")
            else:
                excess_cols = [
                    "sku", "product_name", "category", "stock_status",
                    "stock_qty", "stock_value", "sales_90d", "action"
                ]
                st.dataframe(
                    excess_df[excess_cols].style.format(
                        {
                            "stock_value": "€{:,.2f}",
                        }
                    ),
                    width="stretch",
                )

        elif page == "Cashflow & ROI":
            st.markdown("### 💰 Cashflow & ROI Simulátor")
            st.caption("Modeluj, koľko hotovosti vie firma uvoľniť zo skladu a aké tržby riskuje pri výpadkoch.")

            c1, c2 = st.columns(2)
            discount_pct = c1.slider("Zľava pri výpredaji Dead/Overstocku (%)", 0, 70, 30, 5) / 100.0
            liquidation_rate = c2.slider("Odhadovaná úspešnosť výpredaja (%)", 10, 100, 60, 5) / 100.0

            c3, c4 = st.columns(2)
            gross_margin_pct = c3.slider("Priemerná hrubá marža firmy (%)", 5, 70, 25, 5) / 100.0
            carrying_cost_pct = c4.slider("Ročné náklady na držanie zásob (%)", 5, 35, 20, 5) / 100.0

            roi = calculate_roi_simulation(
                df,
                discount_pct=discount_pct,
                liquidation_rate=liquidation_rate,
                gross_margin_pct=gross_margin_pct,
                carrying_cost_pct=carrying_cost_pct,
            )

            st.divider()

            # Hlavné finančné KPI
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Uvoľnená hotovosť (Cash)", f"€{roi['cash_recovered']:,.2f}")
            m2.metric("Ročná úspora na skladovaní", f"€{roi['annual_carrying_savings']:,.2f}")
            m3.metric("Ohrozené tržby (výpadky)", f"€{roi['at_risk_revenue']:,.2f}")
            m4.metric("Celkový finančný prínos", f"€{roi['total_financial_impact']:,.2f}")

            st.divider()

            # Graf finančného dopadu
            impact_df = pd.DataFrame(
                {
                    "Zdroj prínosu": [
                        "Uvoľnená hotovosť (výpredaj)",
                        "Úspora na skladovaní (rok)",
                        "Zachránený zisk (prevencia výpadkov)",
                    ],
                    "Suma (€)": [
                        roi["cash_recovered"],
                        roi["annual_carrying_savings"],
                        roi["at_risk_profit"],
                    ],
                }
            )
            fig_roi = px.bar(
                impact_df,
                x="Zdroj prínosu",
                y="Suma (€)",
                text_auto=".2s",
                title="Odhadovaný finančný dopad optimalizácie zásob (€)",
                color="Zdroj prínosu",
                color_discrete_sequence=[BRAND_COLORS[0], BRAND_COLORS[2], BRAND_COLORS[3]],
            )
            fig_roi.update_layout(showlegend=False)
            st.plotly_chart(style_plotly_chart(fig_roi), width="stretch")