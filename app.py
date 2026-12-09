import streamlit as st
from core.data_loader import load_all
from core.auth import (
    init_auth_state,
    login_user,
    register_user,
    logout_user,
    apply_role_navigation,
    update_user_profile,
    complete_athlete_profile
)
import os
import pandas as pd
from ui.theme import apply_theme
from ui.components import kpi_row, athlete_card
from core.community import get_user_posts,create_post,get_other_athletes_posts,add_post_cheer,get_post_cheers,get_community_feed_posts
from core.sponsorships import get_athlete_requests, accept_single_sponsorship_offer
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    from core.config import DATA_DIR as _CONFIG_DATA_DIR
    DATA_DIR = os.fspath(_CONFIG_DATA_DIR)
except Exception:
    DATA_DIR = os.path.join(BASE_DIR, "data")

REQUESTS_CSV = os.path.join(DATA_DIR, "sponsorship_requests.csv")
ATHLETES_CSV = os.path.join(DATA_DIR, "athletes.csv")

egypt_governorates = [
    "Cairo", "Giza", "Alexandria", "Dakahlia", "Red Sea", "Beheira",
    "Fayoum", "Gharbia", "Ismailia", "Menofia", "Minya", "Qalyubia",
    "New Valley", "Suez", "Aswan", "Assiut", "Beni Suef", "Port Said",
    "Damietta", "Sharqia", "South Sinai", "Kafr El Sheikh", "Matrouh",
    "Luxor", "Qena", "North Sinai", "Sohag",
]

sports_list = ["Boxing", "Table Tennis", "Wushu Kung Fu", "Weightlifting", "Athletics"]

apply_theme("Home")
init_auth_state()
st.session_state.setdefault("auth_mode", "Login")
def safe_int(val, default=0, min_val=None, max_val=None):
    num = pd.to_numeric(val, errors="coerce")
    res = int(default) if pd.isna(num) else int(num)
    if min_val is not None:
        res = max(min_val, res)
    if max_val is not None:
        res = min(max_val, res)
    return res


def safe_float(val, default=0.0, min_val=None):
    num = pd.to_numeric(val, errors="coerce")
    res = float(default) if pd.isna(num) else float(num)
    if min_val is not None:
        res = max(float(min_val), res)
    return res


def clean_text_field(val):
    s = str(val or "").strip()
    return "" if s.lower() in ("unknown", "nan", "none", "n/a") else s
def safe_int(val, default=0, min_val=None, max_val=None):
    num = pd.to_numeric(val, errors="coerce")
    if pd.isna(num):
        res = int(default)
    else:
        res = int(num)
    if min_val is not None:
        res = max(min_val, res)
    if max_val is not None:
        res = min(max_val, res)
    return res


def safe_float(val, default=0.0, min_val=None):
    num = pd.to_numeric(val, errors="coerce")
    if pd.isna(num):
        res = float(default)
    else:
        res = float(num)
    if min_val is not None:
        res = max(float(min_val), res)
    return res

def _sync_auth_mode():
    st.session_state["auth_mode"] = st.session_state["account_access_radio"]

if not st.session_state["authenticated"]:
    st.markdown("<style>[data-testid='stSidebar'] {display: none;}</style>", unsafe_allow_html=True)
    if st.session_state.pop("force_login_next_run", False):
        st.session_state["auth_mode"] = "Login"
        st.session_state["account_access_radio"] = "Login"
    st.title("Beyond the Podium")
    st.caption("Every talent deserves to be seen.")
    default_idx = 0 if st.session_state["auth_mode"] == "Login" else 1

    auth_mode = st.radio(
        "Account Access",
        ["Login", "Sign Up"],
        index=0 if st.session_state["auth_mode"] == "Login" else 1,
        horizontal=True,
        key="account_access_radio",
        on_change=_sync_auth_mode,
    )

    if auth_mode == "Login":
        if st.session_state.get("signup_success_msg"):
            st.success(st.session_state.pop("signup_success_msg"))

        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            if submitted:
                ok, msg, _ = login_user(email, password)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    else:
        role_choice = st.radio(
            "Register as",
            ["Athlete", "Sponsor","fan"],
            horizontal=True,
            key="signup_role_selector",
        )

        if role_choice == "Athlete":
            with st.form("athlete_signup_form"):
                st.subheader("Athlete Registration")
                full_name = st.text_input("Full Name")
                email = st.text_input("Email", key="ath_email")
                password = st.text_input("Password", type="password", key="ath_pass")
                st.caption("Password must be 8+ chars with uppercase, lowercase, number, and symbol.")
                phone = st.text_input("Phone Number", key="ath_phone")
                gov = st.selectbox("Governorate", egypt_governorates, key="ath_gov")

                col1, col2, col3 = st.columns(3)
                with col1:
                    age = st.number_input("Age", min_value=10, max_value=60, value=18, step=1)
                with col2:
                    sport = st.selectbox("Sport", sports_list)
                with col3:
                    gender = st.selectbox("Gender", ["Male", "Female"])

                submitted = st.form_submit_button("Create Athlete Account")
                if submitted:
                    ok, msg, _ = register_user(
                        full_name=full_name,
                        email=email,
                        password=password,
                        role="athlete",
                        phone_number=phone,
                        age=str(age),
                        sport=sport,
                        gender=gender,
                        governorate=gov,
                    )
                    if ok:
                        st.session_state["signup_success_msg"] = msg
                        st.session_state["force_login_next_run"] = True
                        st.rerun()
                    else:
                        st.error(msg)
        elif role_choice == "fan":
            with st.form("fan_signup_form"):
                st.subheader("Fan Registration")
                full_name = st.text_input("Full Name")
                email = st.text_input("Email", key="fan_email")
                password = st.text_input("Password", type="password", key="fan_pass")
                st.caption("Password must be 8+ chars with uppercase, lowercase, number, and symbol.")
                phone = st.text_input("Phone Number", key="fan_phone")
                gov = st.selectbox("Governorate", egypt_governorates, key="fan_gov")

                col1, col2, col3 = st.columns(3)
                with col1:
                    age = st.number_input("Age", min_value=10, max_value=60, value=18, step=1)
                with col2:
                    sport = st.selectbox("Favourite Sport", sports_list)
                with col3:
                    gender = st.selectbox("Gender", ["Male", "Female"])

                submitted = st.form_submit_button("Create Fan Account")
                if submitted:
                    ok, msg, _ = register_user(
                        full_name=full_name,
                        email=email,
                        password=password,
                        role="fan",
                        phone_number=phone,
                        age=str(age),
                        sport=sport,
                        gender=gender,
                        governorate=gov,
                    )
                    if ok:
                        st.session_state["signup_success_msg"] = msg
                        st.session_state["force_login_next_run"] = True
                        st.rerun()
                    else:
                        st.error(msg)


        else:
            with st.form("sponsor_signup_form"):
                st.subheader("Sponsor / Company Registration")
                company_name = st.text_input("Company / Organization Name")
                email = st.text_input("Work Email", key="sp_email")
                password = st.text_input("Password", type="password", key="sp_pass")
                st.caption("Password must be 8+ chars with uppercase, lowercase, number, and symbol.")
                phone = st.text_input("Phone Number", key="sp_phone")
                gov = st.selectbox("Governorate", egypt_governorates, key="sp_gov")

                submitted = st.form_submit_button("Create Sponsor Account")
                if submitted:
                    ok, msg, _ = register_user(
                        full_name=company_name,
                        email=email,
                        password=password,
                        role="sponsor",
                        phone_number=phone,
                        governorate=gov,
                    )
                    if ok:
                        st.session_state["signup_success_msg"] = msg
                        st.session_state["force_login_next_run"] = True
                        st.rerun()
                    else:
                        st.error(msg)

    st.stop()
def render_athlete_public_profile(ath_df: pd.DataFrame, athlete_id: str = "", author_name: str = "",current_user_id: str = ""):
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
    resolved_aid = clean_text_field(athlete.get("athlete_id", ""))
    resolved_name = clean_text_field(athlete.get("full_name", "")) or aname or "Athlete"

    with st.container(border=True):
        top_col, btn_col = st.columns([4, 1])
        with top_col:
            st.markdown(f"## {resolved_name}")
            sport_txt = clean_text_field(athlete.get("sport", "")) or "N/A"
            disc_txt = clean_text_field(athlete.get("discipline", ""))
            gov_txt = clean_text_field(athlete.get("governorate", "")) or "Egypt"
            level_txt = clean_text_field(athlete.get("competition_level", "")) or "N/A"
            ver_status = clean_text_field(athlete.get("verification_status", "")) or "unverified"
            vis_level = clean_text_field(athlete.get("visibility_level", "")) or "Low"

            subtitle = f"**{sport_txt}**" + (f" ({disc_txt})" if disc_txt else "")
            st.markdown(f"{subtitle} · {gov_txt} · {level_txt}")
            st.caption(f"Verification: `{ver_status}` · Visibility: `{vis_level}`")

        with btn_col:
            if st.button("✖ Close Profile", key=f"close_profile_{resolved_aid}_{resolved_name}",type="primary"):
                st.session_state.pop("viewing_athlete_id", None)
                st.session_state.pop("viewing_athlete_name", None)
                st.rerun()

        st.divider()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Age", clean_text_field(athlete.get("age", "")) or "N/A")
        m2.metric("Years Competing", safe_int(athlete.get("years_competing", 0)))
        m3.metric("Total Medals", safe_int(athlete.get("total_medals", 0)))
        m4.metric("Support Need", clean_text_field(athlete.get("support_need", "")) or "N/A")

        goal_val = safe_float(athlete.get("funding_goal_egp", 0.0))
        raised_val = safe_float(athlete.get("funding_raised_egp", 0.0))
        progress_pct = min(1.0, raised_val / goal_val) if goal_val > 0 else 0.0

        f_col1, f_col2 = st.columns(2)
        with f_col1:
            st.markdown("**Funding Progress (EGP)**")
            st.progress(progress_pct)
            st.caption(f"Raised: {raised_val:,.0f} EGP / Goal: {goal_val:,.0f} EGP ({progress_pct * 100:.0f}%)")
        with f_col2:
            upcoming_txt = clean_text_field(athlete.get("upcoming_event", athlete.get("upcoming", ""))) or "Not specified"
            env_txt = clean_text_field(athlete.get("training_enviroment", athlete.get("training_environment", ""))) or "Not specified"
            st.markdown(f"**Upcoming Event:** {upcoming_txt}")
            st.markdown(f"**Training Environment:** {env_txt}")

        story_txt = clean_text_field(athlete.get("short_story", ""))
        if story_txt:
            st.markdown("**Athlete Story**")
            st.info(story_txt)

        st.divider()
        st.markdown(f"### {resolved_name}'s Posts")

        athlete_posts = pd.DataFrame()
        if os.path.exists("data/users.csv") and resolved_aid:
            users_df = pd.read_csv("data/users.csv", dtype=str, encoding="utf-8").fillna("")
            if "athlete_id" in users_df.columns and "user_id" in users_df.columns:
                u_match = users_df[users_df["athlete_id"].str.strip() == resolved_aid]
                if not u_match.empty:
                    target_uid = u_match.iloc[0]["user_id"].strip()
                    athlete_posts = get_user_posts(target_uid)

        if athlete_posts.empty and os.path.exists("data/posts.csv"):
            all_posts = pd.read_csv("data/posts.csv", dtype=str, encoding="utf-8").fillna("")
            if "author_name" in all_posts.columns:
                athlete_posts = all_posts[
                    all_posts["author_name"].str.strip().str.lower() == resolved_name.lower()
                ]
                if "created_at" in athlete_posts.columns:
                    athlete_posts = athlete_posts.sort_values(by="created_at", ascending=False)

        if athlete_posts.empty:
            st.info("This athlete hasn't published any posts yet.")
        else:
            for idx, p in enumerate(athlete_posts.to_dict("records")):
                with st.container(border=True):
                    st.caption(p.get("created_at", ""))
                    st.write(p.get("content", ""))

                    p_id = str(p.get("post_id", f"{resolved_name}_{p.get('created_at', '')}")).strip()
                    cheers_count = get_post_cheers(p_id)

                    btn_col, count_col = st.columns([1.2, 4])
                    with btn_col:
                        if st.button("👏 Cheer", key=f"cheer_ath_prof_{resolved_aid}_{idx}_{p_id}",type="primary"):
                            if current_user_id:
                                ok, _ = add_post_cheer(p_id, current_user_id)
                                if ok:
                                    st.rerun()
                            else:
                                st.warning("Please log in to cheer.")
                    with count_col:
                        st.caption(f"Cheers: {cheers_count}")

def render_sponsor_public_profile(sponsor_id: str = "", author_name: str = "",current_user_id: str = ""):

    sid = str(sponsor_id or "").strip()
    sname = str(author_name or "").strip()

    sponsor_info = {}
    if os.path.exists("data/users.csv"):
        users_df = pd.read_csv("data/users.csv", dtype=str, encoding="utf-8").fillna("")
        if "role" in users_df.columns:
            sponsors_df = users_df[users_df["role"].astype(str).str.strip().str.lower() == "sponsor"]
        else:
            sponsors_df = users_df

        match = pd.DataFrame()
        if sid and "user_id" in sponsors_df.columns:
            match = sponsors_df[sponsors_df["user_id"].astype(str).str.strip() == sid]
        if match.empty and sname and "full_name" in sponsors_df.columns:
            match = sponsors_df[sponsors_df["full_name"].astype(str).str.strip().str.lower() == sname.lower()]

        if not match.empty:
            sponsor_info = match.iloc[0].to_dict()

    resolved_sid = clean_text_field(sponsor_info.get("user_id", "")) or sid
    resolved_name = clean_text_field(sponsor_info.get("full_name", "")) or sname or "Sponsor"
    resolved_gov = clean_text_field(sponsor_info.get("governorate", "")) or "Egypt"
    resolved_email = clean_text_field(sponsor_info.get("email", "")) or "N/A"

    with st.container(border=True):
        st.markdown(f"## {resolved_name}")
        st.markdown(f"**Sponsor / Organization** · {resolved_gov}")
        st.divider()

        c1, c2, c3 = st.columns(3)
        c1.metric("Sponsor ID", resolved_sid or "N/A")
        c2.metric("Governorate", resolved_gov)
        c3.metric("Contact Email", resolved_email)


        st.divider()
        st.markdown(f"### {resolved_name}'s Posts")

        sponsor_posts = pd.DataFrame()
        if resolved_sid:
            sponsor_posts = get_user_posts(resolved_sid)

        if sponsor_posts.empty and os.path.exists("data/posts.csv"):
            all_posts = pd.read_csv("data/posts.csv", dtype=str, encoding="utf-8").fillna("")
            if "author_name" in all_posts.columns:
                sponsor_posts = all_posts[
                    all_posts["author_name"].astype(str).str.strip().str.lower() == resolved_name.lower()
                ]
                if "created_at" in sponsor_posts.columns:
                    sponsor_posts = sponsor_posts.sort_values(by="created_at", ascending=False)

        if sponsor_posts.empty:
            st.info("This company hasn't published any posts yet.")
        else:
            for idx, p in enumerate(sponsor_posts.to_dict("records")):
                with st.container(border=True):
                    st.caption(p.get("created_at", ""))
                    st.write(p.get("content", ""))

                    p_id = str(p.get("post_id", f"{resolved_name}_{p.get('created_at', '')}")).strip()
                    cheers_count = get_post_cheers(p_id)

                    btn_col, count_col = st.columns([1.2, 4])
                    with btn_col:
                        if st.button("👏 Cheer", key=f"cheer_sp_prof_{resolved_sid}_{idx}_{p_id}",type="primary"):
                            if current_user_id:
                                ok, _ = add_post_cheer(p_id, current_user_id)
                                if ok:
                                    st.rerun()
                            else:
                                st.warning("Please log in to cheer.")
                    with count_col:
                        st.caption(f"Cheers: {cheers_count}")
def render_champion_story_cards(cards_dir: str = "assets/champion_cards"):
    st.subheader("Champion Stories")
    st.caption("Inspiring stories from well-known athletes.")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    search_roots = [base_dir, os.path.dirname(base_dir)]

    resolved_dir = None
    for root in search_roots:
        for current_root, dirs, _ in os.walk(root):
            if "champion_cards" in dirs:
                resolved_dir = os.path.join(current_root, "champion_cards")
                break
        if resolved_dir:
            break

    if not resolved_dir:
        st.info(f"Add champion story card images inside `{cards_dir}` to display them here.")
        return

    valid_exts = (".png", ".jpg", ".jpeg", ".webp")
    image_files = sorted([
        f for f in os.listdir(resolved_dir)
        if os.path.isfile(os.path.join(resolved_dir, f)) and f.lower().endswith(valid_exts)
    ])

    if not image_files:
        st.info("No champion story card images found yet.")
        return

    total_cards = len(image_files)
    st.session_state.setdefault("champion_card_idx", 0)
    idx = max(0, min(int(st.session_state["champion_card_idx"]), total_cards - 1))
    st.session_state["champion_card_idx"] = idx

    fname = image_files[idx]
    img_path = os.path.join(resolved_dir, fname)
    title = os.path.splitext(fname)[0].replace("_", " ").replace("-", " ").title()

    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        with st.container(border=True):
            st.image(img_path, use_container_width=True)
            st.caption(f"{title}  ({idx + 1} / {total_cards})")

        prev_col, info_col, next_col = st.columns([1.5, 2, 1.5])
        with prev_col:
            if st.button("← Previous", key="champion_card_prev", disabled=(idx == 0), use_container_width=True,type="primary"):
                st.session_state["champion_card_idx"] = max(0, idx - 1)
                st.rerun()
        with info_col:
            st.markdown(
                f"<div style='text-align:center; padding-top:0.4rem;'>Card {idx + 1} of {total_cards}</div>",
                unsafe_allow_html=True,
            )
        with next_col:
            if st.button("Next →", key="champion_card_next", disabled=(idx >= total_cards - 1), use_container_width=True,type="primary"):
                st.session_state["champion_card_idx"] = min(total_cards - 1, idx + 1)
                st.rerun()
def render_funding_progress_widget(raised_egp: float, goal_egp: float, title: str = "Funding Progress (EGP)"):
    raised = max(0.0, float(raised_egp or 0.0))
    goal = max(0.0, float(goal_egp or 0.0))
    remaining = max(0.0, goal - raised)

    st.markdown(f"**{title}**")
    if goal > 0:
        pct = min(1.0, raised / goal)
        pct_display = (raised / goal) * 100.0
        st.progress(pct)
        st.caption(
            f"Raised: {raised:,.0f} EGP / Goal: {goal:,.0f} EGP ({pct_display:.0f}%) "
            f"· Remaining: **{remaining:,.0f} EGP**"
        )
    else:
        st.progress(0.0)
        st.caption(f"Raised: {raised:,.0f} EGP / Goal not set yet")
def home_page():
    ath, fac, comp = load_all()
    user = st.session_state["current_user"]

    st.title("Beyond the Podium")
    st.caption("Every talent deserves to be seen.")

    kpi_row([
        ("Athletes", len(ath)),
        ("Governorates", ath["governorate"].nunique()),
        ("Sports", ath["sport"].nunique()),
        ("Competitions", len(comp)),
    ])

    st.divider()

    if user.role == "sponsor":
        if st.session_state.get("viewing_athlete_id") or st.session_state.get("viewing_athlete_name"):
            if st.button("← Back", key="back_to_sponsor_home_from_profile",type="primary"):
                st.session_state.pop("viewing_athlete_id", None)
                st.session_state.pop("viewing_athlete_name", None)
                st.rerun()

            render_athlete_public_profile(
                ath_df=ath,
                athlete_id=st.session_state.get("viewing_athlete_id", ""),
                author_name=st.session_state.get("viewing_athlete_name", ""),
                current_user_id=user.user_id,
            )
            return
        if st.session_state.get("viewing_sponsor_id") or st.session_state.get("viewing_sponsor_name"):
            if st.button("← Back to Feed", key="back_to_sponsor_feed_from_company",type="primary"):
                st.session_state.pop("viewing_sponsor_id", None)
                st.session_state.pop("viewing_sponsor_name", None)
                st.rerun()

            render_sponsor_public_profile(
                sponsor_id=st.session_state.get("viewing_sponsor_id", ""),
                author_name=st.session_state.get("viewing_sponsor_name", ""),
                current_user_id=user.user_id,
            )
            return


        st.subheader(f"Welcome, {user.full_name}")
        tab_account, tab_feed = st.tabs(["Account", "Community Feed"])

        with tab_account:
            st.markdown("### Company Account Details")
            c1, c2, c3 = st.columns(3)
            c1.metric("Sponsor ID", getattr(user, "user_id", "") or "N/A")
            c2.metric("Company", user.full_name or "N/A")
            c3.metric("Governorate", getattr(user, "governorate", "") or "N/A")

            st.write(f"**Work Email:** {getattr(user, 'email', '') or 'N/A'}")

            st.divider()
            st.markdown("### Edit Company Account")
            with st.form("edit_sponsor_account_form"):
                company_name = st.text_input("Company / Organization Name", value=user.full_name)
                phone = st.text_input("Phone Number", value=getattr(user, "phone_number", ""))
                gov_idx = (
                    egypt_governorates.index(user.governorate)
                    if getattr(user, "governorate", "") in egypt_governorates
                    else 0
                )
                gov = st.selectbox("Governorate", egypt_governorates, index=gov_idx)

                if st.form_submit_button("Save Changes"):
                    ok, msg, _ = update_user_profile(
                        user_id=user.user_id,
                        full_name=company_name,
                        phone_number=phone,
                        governorate=gov,
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.divider()
            st.markdown("### Create a Post on Company Account")
            with st.form("sponsor_create_post_form", clear_on_submit=True):
                post_content = st.text_area(
                    "Post Content",
                    placeholder="Share sponsorship opportunities, athlete announcements, or company updates...",
                    height=90,
                )
                if st.form_submit_button("Publish Post"):
                    ok, msg = create_post(user, post_content)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.markdown("### My Company Posts")
            my_posts = get_user_posts(user.user_id)
            if my_posts.empty:
                st.info("Your company hasn't published any posts yet.")
            else:
                for _, post in my_posts.iterrows():
                    with st.container(border=True):
                        st.caption(post["created_at"])
                        st.write(post["content"])

        with tab_feed:
            st.markdown("### Athletes & Sponsors Feed")
            f1, f2, f3 = st.columns(3)
            with f1:
                role_filter = st.selectbox(
                    "Account Type",
                    ["All (Athletes & Sponsors)", "Athletes Only", "Sponsors Only"],
                    key="sponsor_feed_role",
                )
            with f2:
                selected_sport = st.selectbox("Sport", ["All"] + sports_list, key="sponsor_feed_sport")
            with f3:
                selected_gov = st.selectbox("Governorate", ["All"] + egypt_governorates, key="sponsor_feed_gov")

            if role_filter == "Athletes Only":
                roles_to_show = ["athlete"]
            elif role_filter == "Sponsors Only":
                roles_to_show = ["sponsor"]
            else:
                roles_to_show = ["athlete", "sponsor"]

            feed_posts = get_community_feed_posts(
                current_user_id=user.user_id,
                allowed_roles=roles_to_show,
                sport=selected_sport,
                governorate=selected_gov,
            )

            if feed_posts.empty:
                st.info("No posts match the selected filters yet.")
            else:
                for _, post in feed_posts.iterrows():
                    with st.container(border=True):
                        raw_role = str(post.get("role", "")).strip().lower()
                        meta_sport = str(post.get("sport", "")).strip()
                        meta_gov = str(post.get("governorate", "")).strip() or "Egypt"

                        is_athlete_post = (raw_role == "athlete") or (
                                not raw_role and bool(meta_sport)
                        )

                        badge = "🏢 Sponsor" if raw_role == "sponsor" else f"🏃 Athlete · {meta_sport or 'Sport'}"
                        st.markdown(f"**{post['author_name']}** · *{badge}* · {meta_gov}")
                        st.caption(post["created_at"])
                        st.write(post["content"])

                        post_id_val = str(
                            post.get("post_id", f"{post.get('author_name', '')}_{post.get('created_at', '')}")
                        ).strip()
                        cheers_count = get_post_cheers(post_id_val)

                        btn_col, prof_col, count_col = st.columns([1.2, 1.8, 3])
                        with btn_col:
                            if st.button("👏 Cheer", key=f"cheer_btn_sponsor_{post.name}_{post_id_val}",type="primary"):
                                ok, _ = add_post_cheer(post_id_val, user.user_id)
                                if ok:
                                    st.rerun()
                        with prof_col:
                            if is_athlete_post:
                                if st.button("View Profile", key=f"view_prof_sponsor_{post.name}_{post_id_val}",type="primary"):
                                    st.session_state["viewing_athlete_id"] = str(post.get("athlete_id", "")).strip()
                                    st.session_state["viewing_athlete_name"] = str(post.get("author_name", "")).strip()
                                    st.rerun()
                            elif raw_role == "sponsor":
                                if st.button("View Company", key=f"view_comp_sponsor_{post.name}_{post_id_val}",type="primary"):
                                    st.session_state["viewing_sponsor_id"] = str(post.get("user_id", "")).strip()
                                    st.session_state["viewing_sponsor_name"] = str(post.get("author_name", "")).strip()
                                    st.rerun()
                        with count_col:
                            st.caption(f"Cheers: {cheers_count}")


    if user.role == "fan":
        if st.session_state.get("viewing_athlete_id") or st.session_state.get("viewing_athlete_name"):
            if st.button("← Back to Feed", key="back_to_fan_feed_from_profile",type="primary"):
                st.session_state.pop("viewing_athlete_id", None)
                st.session_state.pop("viewing_athlete_name", None)
                st.rerun()

            render_athlete_public_profile(
                ath_df=ath,
                athlete_id=st.session_state.get("viewing_athlete_id", ""),
                author_name=st.session_state.get("viewing_athlete_name", ""),
                current_user_id=user.user_id,
            )
            return
        if st.session_state.get("viewing_sponsor_id") or st.session_state.get("viewing_sponsor_name"):
            if st.button("← Back to Feed", key=f"back_to_{user.role}_feed_from_company",type="primary"):
                st.session_state.pop("viewing_sponsor_id", None)
                st.session_state.pop("viewing_sponsor_name", None)
                st.rerun()

            render_sponsor_public_profile(
                sponsor_id=st.session_state.get("viewing_sponsor_id", ""),
                author_name=st.session_state.get("viewing_sponsor_name", ""),
                current_user_id=user.user_id,
            )
            return

        st.subheader(f"Welcome, {user.full_name}")
        tab_account, tab_feed = st.tabs(["Account", "Athletes Feed"])
        with tab_account:
            st.markdown("### My Account Details")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("User ID", getattr(user, "user_id", "") or "N/A")
            c2.metric("Governorate", getattr(user, "governorate", "") or "N/A")
            c3.metric("Age", getattr(user, "age", "") or "N/A")
            c4.metric("Favourite Sport", getattr(user, "sport", "") or "N/A")

            st.write(f"**Full Name:** {user.full_name}")
            st.write(f"**Gender:** {getattr(user, 'gender', '') or 'N/A'}")
            st.divider()
            st.markdown("### Edit Account")
            with st.form("edit_fan_account_form"):
                full_name = st.text_input("Full Name", value=user.full_name)
                phone = st.text_input("Phone Number", value=getattr(user, "phone_number", ""))
                gov_idx = (
                    egypt_governorates.index(user.governorate)
                    if getattr(user, "governorate", "") in egypt_governorates
                    else 0
                )
                gov = st.selectbox("Governorate", egypt_governorates, index=gov_idx)

                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    age_val = int(getattr(user, "age", "") or 18)
                    age_val = max(10, min(60, age_val))
                    age = st.number_input("Age", min_value=10, max_value=60, value=age_val, step=1)
                with col_b:
                    sport_idx = (
                        sports_list.index(user.sport)
                        if getattr(user, "sport", "") in sports_list
                        else 0
                    )
                    sport = st.selectbox("Sport", sports_list, index=sport_idx)
                with col_c:
                    genders = ["Male", "Female"]
                    gender_idx = (
                        genders.index(user.gender)
                        if getattr(user, "gender", "") in genders
                        else 0
                    )
                    gender = st.selectbox("Gender", genders, index=gender_idx)

                if st.form_submit_button("Save Changes"):
                    ok, msg, _ = update_user_profile(
                        user_id=user.user_id,
                        full_name=full_name,
                        phone_number=phone,
                        governorate=gov,
                        age=str(age),
                        sport=sport,
                        gender=gender,
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.divider()

            st.markdown("### Create a Post on My Account")
            with st.form("account_create_post_form", clear_on_submit=True):
                post_content = st.text_area(
                    "Post Content",
                    placeholder="Write an update about your training, match, or goal...",
                    height=90,
                )
                if st.form_submit_button("Publish Post"):
                    ok, msg = create_post(user, post_content)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.markdown("### My Posts")
            my_posts = get_user_posts(user.user_id)
            if my_posts.empty:
                st.info("You haven't published any posts yet.")
            else:
                for _, post in my_posts.iterrows():
                    with st.container(border=True):
                        st.caption(post["created_at"])
                        st.write(post["content"])

        with tab_feed:
            st.markdown("### Athletes' Posts")
            f1, f2 = st.columns(2)
            with f1:
                default_sport = getattr(user, "sport", "")
                sport_options = ["All"] + sports_list
                default_sport_idx = sport_options.index(default_sport) if default_sport in sport_options else 0
                selected_sport = st.selectbox("Sport", sport_options, index=default_sport_idx, key="fan_posts_sport")
            with f2:
                default_gov = getattr(user, "governorate", "")
                gov_options = ["All"] + egypt_governorates
                default_gov_idx = gov_options.index(default_gov) if default_gov in gov_options else 0
                selected_gov = st.selectbox("Governorate", gov_options, index=default_gov_idx, key="fan_posts_gov")

            other_posts = get_other_athletes_posts(
                current_user_id=user.user_id,
                sport=selected_sport,
                governorate=selected_gov,
            )

            if other_posts.empty:
                st.info("No athlete posts match the selected filters yet.")
            else:
                for _, post in other_posts.iterrows():
                    with st.container(border=True):
                        meta_sport = post.get("sport") or "Athlete"
                        meta_gov = post.get("governorate") or "Egypt"
                        st.markdown(f"**{post['author_name']}** · *{meta_sport}* · {meta_gov}")
                        st.caption(post["created_at"])
                        st.write(post["content"])

                        post_id_val = str(
                            post.get("post_id", f"{post.get('author_name', '')}_{post.get('created_at', '')}")
                        ).strip()
                        cheers_count = get_post_cheers(post_id_val)

                        btn_col, prof_col, count_col = st.columns([1.2, 1.8, 3])
                        with btn_col:
                            if st.button("👏 Cheer", key=f"cheer_btn_{user.role}_{post.name}_{post_id_val}",type="primary"):
                                ok, _ = add_post_cheer(post_id_val, user.user_id)
                                if ok:
                                    st.rerun()
                        with prof_col:
                            if st.button("View Profile", key=f"view_prof_{user.role}_{post.name}_{post_id_val}",type="primary"):
                                st.session_state["viewing_athlete_id"] = str(post.get("athlete_id", "")).strip()
                                st.session_state["viewing_athlete_name"] = str(post.get("author_name", "")).strip()
                                st.rerun()
                        with count_col:
                            st.caption(f"Cheers: {cheers_count}")
    elif user.role == "athlete":
        if st.session_state.get("viewing_athlete_id") or st.session_state.get("viewing_athlete_name"):
            if st.button("← Back to Feed", key="back_to_athlete_feed_from_profile",type="primary"):
                st.session_state.pop("viewing_athlete_id", None)
                st.session_state.pop("viewing_athlete_name", None)
                st.rerun()

            render_athlete_public_profile(
                ath_df=ath,
                athlete_id=st.session_state.get("viewing_athlete_id", ""),
                author_name=st.session_state.get("viewing_athlete_name", ""),
                current_user_id=user.user_id,
            )
            return
        if st.session_state.get("viewing_sponsor_id") or st.session_state.get("viewing_sponsor_name"):
            if st.button("← Back to Feed", key=f"back_to_{user.role}_feed_from_company",type="primary"):
                st.session_state.pop("viewing_sponsor_id", None)
                st.session_state.pop("viewing_sponsor_name", None)
                st.rerun()

            render_sponsor_public_profile(
                sponsor_id=st.session_state.get("viewing_sponsor_id", ""),
                author_name=st.session_state.get("viewing_sponsor_name", ""),
                current_user_id=user.user_id,
            )
            return

        st.subheader(f"Welcome, {user.full_name}")
        tab_account, tab_feed, tab_complete,tab_requests = st.tabs(["Account", "Athletes Feed", "Complete Account","Sponsorship Requests"])
        with tab_account:
            st.markdown("### My Account Details")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Athlete ID", getattr(user, "athlete_id", "") or "N/A")
            c2.metric("Sport", getattr(user, "sport", "") or "N/A")
            c3.metric("Governorate", getattr(user, "governorate", "") or "N/A")
            c4.metric("Age", getattr(user, "age", "") or "N/A")

            st.write(f"**Full Name:** {user.full_name}")
            st.write(f"**Gender:** {getattr(user, 'gender', '') or 'N/A'}")

            st.divider()

            ath_id = str(getattr(user, "athlete_id", "") or "").strip()
            ath_rows = (
                ath[ath["athlete_id"].astype(str).str.strip() == ath_id]
                if "athlete_id" in ath.columns
                else pd.DataFrame()
            )

            if not ath_rows.empty:
                ath_info = ath_rows.iloc[0]
                raised_val = safe_float(ath_info.get("funding_raised_egp", 0.0))
                goal_val = safe_float(ath_info.get("funding_goal_egp", 0.0))
            else:
                raised_val = safe_float(getattr(user, "funding_raised_egp", 0.0))
                goal_val = safe_float(getattr(user, "funding_goal_egp", 0.0))

            render_funding_progress_widget(raised_val, goal_val)

            st.markdown("### Edit Account")
            with st.form("edit_athlete_account_form"):
                full_name = st.text_input("Full Name", value=user.full_name)
                phone = st.text_input("Phone Number", value=getattr(user, "phone_number", ""))

                gov_idx = (
                    egypt_governorates.index(user.governorate)
                    if getattr(user, "governorate", "") in egypt_governorates
                    else 0
                )
                gov = st.selectbox("Governorate", egypt_governorates, index=gov_idx)

                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    age_val = int(getattr(user, "age", "") or 18)
                    age_val = max(10, min(60, age_val))
                    age = st.number_input("Age", min_value=10, max_value=60, value=age_val, step=1)
                with col_b:
                    sport_idx = (
                        sports_list.index(user.sport)
                        if getattr(user, "sport", "") in sports_list
                        else 0
                    )
                    sport = st.selectbox("Sport", sports_list, index=sport_idx)
                with col_c:
                    genders = ["Male", "Female"]
                    gender_idx = (
                        genders.index(user.gender)
                        if getattr(user, "gender", "") in genders
                        else 0
                    )
                    gender = st.selectbox("Gender", genders, index=gender_idx)

                if st.form_submit_button("Save Changes"):
                    ok, msg, _ = update_user_profile(
                        user_id=user.user_id,
                        full_name=full_name,
                        phone_number=phone,
                        governorate=gov,
                        age=str(age),
                        sport=sport,
                        gender=gender,
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.divider()

            st.markdown("### Create a Post on My Account")
            with st.form("account_create_post_form", clear_on_submit=True):
                post_content = st.text_area(
                    "Post Content",
                    placeholder="Write an update about your training, match, or goal...",
                    height=90,
                )
                if st.form_submit_button("Publish Post"):
                    ok, msg = create_post(user, post_content)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

            st.markdown("### My Posts")
            my_posts = get_user_posts(user.user_id)
            if my_posts.empty:
                st.info("You haven't published any posts yet.")
            else:
                for _, post in my_posts.iterrows():
                    with st.container(border=True):
                        st.caption(post["created_at"])
                        st.write(post["content"])

        with tab_feed:

            render_champion_story_cards("assets/champion_cards")

            st.markdown("### Other Athletes' Posts")
            f1, f2 = st.columns(2)
            with f1:
                selected_sport = st.selectbox("Sport", ["All"] + sports_list, key="other_posts_sport")
            with f2:
                selected_gov = st.selectbox("Governorate", ["All"] + egypt_governorates, key="other_posts_gov")

            other_posts = get_other_athletes_posts(
                current_user_id=user.user_id,
                sport=selected_sport,
                governorate=selected_gov,
            )

            if other_posts.empty:
                st.info("No athlete posts match the selected filters yet.")
            else:
                for _, post in other_posts.iterrows():
                    with st.container(border=True):
                        meta_sport = post.get("sport") or "Athlete"
                        meta_gov = post.get("governorate") or "Egypt"
                        st.markdown(f"**{post['author_name']}** · *{meta_sport}* · {meta_gov}")
                        st.caption(post["created_at"])
                        st.write(post["content"])

                        post_id_val = str(
                            post.get("post_id", f"{post.get('author_name', '')}_{post.get('created_at', '')}")
                        ).strip()
                        cheers_count = get_post_cheers(post_id_val)

                        btn_col, prof_col, count_col = st.columns([1.2, 1.8, 3])
                        with btn_col:
                            if st.button("👏 Cheer", key=f"cheer_btn_{user.role}_{post.name}_{post_id_val}",type="primary"):
                                ok, _ = add_post_cheer(post_id_val, user.user_id)
                                if ok:
                                    st.rerun()
                        with prof_col:
                            if st.button("View Profile", key=f"view_prof_{user.role}_{post.name}_{post_id_val}",type="primary"):
                                st.session_state["viewing_athlete_id"] = str(post.get("athlete_id", "")).strip()
                                st.session_state["viewing_athlete_name"] = str(post.get("author_name", "")).strip()
                                st.rerun()
                        with count_col:
                            st.caption(f"Cheers: {cheers_count}")

        with tab_complete:
            if st.session_state.get("athlete_profile_saved_msg"):
                st.success(st.session_state.pop("athlete_profile_saved_msg"))
            st.markdown("### Complete Athlete Profile")

            ath_id = str(getattr(user, "athlete_id", "") or "").strip()
            current_ath_row = ath[ath["athlete_id"].astype(str).str.strip() == ath_id]
            existing = current_ath_row.iloc[0].to_dict() if not current_ath_row.empty else {}

            is_completed = str(existing.get("profile_completed", "")).strip().lower() == "true"
            if not is_completed:
                st.warning(
                    "Your full athletic profile is not completed yet. Fill in the details below and check the self-reported box to complete your account."
                )
            else:
                st.caption("Your athletic profile is completed and marked as self-reported.")

            with st.form("complete_athlete_profile_form"):
                c_d1, c_d2, c_d3 = st.columns(3)
                with c_d1:
                    discipline = st.text_input(
                        "Discipline",
                        value=clean_text_field(existing.get("discipline", "")),
                        placeholder="e.g. Sprint / Singles / Heavyweight",
                    )
                with c_d2:
                    years_num = safe_int(existing.get("years_competing", 0), default=0, min_val=0, max_val=50)
                    years_competing = st.number_input(
                        "Years Competing",
                        min_value=0,
                        max_value=50,
                        value=years_num,
                        step=1,
                    )
                with c_d3:
                    levels = ["Local", "National", "International"]
                    cur_level = clean_text_field(existing.get("competition_level", "")) or "Local"
                    level_idx = levels.index(cur_level) if cur_level in levels else 0
                    competition_level = st.selectbox("Competition Level", levels, index=level_idx)

                c_m1, c_m2, c_m3 = st.columns(3)
                with c_m1:
                    medals_num = safe_int(existing.get("total_medals", 0), default=0, min_val=0, max_val=500)
                    total_medals = st.number_input(
                        "Total Medals",
                        min_value=0,
                        max_value=500,
                        value=medals_num,
                        step=1,
                    )
                with c_m2:
                    support_options = [
                        "International Travel",
                        "Training Equipment",
                        "Specialized Coaching",
                        "Sports Psychology",
                    ]
                    cur_support = clean_text_field(existing.get("support_need", ""))
                    support_idx = support_options.index(cur_support) if cur_support in support_options else 0
                    support_need = st.selectbox("Support Need", support_options, index=support_idx)
                with c_m3:
                    raw_env = existing.get("training_enviroment", existing.get("training_environment", ""))
                    training_enviroment = st.text_input(
                        "Training Environment",
                        value=clean_text_field(raw_env),
                    )

                c_f1, c_f2, c_f3 = st.columns(3)
                with c_f1:
                    goal_num = safe_float(existing.get("funding_goal_egp", 0), default=0.0, min_val=0.0)
                    funding_goal_egp = st.number_input(
                        "Funding Goal (EGP)",
                        min_value=0.0,
                        value=goal_num,
                        step=1000.0,
                    )
                with c_f2:
                    raised_num = safe_float(existing.get("funding_raised_egp", 0), default=0.0, min_val=0.0)
                    funding_raised_egp = st.number_input(
                        "Funding Raised (EGP)",
                        min_value=0.0,
                        value=raised_num,
                        step=1000.0,
                    )
                with c_f3:
                    raw_upcoming = existing.get("upcoming_event", existing.get("upcoming", ""))
                    upcoming = st.text_input(
                        "Upcoming Competition / Event",
                        value=clean_text_field(raw_upcoming),
                        placeholder="e.g. National Championship 2027",
                    )

                short_story = st.text_area(
                    "Short Story",
                    value=clean_text_field(existing.get("short_story", "")),
                    placeholder="Share a short story about your athletic journey, challenges, and goals...",
                    height=100,
                )
                st.markdown("#### Visibility & Media Signals")
                c_v1, c_v2, c_v3 = st.columns(3)
                with c_v1:
                    raw_sponsor = str(existing.get("has_active_sponsor", "")).strip().lower()
                    default_sponsor = raw_sponsor in ("true", "1", "yes")
                    has_active_sponsor = st.checkbox(
                        "Do you currently have an active sponsor?",
                        value=default_sponsor,
                    )
                with c_v2:
                    mentions_num = safe_int(existing.get("media_mentions", 0), default=0, min_val=0, max_val=10000)
                    media_mentions = st.number_input(
                        "Media Mentions Count",
                        min_value=0,
                        max_value=10000,
                        value=mentions_num,
                        step=1,
                    )
                with c_v3:
                    followers_num = safe_int(existing.get("social_followers", 0), default=0, min_val=0,
                                             max_val=50000000)
                    social_followers = st.number_input(
                        "Social Media Followers",
                        min_value=0,
                        max_value=50000000,
                        value=followers_num,
                        step=100,
                    )

                self_reported_box = st.checkbox(
                    "I confirm that these details are self_reported and accurate to complete my account.",
                    value=False,
                )

                if st.form_submit_button("Complete & Save Profile",type="primary"):
                    ok, msg = complete_athlete_profile(
                        athlete_id=ath_id,
                        profile_data={
                            "discipline": discipline,
                            "years_competing": years_competing,
                            "competition_level": competition_level,
                            "total_medals": total_medals,
                            "support_need": support_need,
                            "funding_goal_egp": funding_goal_egp,
                            "funding_raised_egp": funding_raised_egp,
                            "upcoming": upcoming,
                            "training_enviroment": training_enviroment,
                            "short_story": short_story,
                            "has_active_sponsor": has_active_sponsor,
                            "media_mentions": media_mentions,
                            "social_followers": social_followers,
                        },
                        self_reported_confirmed=self_reported_box,
                    )
                    if ok:
                        st.session_state["athlete_profile_saved_msg"] = msg
                        st.rerun()
                    else:
                        st.error(msg)
        with tab_requests:
            st.markdown("### Sponsorship Offers & Requests")
            ath_id = str(getattr(user, "athlete_id", "") or "").strip()
            reqs_df = get_athlete_requests(ath_id) if ath_id else pd.DataFrame()

            if reqs_df.empty:
                st.info("No sponsorship offers received yet.")
            else:
                accepted_df = reqs_df[reqs_df["status"].astype(str).str.strip().str.lower() == "accepted"]
                if not accepted_df.empty:
                    accepted_names = ", ".join(accepted_df["sponsor_name"].astype(str).str.strip().unique())
                    accepted_sum = pd.to_numeric(accepted_df["base_amount_egp"], errors="coerce").fillna(0.0).sum()
                    st.success(
                        f"Accepted Sponsors ({len(accepted_df)}): **{accepted_names}** · "
                        f"Total Accepted Base Offers: **{accepted_sum:,.2f} EGP**"
                    )

                for idx, req in enumerate(reqs_df.to_dict("records")):
                    req_id = str(req.get("request_id", "")).strip()
                    sp_name = str(req.get("sponsor_name", "Sponsor")).strip()
                    base_amt = safe_float(req.get("base_amount_egp", 0.0))
                    total_amt = safe_float(req.get("total_amount_egp", base_amt))
                    status_raw = str(req.get("status", "pending")).strip().lower()
                    created_at = str(req.get("created_at", "")).strip()

                    with st.container(border=True):
                        c_left, c_mid, c_right = st.columns([3, 2.5, 2])
                        with c_left:
                            st.markdown(f"### 🏢 {sp_name}")
                            st.caption(f"Request ID: `{req_id}` · Sent: {created_at}")
                        with c_mid:
                            st.markdown(f"**Offer Amount:** {base_amt:,.2f} EGP")
                            st.caption(f"Total w/ 8% platform fee: {total_amt:,.2f} EGP")
                        with c_right:
                            if status_raw == "accepted":
                                st.success("Accepted")
                            elif status_raw == "rejected":
                                st.error("Rejected")
                            else:
                                st.warning("Pending")
                                if st.button("Accept Offer", key=f"accept_offer_{req_id}_{idx}", type="primary",
                                             use_container_width=True):
                                    ok, msg = accept_single_sponsorship_offer(req_id, ath_id)
                                    if ok:
                                        st.cache_data.clear()
                                        st.session_state["sponsorship_action_msg"] = msg
                                        st.rerun()
                                    else:
                                        st.error(msg)

    st.divider()

user = st.session_state["current_user"]

page_registry = {
    "home": st.Page(home_page, title="Home", default=(user.role != "fan")),
    "sponsor_matcher": st.Page("pages/2_Sponsor_Matcher.py", title="Sponsor Matcher"),
    "athlete_discovery": st.Page("pages/1_Athlete_Discovery.py", title="Athlete Discovery"),
    "underserved_heatmap": st.Page("pages/3_Underserved_Heatmap.py", title="Underserved Heatmap"),
    "fan_arena": st.Page("pages/4_Fan_Arena.py", title="Fan Arena", default=(user.role == "fan")),
}

allowed_nav_pages = [
    page_registry[key]
    for key in user.allowed_pages()
    if key in page_registry
]

st.sidebar.header("Beyond the Podium")
st.sidebar.write(f"**User:** {user.full_name}")
st.sidebar.write(f"**Role:** {user.role.capitalize()}")

if st.sidebar.button("Log out"):
    st.session_state.pop("viewing_athlete_id", None)
    st.session_state.pop("viewing_athlete_name", None)
    st.session_state.pop("viewing_sponsor_id", None)
    st.session_state.pop("viewing_sponsor_name", None)
    st.session_state.pop("matcher_viewing_athlete_id", None)
    st.session_state.pop("matcher_viewing_athlete_name", None)
    logout_user()
    st.session_state["auth_mode"] = "Login"
    st.rerun()
pg = st.navigation(allowed_nav_pages)
pg.run()