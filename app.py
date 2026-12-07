import streamlit as st
from core.data_loader import load_all
from core.auth import (
    init_auth_state,
    login_user,
    register_user,
    logout_user,
    apply_role_navigation,
    update_user_profile,
)
from ui.theme import apply_theme
from ui.components import kpi_row, athlete_card
from core.community import get_user_posts,create_post,get_other_athletes_posts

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
            ["Athlete", "Sponsor"],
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
        st.subheader("Spotlight Athlete")
        ammar = ath.loc[ath["athlete_id"] == "ATH_001"].iloc[0]
        if athlete_card(ammar, score=94.5, tier="Strong Match", key_prefix="home_test"):
            st.success(f"Selected: {ammar['full_name']} ({ammar['athlete_id']})")

    elif user.role == "athlete":
        st.subheader(f"Welcome, {user.full_name}")
        tab_account, tab_feed = st.tabs(["Account", "Athletes Feed"])
        with tab_account:
            st.markdown("### My Account Details")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Athlete ID", getattr(user, "athlete_id", "") or "N/A")
            c2.metric("Sport", getattr(user, "sport", "") or "N/A")
            c3.metric("Governorate", getattr(user, "governorate", "") or "N/A")
            c4.metric("Age", getattr(user, "age", "") or "N/A")

            st.write(f"**Full Name:** {user.full_name}")
            st.write(f"**Email:** {user.email}")
            st.write(f"**Phone:** {getattr(user, 'phone_number', '') or 'N/A'}")
            st.write(f"**Gender:** {getattr(user, 'gender', '') or 'N/A'}")

            st.divider()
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
                st.info("No posts from other athletes match the selected filters yet.")
            else:
                for _, post in other_posts.iterrows():
                    with st.container(border=True):
                        meta_sport = post["sport"] or "Athlete"
                        meta_gov = post["governorate"] or "Egypt"
                        st.markdown(f"**{post['author_name']}** · *{meta_sport}* · {meta_gov}")
                        st.caption(post["created_at"])
                        st.write(post["content"])
user = st.session_state["current_user"]

page_registry = {
    "home": st.Page(home_page, title="Home", icon="🏠", default=True),
    "sponsor_matcher": st.Page("pages/2_Sponsor_Matcher.py", title="Sponsor Matcher", icon="🤝"),
    "athlete_discovery": st.Page("pages/1_Athlete_Discovery.py", title="Athlete Discovery", icon="🏃"),
    "underserved_heatmap": st.Page("pages/3_Underserved_Heatmap.py", title="Underserved Heatmap", icon="🗺️"),
}

allowed_nav_pages = [
    page_registry[key]
    for key in user.allowed_pages()
    if key in page_registry
]

st.sidebar.header("Beyond the Podium")
st.sidebar.write(f"**User:** {user.full_name}")
st.sidebar.write(f"**Role:** {user.role.capitalize()}")

if st.sidebar.button("Logout"):
    logout_user()
    st.session_state["auth_mode"] = "Login"
    st.rerun()

pg = st.navigation(allowed_nav_pages)
pg.run()