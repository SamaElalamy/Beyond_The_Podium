import streamlit as st

from core.config import K_MIN
from core.data_loader import load_all
from ui.theme import apply_theme

from core.privacy import suppress_small_cells,roll_up_to_region,prepare_anonymized_export
from core.analytics import build_gap_table,get_top_underserved,generate_insights

from ui.charts_analytics import gap_heatmap, athletes_vs_facilities_chart

apply_theme("Underserved Area Heatmap")

ath, fac, comp=load_all()

st.title("Underserved Areas & Infrastructure Gap")
st.info(
    f"**Privacy-by-Design (Decision-Maker View):** All figures are strictly aggregated and anonymized. "
    f"To prevent individual athlete re-identification, we enforce **K-Anonymity (k ≥ {K_MIN})** — "
    f"any cell with fewer than {K_MIN} athletes is automatically masked as **`<{K_MIN}`** across charts, tables, and DaaS exports, "
    f"with zero personal identifiers (names, IDs, or contacts) included."
)

filter_1,filter_2=st.columns(2)

with filter_2:
    all_sports = sorted(fac["sport"].unique().tolist())
    selected_sports = st.multiselect(label="Choose Sport:", options=all_sports, default=all_sports)
    if not selected_sports:
        st.warning("No sports selected")
        st.stop()

with filter_1:
    view_level = st.radio(horizontal=True, label="Choose filtration options",
                          options=["Governorate x Sport", "Region x Sport"])


gap = build_gap_table(ath, fac)
filtered_gap=gap[gap["sport"].isin(selected_sports)]
if view_level=="Region x Sport":
    grouped_df=roll_up_to_region(filtered_gap)
    group_col="region"
else:
    grouped_df=filtered_gap
    group_col = "governorate"

safe_df=suppress_small_cells(grouped_df,k=K_MIN)


col1,col2,col3,col4 = st.columns(4)

top_1 = get_top_underserved(safe_df, n=1).iloc[0]
zero_fac_count = len(safe_df[(safe_df["facilities_count"] == 0) & (safe_df["athlete_count"] > 0)])

col1.metric(label="Highest underserved Region",value=top_1[group_col],delta=f"{top_1['sport']} (Gap: {top_1['underserved_gap_score']})")

col2.metric(label="Total Number of Athletes",value=int(safe_df["athlete_count"].sum()))

col3.metric(label="Total Facilities",value=int(safe_df["facilities_count"].sum()))

col4.metric(label="Zero-Facility Hotspots",value=zero_fac_count)

st.altair_chart(gap_heatmap(safe_df,y_col=group_col),use_container_width=True)

st.altair_chart(athletes_vs_facilities_chart(safe_df,group_col),use_container_width=True)

col_table, col_insights = st.columns([1.2, 1])

with col_table:
    top_5=get_top_underserved(safe_df, n=5)
    st.dataframe(
        prepare_anonymized_export(top_5),
        use_container_width=True,
        hide_index=True)

with col_insights:
    for insight in generate_insights(safe_df, group_col=group_col):
        st.markdown(f"- {insight}")

st.divider()
csv_bytes = prepare_anonymized_export(safe_df).to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Anonymized DaaS Report (CSV)",
    data=csv_bytes,
    file_name=f"gap_report_{group_col}.csv",
    mime="text/csv",
    type="primary"
)

