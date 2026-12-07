import streamlit as st
from core.data_loader import load_all
from ui.theme import apply_theme
from ui.components import kpi_row, athlete_card

# 1. اختبار الثيم والـ Sidebar
apply_theme("Home")
st.sidebar.header("Beyond the Podium")
st.sidebar.caption("Stage 0 Foundation Test")

# 2. اختبار قراءة الداتا
ath, fac, comp = load_all()

st.title("Beyond the Podium")
st.caption("Every talent deserves to be seen.")

# 3. اختبار الـ KPI Row
kpi_row([
    ("Athletes", len(ath)),
    ("Governorates", ath["governorate"].nunique()),
    ("Sports", ath["sport"].nunique()),
    ("Competitions", len(comp)),
])

st.divider()

# 4. اختبار كارت اللاعب (عمار سنبل)
st.subheader("Spotlight Athlete Test")
ammar = ath.loc[ath["athlete_id"] == "ATH_001"].iloc[0]

if athlete_card(ammar, score=94.5, tier="Strong Match", key_prefix="home_test"):
    st.success(f"Selected: {ammar['full_name']} ({ammar['athlete_id']})")