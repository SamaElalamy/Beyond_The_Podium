import pandas as pd
import streamlit as st
from core.config import DATA_DIR


@st.cache_data
def load_all():
    """Load and validate the 3 relational CSV datasets."""
    read_opts = {"keep_default_na": False, "na_values": [""]}

    ath = pd.read_csv(DATA_DIR / "athletes.csv", **read_opts)
    fac = pd.read_csv(DATA_DIR / "regional_facilities.csv", **read_opts)
    comp = pd.read_csv(DATA_DIR / "competitions_history.csv", **read_opts)
    # تعويض القيم الناقصة في athletes.csv قبل الفحص والحسابات
    for col in ath.columns:
        if col in ["funding_goal_egp", "funding_raised_egp", "age"]:
            ath[col] = pd.to_numeric(ath[col], errors="coerce").fillna(0)
        else:
            ath[col] = ath[col].replace("", pd.NA).fillna("Unknown")

    for col in fac.columns:
        fac[col] = fac[col].replace("", pd.NA).fillna("Unknown")

    # التأكد من سلامة الربط بين الجداول
    assert comp["athlete_id"].isin(ath["athlete_id"]).all(), "Invalid athlete_id in competitions_history.csv"
    assert ath.isna().sum().sum() == 0, "Missing values found in athletes.csv"
    assert fac.isna().sum().sum() == 0, "Missing values found in regional_facilities.csv"

    # أعمدة مساعدة جاهزة للواجهة والـ Matcher (مع حماية ضد القسمة على صفر)
    ath["funding_gap_egp"] = (ath["funding_goal_egp"] - ath["funding_raised_egp"]).clip(lower=0)
    ath["funding_pct"] = (
        ath["funding_raised_egp"] / ath["funding_goal_egp"].replace(0, pd.NA)
    ).fillna(0.0).clip(0.0, 1.0)

    return ath, fac, comp