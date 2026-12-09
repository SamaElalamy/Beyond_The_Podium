import streamlit as st
import pandas as pd
from core import data_loader, matching
from core.auth import require_page
from core.sponsorships import (
    upsert_sponsorship_request,
    cancel_pending_request,
    get_sponsor_requests,
)
from ui.charts_matcher import build_athlete_breakdown_chart, build_top_matches_chart

user = require_page("sponsor_matcher")
ath, fac, comp = data_loader.load_all()


def _safe_int(val, default=0):
    num = pd.to_numeric(val, errors="coerce")
    return int(default) if pd.isna(num) else int(num)


def _safe_float(val, default=0.0):
    num = pd.to_numeric(val, errors="coerce")
    return float(default) if pd.isna(num) else float(num)


def _clean_text(val):
    s = str(val or "").strip()
    return "" if s.lower() in ("unknown", "nan", "none", "n/a") else s


def _render_athlete_profile_inline(ath_df: pd.DataFrame, athlete_id: str = "", author_name: str = ""):
    ath_row = pd.DataFrame()
    aid = str(athlete_id or "").strip()
    aname = str(author_name or "").strip()

    if aid and "athlete_id" in ath_df.columns:
        ath_row = ath_df[ath_df["athlete_id"].astype(str).str.strip() == aid]
    if ath_row.empty and aname and "full_name" in ath_df.columns:
        ath_row = ath_df[ath_df["full_name"].astype(str).str.strip().str.lower() == aname.lower()]

    if ath_row.empty:
        st.warning("Athlete profile details not found.")
        return

    athlete = ath_row.iloc[0].to_dict()
    resolved_aid = _clean_text(athlete.get("athlete_id", "")) or aid
    resolved_name = _clean_text(athlete.get("full_name", "")) or aname or "Athlete"

    with st.container(border=True):
        st.markdown(f"## {resolved_name}")
        sport_txt = _clean_text(athlete.get("sport", "")) or "N/A"
        disc_txt = _clean_text(athlete.get("discipline", ""))
        gov_txt = _clean_text(athlete.get("governorate", "")) or "Egypt"
        level_txt = _clean_text(athlete.get("competition_level", "")) or "N/A"
        ver_status = _clean_text(athlete.get("verification_status", "")) or "Self-Reported"
        vis_level = _clean_text(athlete.get("visibility_level", "")) or "Low"

        subtitle = f"**{sport_txt}**" + (f" ({disc_txt})" if disc_txt else "")
        st.markdown(f"{subtitle} · {gov_txt} · {level_txt}")
        st.caption(f"Athlete ID: `{resolved_aid or 'N/A'}` · Verification: `{ver_status}` · Visibility: `{vis_level}`")

        st.divider()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Age", _clean_text(athlete.get("age", "")) or "N/A")
        m2.metric("Years Competing", _safe_int(athlete.get("years_competing", 0)))
        m3.metric("Total Medals", _safe_int(athlete.get("total_medals", 0)))
        m4.metric("Support Need", _clean_text(athlete.get("support_need", "")) or "N/A")

        goal_val = _safe_float(athlete.get("funding_goal_egp", 0.0))
        raised_val = _safe_float(athlete.get("funding_raised_egp", 0.0))
        progress_pct = min(1.0, raised_val / goal_val) if goal_val > 0 else 0.0

        f_col1, f_col2 = st.columns(2)
        with f_col1:
            st.markdown("**Funding Progress (EGP)**")
            st.progress(progress_pct)
            st.caption(f"Raised: {raised_val:,.0f} EGP / Goal: {goal_val:,.0f} EGP ({progress_pct * 100:.0f}%)")
        with f_col2:
            upcoming_txt = _clean_text(athlete.get("upcoming_event", athlete.get("upcoming", ""))) or "Not specified"
            env_txt = _clean_text(athlete.get("training_environment", athlete.get("training_enviroment", ""))) or "Not specified"
            st.markdown(f"**Upcoming Event:** {upcoming_txt}")
            st.markdown(f"**Training Environment:** {env_txt}")

        story_txt = _clean_text(athlete.get("short_story", ""))
        if story_txt:
            st.markdown("**Athlete Story**")
            st.info(story_txt)


if st.session_state.get("matcher_viewing_athlete_id") or st.session_state.get("matcher_viewing_athlete_name"):
    if st.button("← Back to Matcher", key="back_to_matcher_btn",type="primary"):
        st.session_state.pop("matcher_viewing_athlete_id", None)
        st.session_state.pop("matcher_viewing_athlete_name", None)
        st.rerun()
    _render_athlete_profile_inline(
        ath_df=ath,
        athlete_id=st.session_state.get("matcher_viewing_athlete_id", ""),
        author_name=st.session_state.get("matcher_viewing_athlete_name", ""),
    )
    st.stop()

st.title("Sponsor Matcher")
st.caption("Filter athletes by sport, support type, budget, location, and competition level to find top matches.")

sport_options = ["All"] + [s for s in ath["sport"].dropna().astype(str).str.strip().unique().tolist() if s]
support_options = [s for s in ath["support_need"].dropna().astype(str).str.strip().unique().tolist() if s]
gov_options = ["All Egypt"] + [g for g in ath["governorate"].dropna().astype(str).str.strip().unique().tolist() if g]
level_options = ["All"] + [l for l in ath["competition_level"].dropna().astype(str).str.strip().unique().tolist() if l]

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
    apply_clicked = st.button("Apply Filters / Search", key="btn_apply_matcher", use_container_width=True,type="primary")
with col_reset:
    st.button("Reset Filters", key="btn_reset_matcher", on_click=reset_matcher_filters, use_container_width=True,type="primary")

selected_support = support_type if support_type else support_options

if "saved_results_df" not in st.session_state or apply_clicked:
    results_df = matching.rank_athletes(ath, sport, selected_support, budget, governorate, min_level)

    if sport != "All" and not results_df.empty:
        results_df = results_df[results_df["sport"] == sport]
    if not results_df.empty and selected_support:
        results_df = results_df[results_df["support_need"].isin(selected_support)]
    if governorate != "All Egypt" and not results_df.empty:
        results_df = results_df[results_df["governorate"] == governorate]

    st.session_state["saved_results_df"] = results_df.copy()
    st.session_state["matcher_results_df"] = results_df.copy()
    st.session_state["matcher_has_searched"] = True

results_df = st.session_state["saved_results_df"].copy()
sponsor_reqs_df = get_sponsor_requests(user.user_id)

if results_df is None or results_df.empty:
    st.warning("No results found.")
else:
    st.success(f"Found {len(results_df)} matching athletes.")
    cols = ["full_name", "sport", "age", "support_need", "governorate", "tier", "funding_gap_egp", "reasons"]
    available_cols = [c for c in cols if c in results_df.columns]
    st.dataframe(results_df[available_cols], use_container_width=True)

    default_limit = 10
    total_matches = len(results_df)
    st.session_state.setdefault("matcher_show_all", False)

    if total_matches > default_limit:
        if not st.session_state["matcher_show_all"]:
            st.caption(f"Showing top {default_limit} of {total_matches} matches for faster performance.")
            if st.button(f"Show All ({total_matches} Athletes)", key="btn_show_all_matches",type="primary"):
                st.session_state["matcher_show_all"] = True
                st.rerun()
            displayed_df = results_df.head(default_limit)
        else:
            st.caption(f"Showing all {total_matches} matches.")
            if st.button("Show Top 10 Only", key="btn_show_top10_matches",type="primary"):
                st.session_state["matcher_show_all"] = False
                st.rerun()
            displayed_df = results_df
    else:
        displayed_df = results_df

    for _, row in displayed_df.iterrows():
        ath_id_str = str(row.athlete_id).strip()
        existing_req = sponsor_reqs_df[
            (sponsor_reqs_df["athlete_id"].str.strip() == ath_id_str)
            & (sponsor_reqs_df["status"].str.strip().str.lower().isin(["pending", "accepted"]))
        ]
        has_active_req = not existing_req.empty
        req_record = existing_req.iloc[0].to_dict() if has_active_req else {}

        default_amt = (
            _safe_float(req_record.get("base_amount_egp"), _safe_float(row.funding_gap_egp))
            if has_active_req
            else _safe_float(row.funding_gap_egp)
        )
        default_fee = (
            str(req_record.get("fee_included", "False")).strip().lower() == "true"
            if has_active_req
            else False
        )

        with st.container(border=True):
            st.subheader(f"{row.full_name} — {row.score}% ({row.tier})")
            if st.button("View Athlete Profile", key=f"profile_{ath_id_str}",type="primary"):
                st.session_state["matcher_viewing_athlete_id"] = ath_id_str
                st.session_state["matcher_viewing_athlete_name"] = str(row.full_name).strip()
                st.rerun()

            st.caption(f"{row.sport} | {row.discipline} | Level: {row.competition_level} | Tier: {row.tier}")
            st.write(f"**Support Need:** {row.support_need} — **Funding Gap:** {_safe_float(row.funding_gap_egp):,.0f} EGP")

            with st.expander("Why this match?"):
                offer_amount = st.number_input(
                    "Sponsorship Amount (EGP)",
                    min_value=0.0,
                    value=default_amt,
                    step=1000.0,
                    key=f"amt_{ath_id_str}",
                )
                anti_circumvention = st.checkbox(
                    "Include Anti-Circumvention Fee (+8% Added on Top)",
                    value=default_fee,
                    key=f"fee_{ath_id_str}",
                )

                if anti_circumvention:
                    fee_amount = offer_amount * 0.08
                    total_amount = offer_amount + fee_amount
                    st.write(f"**Total Sponsorship:** {total_amount:,.2f} EGP")

                    if not has_active_req:
                        if st.button("Request Sponsorship", key=f"req_{ath_id_str}",type="primary"):
                            ok, msg = upsert_sponsorship_request(
                                sponsor_id=user.user_id,
                                sponsor_name=user.full_name,
                                athlete_id=ath_id_str,
                                athlete_name=str(row.full_name).strip(),
                                base_amount_egp=offer_amount,
                                fee_included=True,
                            )
                            if ok:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                    else:
                        status_val = str(req_record.get("status", "pending")).strip().lower()
                        saved_base = _safe_float(req_record.get("base_amount_egp"), offer_amount)
                        saved_total = _safe_float(req_record.get("total_amount_egp"), total_amount)
                        saved_fee = max(0.0, saved_total - saved_base)

                        st.success(
                            f"Sponsorship request ({status_val}) for **{row.full_name}** — "
                            f"Base: {saved_base:,.2f} EGP | 8% Fee: {saved_fee:,.2f} EGP | Total: **{saved_total:,.2f} EGP**"
                        )

                        b_upd, b_can = st.columns([1.5, 1.5])
                        with b_upd:
                            if status_val == "pending" and st.button("Update Offer", key=f"upd_{ath_id_str}",type="primary"):
                                ok, msg = upsert_sponsorship_request(
                                    sponsor_id=user.user_id,
                                    sponsor_name=user.full_name,
                                    athlete_id=ath_id_str,
                                    athlete_name=str(row.full_name).strip(),
                                    base_amount_egp=offer_amount,
                                    fee_included=True,
                                )
                                if ok:
                                    st.success(msg)
                                    st.rerun()
                        with b_can:
                            if status_val == "pending" and st.button("Cancel Request", key=f"cancel_{ath_id_str}",type="primary"):
                                ok, msg = cancel_pending_request(user.user_id, ath_id_str)
                                if ok:
                                    st.rerun()
                else:
                    if has_active_req:
                        status_val = str(req_record.get("status", "pending")).strip().lower()
                        saved_base = _safe_float(req_record.get("base_amount_egp"), offer_amount)
                        saved_total = _safe_float(req_record.get("total_amount_egp"), saved_base)
                        saved_fee = max(0.0, saved_total - saved_base)
                        st.info(
                            f"Active request ({status_val}) for **{row.full_name}** — "
                            f"Base: {saved_base:,.2f} EGP | 8% Fee: {saved_fee:,.2f} EGP | Total: **{saved_total:,.2f} EGP**. "
                            f"Check the +8% box above to modify or send a new request."
                        )

                st.write(row.reasons)

    active_sponsor_reqs = sponsor_reqs_df[
        sponsor_reqs_df["status"].str.strip().str.lower().isin(["pending", "accepted"])
    ].copy()

    if not active_sponsor_reqs.empty:
        st.divider()
        st.subheader("Sponsorship Shortlist (Sent Requests)")

        total_base_egp = 0.0
        total_with_fee_egp = 0.0
        shortlist_rows = []
        for _, r in active_sponsor_reqs.iterrows():
            b_amt = _safe_float(r.get("base_amount_egp"), 0.0)
            t_amt = _safe_float(r.get("total_amount_egp"), b_amt)
            has_f = str(r.get("fee_included", "False")).strip().lower() == "true"
            total_base_egp += b_amt
            total_with_fee_egp += t_amt
            shortlist_rows.append({
                "athlete_id": str(r.get("athlete_id", "")).strip(),
                "name": str(r.get("athlete_name", "")).strip(),
                "status": str(r.get("status", "pending")).strip(),
                "has_fee": has_f,
                "final_amt": t_amt,
            })

        s1, s2, s3 = st.columns(3)
        s1.metric("Requested Athletes", len(shortlist_rows))
        s2.metric("Base Offers Total", f"{total_base_egp:,.2f} EGP")
        s3.metric("Total w/ Fee (if active)", f"{total_with_fee_egp:,.2f} EGP")

        for item in shortlist_rows:
            c_name, c_info, c_amt, c_btn = st.columns([2.5, 2, 2, 1.2])
            with c_name:
                st.write(f"**{item['name']}**")
            with c_info:
                st.caption(f"Status: {item['status'].capitalize()}")
            with c_amt:
                fee_tag = " (+8%)" if item["has_fee"] else ""
                st.write(f"**{item['final_amt']:,.2f} EGP**{fee_tag}")
            with c_btn:
                if item["status"].lower() == "pending":
                    if st.button("Remove", key=f"shortlist_remove_{item['athlete_id']}",type="primary"):
                        ok, _ = cancel_pending_request(user.user_id, item["athlete_id"])
                        if ok:
                            st.rerun()

    csv_data = results_df[available_cols].to_csv(index=False).encode("utf-8")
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
        key="matcher_breakdown_athlete",
    )
    selected_row = results_df[results_df["full_name"] == selected_name].iloc[0]
    st.altair_chart(build_athlete_breakdown_chart(selected_row), use_container_width=True)
    top_chart = build_top_matches_chart(results_df)
    if top_chart is not None:
        st.altair_chart(top_chart, use_container_width=True)