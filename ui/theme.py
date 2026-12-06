import altair as alt
import streamlit as st
from core.config import ASSETS_DIR, PALETTE


def _register_altair_theme():
    def btp_theme():
        return {
            "config": {
                "background": "transparent",  # عشان تندمج مع خلفية #FFF9F2
                "title": {"color": PALETTE["navy"], "fontSize": 15, "fontWeight": "bold"},
                "axis": {
                    "labelColor": PALETTE["navy"],
                    "titleColor": PALETTE["navy"],
                    "gridColor": "#E6DFD5",
                },
                "legend": {"labelColor": PALETTE["navy"], "titleColor": PALETTE["navy"]},
                "range": {
                    "category": [
                        PALETTE["orange"],
                        PALETTE["navy"],
                        PALETTE["mint"],
                        PALETTE["gold"],
                        PALETTE["blue"],
                    ]
                },
            }
        }

    alt.themes.register("btp_theme", btp_theme)
    alt.themes.enable("btp_theme")


def apply_theme(page_title="Beyond the Podium"):
    logo_path = ASSETS_DIR / "logo.png"
    icon = str(logo_path) if logo_path.exists() else "🏅"

    st.set_page_config(
        page_title=f"{page_title} | Beyond the Podium",
        page_icon=icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    _register_altair_theme()

    st.markdown(
        f"""
        <style>
            /* إبراز كروت اللاعبين باللون الأبيض فوق الخلفية الكريمي */
            [data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: #FFFFFF;
                border-radius: 10px;
            }}
            .btp-badge {{
                display: inline-block;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 600;
                margin-right: 6px;
            }}
            .badge-strong {{ background-color: {PALETTE["mint"]}; color: {PALETTE["navy"]}; }}
            .badge-potential {{ background-color: {PALETTE["gold"]}; color: {PALETTE["navy"]}; }}
            .badge-verified {{ background-color: #E3F2FD; color: {PALETTE["blue"]}; }}
            .badge-self {{ background-color: {PALETTE["beige_light"]}; color: {PALETTE["navy"]}; border: 1px solid {PALETTE["beige"]}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )