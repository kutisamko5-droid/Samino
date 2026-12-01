import streamlit as st

BRAND_COLORS = ["#2563EB", "#0EA5E9", "#10B981", "#F59E0B", "#EF4444", "#64748B"]


def apply_custom_css() -> None:
    """Aplikuje moderný B2B SaaS dizajn pre celú aplikáciu."""
    st.markdown(
        """
        <style>
        /* Čistejší layout a odsadenie */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1320px;
        }

        /* Skrytie zbytočných ikoniek pri nadpisoch a pätičky */
        [data-testid="stHeaderActionElements"] { display: none; }
        footer { visibility: hidden; }

        /* Bočný panel */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
        }

        /* KPI karty (st.metric) */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.08);
        }
        div[data-testid="stMetricLabel"] > div {
            font-size: 0.85rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        div[data-testid="stMetricValue"] > div {
            font-size: 1.75rem;
            font-weight: 700;
            color: #0F172A;
        }

        /* Grafy a tabuľky v jemných kartách */
        div[data-testid="stPlotlyChart"],
        div[data-testid="stDataFrame"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 12px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }

        /* Tlačidlá */
        .stButton > button, .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 600;
            padding: 0.5rem 1.1rem;
        }

        /* Horný banner aplikácie */
        .sp-header {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
            padding: 24px 28px;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.12);
        }
        .sp-header h1 {
            color: #FFFFFF !important;
            margin: 0;
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }
        .sp-header p {
            color: #CBD5E1;
            margin: 6px 0 0 0;
            font-size: 0.98rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Vykreslí modernú tmavomodrú hlavičku StockPilot."""
    st.markdown(
        """
        <div class="sp-header">
            <h1>StockPilot</h1>
            <p>Inventory Intelligence &amp; Supply Chain Analytics pre veľkoobchod a distribúciu</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_chart(fig):
    """Zjednotí vzhľad všetkých Plotly grafov."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="sans-serif", color="#0F172A", size=13),
        title_font=dict(size=15, color="#0F172A"),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig