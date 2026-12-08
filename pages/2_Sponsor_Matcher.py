import streamlit as st
import pandas as pd
from core import data_loader, matching
from ui.charts_matcher import build_athlete_breakdown_chart, build_top_matches_chart
from core.auth import require_page
user = require_page("sponsor_matcher")
ath, fac, comp = data_loader.load_all()
st.title("Sponsor Matcher")
st.caption("Filter athletes by sport, support type, budget, location, and competition level to find top matches.")


sport_options = ["All"] + ath["sport"].dropna().unique().tolist()
support_options = ath["support_need"].dropna().unique().tolist()
gov_options = ["All Egypt"] + ath["governorate"].dropna().unique().tolist()
level_options = ["All"] + ath["competition_level"].dropna().unique().tolist()

sport = st.selectbox("Select a sport : ", sport_options, 0, key="f_sport")
support_type = st.multiselect("select support type : ", support_options, [], key="f_support")
budget = st.number_input("Select budget : ", 0, value=100000, step=5000, key="f_budget")
governorate = st.selectbox("Select governorate : ", gov_options, 0, key="f_governorate")
min_level = st.selectbox("Select min_level : ", level_options, 0, key="f_min_level")
def reset_matcher_filters():
    st.session_state["f_sport"] = "All"
    st.session_state["f_support"] = []
    st.session_state["f_budget"] = 100000
    st.session_state["f_governorate"] = "All Egypt"
    st.session_state["f_min_level"] = "All"
    st.session_state.pop("saved_results_df", None)
    st.session_state.pop("matcher_results_df", None)
    st.session_state["matcher_has_searched"] = False

col_apply, col_reset = st.columns([2, 1])
with col_apply:
    apply_clicked = st.button("Apply Filters / Search", key="btn_apply_matcher", use_container_width=True)
with col_reset:
    st.button("Reset Filters", key="btn_reset_matcher", on_click=reset_matcher_filters, use_container_width=True)

selected_support = support_type if support_type else support_options


if "saved_results_df" not in st.session_state or apply_clicked:
    results_df = matching.rank_athletes(ath, sport, selected_support, budget, governorate, min_level)

    if sport != "All" and not results_df.empty:
        results_df = results_df[results_df["sport"] == sport]
    if not results_df.empty:
        results_df = results_df[results_df["support_need"].isin(selected_support)]
    if governorate != "All Egypt" and not results_df.empty:
        results_df = results_df[results_df["governorate"] == governorate]
    st.session_state["saved_results_df"] = results_df.copy()
    st.session_state["matcher_results_df"] = results_df.copy()
    st.session_state["matcher_has_searched"] = True

results_df = st.session_state["saved_results_df"].copy()


if results_df is None or results_df.empty:
    st.warning("No results found.")
else:
    st.success(f"Found {len(results_df)} matching athletes.")
    cols = ["full_name", "sport", "age","support_need","governorate", "tier","funding_gap_egp", "reasons"]
    st.dataframe(results_df[cols], use_container_width=True)

    default_limit = 10
    total_matches = len(results_df)

    if "matcher_show_all" not in st.session_state:
        st.session_state["matcher_show_all"] = False

    if total_matches > default_limit:
        if not st.session_state["matcher_show_all"]:
            st.caption(f"Showing top {default_limit} of {total_matches} matches for faster performance.")
            if st.button(f"Show All ({total_matches} Athletes)", key="btn_show_all_matches"):
                st.session_state["matcher_show_all"] = True
                st.rerun()
            displayed_df = results_df.head(default_limit)
        else:
            st.caption(f"Showing all {total_matches} matches.")
            if st.button("Show Top 10 Only", key="btn_show_top10_matches"):
                st.session_state["matcher_show_all"] = False
                st.rerun()
            displayed_df = results_df
    else:
        displayed_df = results_df

    for _, row in displayed_df.iterrows():
        with st.container(border=True):
            st.subheader(f"{row.full_name} — {row.score}% ({row.tier})")
            if st.button("View Athlete Profile", key=f"profile_{row.athlete_id}"):
                st.session_state["selected_athlete_id"] = row.athlete_id
                st.session_state["profile_view_mode"] = "sponsor_viewer"
                st.switch_page("pages/1_Athlete_Discovery.py")
            st.caption(f"{row.sport} | {row.discipline} | Level: {row.competition_level} | Tier: {row.tier}")
            st.write(f"**Support Need:** {row.support_need} — **Funding Gap:** {row.funding_gap_egp:,.0f} EGP")
            with st.expander("Why this match?"):
                offer_amount = st.number_input(
                    "Sponsorship Amount (EGP)",
                    min_value=0.0,
                    value=float(row.funding_gap_egp),
                    step=1000.0,
                    key=f"amt_{row.athlete_id}",
                )
                anti_circumvention = st.checkbox(
                    "Include Anti-Circumvention Fee (+8% Added on Top)",
                    key=f"fee_{row.athlete_id}",
                )
                if anti_circumvention:
                    fee_amount = offer_amount * 0.08 if anti_circumvention else 0.0
                    total_amount = offer_amount + fee_amount
                    st.write(f"**Total Sponsorship:** {total_amount:,.2f} EGP")
                    req_key = f"requested_{row.athlete_id}"
                    if req_key not in st.session_state:
                        st.session_state[req_key] = False
                    if not st.session_state[req_key]:
                        if st.button("Request Sponsorship", key=f"req_{row.athlete_id}"):
                            st.session_state[req_key] = True
                            st.rerun()
                    else:
                        st.success(
                            f"Sponsorship request sent for **{row.full_name}** — Base: {offer_amount:,.2f} EGP | "
                            f"8% Fee: {fee_amount:,.2f} EGP | Total: **{total_amount:,.2f} EGP**"
                        )
                        if st.button("Cancel Request", key=f"cancel_{row.athlete_id}"):
                            st.session_state[req_key] = False
                            st.rerun()
                st.write(row.reasons)
    shortlist_items = []
    total_base_egp = 0.0
    total_with_fee_egp = 0.0
    for _, r in results_df.iterrows():
        if st.session_state.get(f"requested_{r.athlete_id}", False):
            base_amt = float(st.session_state.get(f"amt_{r.athlete_id}", r.funding_gap_egp))
            has_fee = bool(st.session_state.get(f"fee_{r.athlete_id}", False))
            final_amt = base_amt * 1.08 if has_fee else base_amt
            shortlist_items.append({
                "athlete_id": r.athlete_id,
                "name": r.full_name,
                "sport": r.sport,
                "tier": r.tier,
                "base_amt": base_amt,
                "has_fee": has_fee,
                "final_amt": final_amt,
            })
            total_base_egp += base_amt
            total_with_fee_egp += final_amt
    if shortlist_items:
        st.divider()
        st.subheader("Sponsorship Shortlist (Sent Requests)")
        s1, s2, s3 = st.columns(3)
        s1.metric("Requested Athletes", len(shortlist_items))
        s2.metric("Base Offers Total", f"{total_base_egp:,.2f} EGP")
        s3.metric("Total w/ Fee (if active)", f"{total_with_fee_egp:,.2f} EGP")
        for item in shortlist_items:
            c_name, c_info, c_amt, c_btn = st.columns([2.5, 2, 2, 1.2])
            with c_name:
                st.write(f"**{item['name']}**")
            with c_info:
                st.caption(f"{item['sport']} • {item['tier']}")
            with c_amt:
                fee_tag = " (+8%)" if item["has_fee"] else ""
                st.write(f"**{item['final_amt']:,.2f} EGP**{fee_tag}")
            with c_btn:
                if st.button("Remove", key=f"shortlist_remove_{item['athlete_id']}"):
                    st.session_state[f"requested_{item['athlete_id']}"] = False
                    st.rerun()

    csv_data = results_df[cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Matches (CSV)",
        data=csv_data,
        file_name="sponsor_matches.csv",
        mime="text/csv",
    )
    k1, k2, k3 = st.columns(3)
    k1.metric("Matches Found", len(results_df))
    k2.metric("Top Score", f"{results_df['score'].max():.1f}%")
    k3.metric("Strong Matches", int((results_df["tier"] == "Strong Match").sum()))
    selected_name = st.selectbox(
        "Select an athlete for score breakdown",
        results_df["full_name"].tolist(),
        key="matcher_breakdown_athlete"
    )
    selected_row = results_df[results_df["full_name"] == selected_name].iloc[0]
    st.altair_chart(build_athlete_breakdown_chart(selected_row), use_container_width=True)
    top_chart = build_top_matches_chart(results_df)
    if top_chart is not None:
        st.altair_chart(top_chart, use_container_width=True)