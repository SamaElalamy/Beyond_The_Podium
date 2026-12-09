import streamlit as st

from core.config import PALETTE
from core.data_loader import load_all
from ui.theme import apply_theme
from core.analytics import apply_athlete_filters
from ui.charts_analytics import athlete_medal_timeline

apply_theme("Athlete_Discovery")

ath, fac, comp=load_all()

st.title("Athlete Discovery")
st.caption("Here where the magic starts in Beyond The Podium")

with st.sidebar:

    st.header("Athlete Discovery")
    search_query=st.text_input("Search By Athlete Name: ",placeholder="e.g: Ahmed Hossam")

    sports=st.multiselect(label="Sports",options=sorted(ath["sport"].unique().tolist()),default=[])

    governorates=st.multiselect(label="Governorates",options=sorted(ath["governorate"].unique().tolist()),default=[])

    levels=st.multiselect(label="Levels",options=sorted(ath["competition_level"].unique().tolist()),default=[])

    support_needs=st.multiselect(label="Support Needs",options=sorted(ath["support_need"].unique().tolist()),default=[])

    hidden_gems_only=st.toggle("Show Hidden Gems Only")

    filters={
        "search_query":search_query,
        "sports": sports,
        "governorates": governorates,
        "levels": levels,
        "support_needs": support_needs,
        "hidden_gems_only": hidden_gems_only
    }

filtered_ath=apply_athlete_filters(ath,filters)

if filtered_ath.empty:
    st.warning("No Athletes match these filters")
    st.stop()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Matching Athletes",len(filtered_ath))

with col2:
    st.metric("Total Medals",int(filtered_ath["total_medals"].sum()))

with col3:
    st.metric("Hidden Gems",int(((filtered_ath["visibility_level"] == "Low") & (filtered_ath["total_medals"] >= 3)).sum()))

st.dataframe(filtered_ath[["full_name","sport","governorate","competition_level","total_medals","support_need","visibility_level"]])
st.divider()

st.header("Athlete Profile Spotlight")
selected_name=st.selectbox(label="Select an Athlete",options=filtered_ath["full_name"].tolist())

selected_athlete_row=filtered_ath[filtered_ath["full_name"]==selected_name].iloc[0]

selected_athlete_comp=comp[comp["athlete_id"] == selected_athlete_row["athlete_id"]]

col_info,col_chart=st.columns([1,1.5])

with col_info:
    st.markdown(
        f"""
        <div style="
            background-color: #FDECEC;
            border: 1.5px solid {PALETTE['mint']};
            border-left: 8px solid {PALETTE['mint']};
            border-radius: 12px;
            padding: 20px;
            color: {PALETTE['navy']};
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
        ">
            <h3 style="margin-top: 0; color: {PALETTE['mint']};">
                {selected_athlete_row['full_name']}
            </h3>
            <p style="margin: 6px 0;"><strong>Sport:</strong> {selected_athlete_row['sport']}</p>
            <p style="margin: 6px 0;"><strong>Governorate:</strong> {selected_athlete_row['governorate']}</p>
            <p style="margin: 6px 0;"><strong>Competition Level:</strong> {selected_athlete_row['competition_level']}</p>
            <p style="margin: 6px 0;"><strong>Total Medals:</strong> {selected_athlete_row['total_medals']}</p>
            <p style="margin: 6px 0;"><strong>Support Need:</strong> {selected_athlete_row['support_need']}</p>
            <p style="margin: 6px 0 0 0;"><strong>Visibility Level:</strong> {selected_athlete_row['visibility_level']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

with col_chart:
    if selected_athlete_comp.empty:
        st.info("No competition history recorded")
    else:
        st.altair_chart(athlete_medal_timeline(selected_athlete_comp), use_container_width=True)

