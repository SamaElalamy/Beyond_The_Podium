import random as rnd
from pathlib import Path
import streamlit as st

from core.data_loader import load_all
from ui.theme import apply_theme


apply_theme("Fan Arena")

ath, fac, comp = load_all()

st.title("Fan Arena")
st.caption(
    "Support Egypt's rising individual champions, claim free tournament passes, "
    "and preview our upcoming 3D VR experience."
)


if "raffle_entry" not in st.session_state:
    st.session_state.raffle_entry = None

if "cheer_messages" not in st.session_state:
    st.session_state.cheer_messages = [
        {
            "fan": "Mariam T.",
            "athlete": ath["full_name"].iloc[0],
            "message": "Proud of your dedication and medals! Keep representing Egypt on the podium.",
        },
        {
            "fan": "Kareem A.",
            "athlete": ath["full_name"].iloc[1],
            "message": "Can't wait to watch your next championship match. You inspire us!",
        },
    ]

if "claimed_codes" not in st.session_state:
    st.session_state.claimed_codes = []

if "match_reminders" not in st.session_state:
    st.session_state.match_reminders = set()


tickets_tab, partner_tab, unity_tab = st.tabs(
    [
        "Ticket Raffle & Match Center",
        "Partner Gear & Deals",
        "3D Simulator (Upcoming)",
    ]
)


with tickets_tab:
    st.subheader("Match Center — Upcoming Fixtures")
    st.caption(
        "Live schedule of upcoming individual-sport bouts & finals featuring our platform athletes (All times EET)."
    )

    wushu_ath = ath[ath["sport"] == "Wushu Kung Fu"]["full_name"].tolist()
    boxing_ath = ath[ath["sport"] == "Boxing"]["full_name"].tolist()
    tt_ath = ath[ath["sport"] == "Table Tennis"]["full_name"].tolist()
    wl_ath = ath[ath["sport"] == "Weightlifting"]["full_name"].tolist()
    track_ath = ath[ath["sport"] == "Athletics"]["full_name"].tolist()

    fixtures = [
        {
            "id": "fix_1",
            "date": "Fri, 18 Dec 2026",
            "time": "7:00 PM EET",
            "sport": "Wushu Kung Fu",
            "discipline": "Sanda 70kg • Final",
            "tier": "International",
            "tournament": "Delta Wushu Kung Fu Open",
            "venue": "Mansoura University Indoor Hall",
            "matchup": f"{wushu_ath[0]}  vs  {wushu_ath[1]}",
        },
        {
            "id": "fix_2",
            "date": "Sat, 26 Dec 2026",
            "time": "8:30 PM EET",
            "sport": "Boxing",
            "discipline": "Welterweight 67kg • Semi-Final",
            "tier": "National",
            "tournament": "Mediterranean Boxing Cup",
            "venue": "Alexandria Olympic Club Arena",
            "matchup": f"{boxing_ath[0]}  vs  {boxing_ath[1]}",
        },
        {
            "id": "fix_3",
            "date": "Mon, 28 Dec 2026",
            "time": "5:00 PM EET",
            "sport": "Table Tennis",
            "discipline": "Singles • Quarter-Final",
            "tier": "National",
            "tournament": "Egypt National Table Tennis Qualifiers",
            "venue": "Cairo Stadium Hall 2",
            "matchup": f"{tt_ath[0]}  vs  {tt_ath[1]}",
        },
        {
            "id": "fix_4",
            "date": "Mon, 04 Jan 2027",
            "time": "6:00 PM EET",
            "sport": "Weightlifting",
            "discipline": "81kg Class • Finals Group A",
            "tier": "National",
            "tournament": "Eastern Weightlifting Finals",
            "venue": "Sharkia Youth Sports Complex",
            "matchup": f"Featured: {wl_ath[0]}, {wl_ath[1]}, {wl_ath[2]}",
        },
        {
            "id": "fix_5",
            "date": "Tue, 12 Jan 2027",
            "time": "4:30 PM EET",
            "sport": "Athletics",
            "discipline": "100m Sprint • Heat 1",
            "tier": "Local",
            "tournament": "Upper Egypt Athletics Trials",
            "venue": "Minya Governorate Stadium",
            "matchup": f"Featured: {track_ath[0]}, {track_ath[1]}, {track_ath[2]}",
        },
    ]

    f_col1, f_col2 = st.columns(2)
    with f_col1:
        fix_sport = st.selectbox(
            "Filter by Sport",
            ["All Sports"] + sorted(ath["sport"].unique().tolist()),
            key="fix_sport_filter",
        )
    with f_col2:
        fix_tier = st.selectbox(
            "Filter by Classification",
            ["All Levels", "International", "National", "Local"],
            key="fix_tier_filter",
        )

    filtered_fixtures = [
        f
        for f in fixtures
        if (fix_sport == "All Sports" or f["sport"] == fix_sport)
        and (fix_tier == "All Levels" or f["tier"] == fix_tier)
    ]

    tier_styles = {
        "International": ("#B41515", "#FFFFFF"),
        "National": ("#224155", "#FFFFFF"),
        "Local": ("#95C4B9", "#224155"),
    }

    if not filtered_fixtures:
        st.info("No upcoming fixtures match the selected filters.")
    else:
        for fix in filtered_fixtures:
            bg, fg = tier_styles[fix["tier"]]
            with st.container(border=True):
                c_time, c_match, c_action = st.columns([1.2, 2.8, 1])

                with c_time:
                    st.markdown(
                        f'<span style="background:{bg}; color:{fg}; padding:2px 10px; '
                        f'border-radius:999px; font-size:0.75rem; font-weight:600;">'
                        f'{fix["tier"]}</span>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**{fix['date']}**")
                    st.caption(f"{fix['time']}")

                with c_match:
                    st.caption(f"{fix['sport']} • {fix['discipline']} • {fix['tournament']}")
                    st.markdown(f"#### {fix['matchup']}")
                    st.caption(f"{fix['venue']}")

                with c_action:
                    st.write("")
                    if fix["id"] in st.session_state.match_reminders:
                        st.success("Reminder Set")
                    else:
                        if st.button("Remind Me", key=f"rem_{fix['id']}", use_container_width=True,type="primary"):
                            st.session_state.match_reminders.add(fix["id"])
                            st.toast(f"Reminder set for {fix['tournament']} ({fix['time']})")
                            st.rerun()

    st.divider()


    st.subheader("Upcoming Match Ticket Raffle (Coming Soon)")
    st.info(
        "**Phase 2 Ticketing Preview:** Automated winner selection launches soon. "
        "To ensure fair access for all fans, each user may enter the ticket draw for **one match only**."
    )

    upcoming_matches = [
        {
            "id": "match_1",
            "title": "Delta Wushu Kung Fu Open",
            "sport": "Wushu Kung Fu",
            "city": "Mansoura, Dakahlia",
            "date": "2026-12-18",
            "draw_date": "2026-12-15",
            "venue": "Mansoura University Indoor Hall",
        },
        {
            "id": "match_2",
            "title": "Mediterranean Boxing Cup",
            "sport": "Boxing",
            "city": "Alexandria",
            "date": "2026-12-26",
            "draw_date": "2026-12-23",
            "venue": "Alexandria Olympic Club Arena",
        },
        {
            "id": "match_3",
            "title": "Eastern Weightlifting Finals",
            "sport": "Weightlifting",
            "city": "Zagazig, Sharkia",
            "date": "2027-01-04",
            "draw_date": "2027-01-01",
            "venue": "Sharkia Youth Sports Complex",
        },
        {
            "id": "match_4",
            "title": "Upper Egypt Athletics Trials",
            "sport": "Athletics",
            "city": "Minya",
            "date": "2027-01-12",
            "draw_date": "2027-01-09",
            "venue": "Minya Governorate Stadium",
        },
    ]

    cols = st.columns(len(upcoming_matches))
    current_entry = st.session_state.raffle_entry

    for idx, match in enumerate(upcoming_matches):
        with cols[idx]:
            with st.container(border=True):
                st.markdown(f"#### {match['title']}")
                st.markdown(
                    f"**Sport:** {match['sport']}  \n"
                    f"**City:** {match['city']}  \n"
                    f"**Match Date:** {match['date']}  \n"
                    f"**Raffle Draw:** `{match['draw_date']}`  \n"
                    f"**Venue:** {match['venue']}"
                )

                if current_entry and current_entry["match_id"] == match["id"]:
                    st.success(f"Entered! ID: `{current_entry['entry_id']}`")
                elif current_entry is not None:
                    st.button(
                        "1-Match Limit Reached",
                        key=f"btn_{match['id']}",
                        disabled=True,
                        use_container_width=True,
                        type="primary"
                    )
                else:
                    if st.button(
                            "Enter Ticket Draw",
                            key=f"btn_{match['id']}",
                            use_container_width=True,
                            type="primary",
                    ):
                        entry_id = f"DRAW-{rnd.randint(1000, 9999)}"
                        st.session_state.raffle_entry = {
                            "match_id": match["id"],
                            "title": match["title"],
                            "draw_date": match["draw_date"],
                            "entry_id": entry_id,
                        }
                        st.toast(f"Entered raffle {entry_id}! Draw date: {match['draw_date']}")
                        st.rerun()

    st.divider()


    st.subheader("Fan Cheer Wall — Messages to Our Champions")
    form_col, wall_col = st.columns([1, 1.4])

    with form_col:
        with st.form("cheer_wall_form", clear_on_submit=True):
            fan_name = st.text_input("Your Name", placeholder="e.g. Sama")
            cheered_athlete = st.selectbox(
                "Choose an Athlete to Support:",
                options=sorted(ath["full_name"].tolist()),
            )
            cheer_msg = st.text_area(
                "Your Encouragement Message:",
                placeholder="Write a message cheering for this champion...",
                height=90,
            )
            posted = st.form_submit_button("Post Cheer Message", use_container_width=True,type="primary")

            if posted:
                if fan_name.strip() and cheer_msg.strip():
                    st.session_state.cheer_messages.insert(
                        0,
                        {
                            "fan": fan_name.strip(),
                            "athlete": cheered_athlete,
                            "message": cheer_msg.strip(),
                        },
                    )
                    st.toast(f"Your cheer for {cheered_athlete} is live!")
                    st.rerun()
                else:
                    st.warning("Please enter both your name and a message.")

    with wall_col:
        for item in st.session_state.cheer_messages[:5]:
            with st.container(border=True):
                st.markdown(f"**To: {item['athlete']}** — *from {item['fan']}*")
                st.markdown(f"> {item['message']}")



# TAB 2: Partner Gear & Deals
with partner_tab:
    st.subheader("Curated Partner Gear — Shop & Support Athletes")
    st.info(
        "**How it works:** Claim a **15% partner discount** code below, then browse gear "
        "recommended by our athletes. Every purchase allocates an affiliate commission "
        "directly toward the athlete's training & travel goals."
    )

    featured = ath[ath["visibility_level"] == "Low"].head(6)
    if len(featured) < 6:
        featured = ath.head(6)


    st.markdown("### 1. Partner Promo Codes")

    partners = [
        {
            "id": "code_mintra",
            "brand": "Mintra Sports",
            "tagline": "Training Gear & Sportswear",
            "discount": "15% OFF",
            "code": "BTP-MINTRA15",
            "store_url": "https://mintra.com.eg",
        },
        {
            "id": "code_maxmuscle",
            "brand": "Max Muscle Egypt",
            "tagline": "Nutrition & Recovery",
            "discount": "15% OFF",
            "code": "BTP-RECOVERY15",
            "store_url": "https://maxmuscleelite.com",
        },
        {
            "id": "code_athletehome",
            "brand": "Athlete Home",
            "tagline": "Mobility & Conditioning",
            "discount": "15% OFF",
            "code": "BTP-ATHLETE15",
            "store_url": "https://athletehome-eg.com/en?srsltid=AY6E963FH4WEVbh__Rspd54sIVGgIEH03Sh8HNuIkB2N0u5PgmUQx2Hm",
        },
    ]

    partner_lookup = {p["brand"]: p for p in partners}

    code_cols = st.columns(len(partners))
    for idx, partner in enumerate(partners):
        with code_cols[idx]:
            with st.container(border=True):
                st.caption(f"**{partner['brand']}** • {partner['discount']}")
                st.markdown(f"**{partner['tagline']}**")
                st.code(partner["code"], language=None)

                if partner["id"] in st.session_state.claimed_codes:
                    st.success("Code Activated!")
                else:
                    if st.button(
                        f"Claim {partner['discount']} Code",
                        key=f"btn_{partner['id']}",
                        use_container_width=True,
                        type="primary",
                    ):
                        st.session_state.claimed_codes.append(partner["id"])
                        st.toast(f"Code {partner['code']} unlocked for {partner['brand']}!")
                        st.rerun()

    st.divider()

    st.markdown("### 2. Browse Products by Partner")

    brand_catalog = {
        "Mintra Sports": [
            {"product": "Pro Training Gloves & Wraps", "price_egp": 850, "athlete_idx": 0},
            {"product": "Breathable Dry-Fit Training Tee", "price_egp": 550, "athlete_idx": 1},
            {"product": "Heavy-Duty Gym Duffel Bag", "price_egp": 1200, "athlete_idx": 2},
        ],
        "Max Muscle Egypt": [
            {"product": "Athlete Recovery & Hydration Pack", "price_egp": 950, "athlete_idx": 3},
            {"product": "Electrolyte & Endurance Mix", "price_egp": 480, "athlete_idx": 4},
            {"product": "Whey Protein Isolate (1kg)", "price_egp": 1850, "athlete_idx": 5},
        ],
        "Athlete Home": [
            {"product": "Mobility & Conditioning Kit", "price_egp": 1100, "athlete_idx": 0},
            {"product": "High-Density Foam Roller", "price_egp": 420, "athlete_idx": 2},
            {"product": "Resistance Bands Pro Set", "price_egp": 650, "athlete_idx": 4},
        ],
    }

    selected_brand = st.radio(
        "Filter by Partner Brand:",
        options=["All Partners"] + list(brand_catalog.keys()),
        horizontal=True,
        key="partner_brand_filter",
    )

    brands_to_show = (
        list(brand_catalog.keys()) if selected_brand == "All Partners" else [selected_brand]
    )

    for brand_name in brands_to_show:
        st.markdown(f"#### {brand_name}")
        products = brand_catalog[brand_name]
        partner_info = partner_lookup[brand_name]
        prod_cols = st.columns(len(products))

        for p_idx, item in enumerate(products):
            ath_row = featured.iloc[item["athlete_idx"]]
            original_price = item["price_egp"]
            discounted_price = int(original_price * 0.85)
            affiliate_url = (
                f"{partner_info['store_url']}/?ref=beyondthepodium&code={partner_info['code']}"
            )

            with prod_cols[p_idx]:
                with st.container(border=True):
                    st.markdown(f"**{item['product']}**")
                    st.markdown(
                        f"~~{original_price:,} EGP~~  **{discounted_price:,} EGP** *(15% OFF)*"
                    )
                    st.caption(
                        f"Recommended by: **{ath_row['full_name']}** ({ath_row['sport']})"
                    )
                    st.caption(f"Affiliate Share Funds: `{ath_row['support_need']}`")
                    st.link_button(
                        f"Buy on {brand_name} ↗",
                        url=affiliate_url,
                        use_container_width=True,
                    )

with unity_tab:
    st.subheader("Phase 2 Roadmap — 3D VR Experience (Coming Soon)")
    st.info(
        "Interactive concept preview: experience individual sports from an athlete's perspective "
        "before live tournaments."
    )

    sim_mode = st.radio(
        label="Concept Renders",
        horizontal=True,
        options=[
            "Crowd Pressure Mode",
            "AR Stance & Balance HUD",
            "First-Person Arena POV",
            "Player Style",
            "Third Person Arena POV",
        ],
    )

    modes_data = {
        "First-Person Arena POV": {
            "image": "assets/first person.jpg",
            "title": "1:1 First-Person Arena Simulation",
            "unity_stack": "Unity URP • Inverse Kinematics • Spatial Audio",
            "description": "Lets fans step onto the tournament mat in Wushu Kung Fu or Boxing and react to real-speed opponent strikes.",
        },
        "AR Stance & Balance HUD": {
            "image": "assets/AR Stance & Balance HUD.jpg",
            "title": "Biomechanical Form & Balance Overlay",
            "unity_stack": "Unity AR Foundation • Skeletal Joint Tracking",
            "description": "Visualizes center-of-gravity, strike angles, and stamina drain so audiences appreciate the technical difficulty.",
        },
        "Crowd Pressure Mode": {
            "image": "assets/Crowd Pressure Mode Prespective.jpg",
            "title": "Championship Heart-Rate & Focus Mode",
            "unity_stack": "Unity HDRP • Dynamic Crowd & Tunnel Vision FX",
            "description": "Simulates arena noise, spotlight glare, and heartbeat pacing during decisive final rounds.",
        },
        "Third Person Arena POV": {
            "image": "assets/championship arena.jpg",
            "title": "Tactical Broadcast & Arena Camera",
            "unity_stack": "Unity Cinemachine • Multi-Angle Replay System",
            "description": "Provides a wide tactical view of ring positioning, footwork spacing, and full-arena championship atmosphere.",
        },
        "Player Style": {
            "image": "assets/player stats.jpg",
            "title": "Athlete Signature Moves & Live Stats",
            "unity_stack": "Unity UI Toolkit • Motion-Captured Athlete Profiles",
            "description": "Showcases each Egyptian champion's signature techniques, speed metrics, and real competition stats in 3D.",
        },
    }

    selected_data = modes_data[sim_mode]
    img_col, card_col = st.columns([1.3, 1])

    with img_col:
        img_path = Path(selected_data["image"])
        if img_path.exists():
            st.image(str(img_path), caption=selected_data["title"], use_container_width=True)
        else:
            with st.container(border=True):
                st.warning(
                    f"Concept render placeholder: `{selected_data['image']}` (Add image to `assets/` folder)"
                )

    with card_col:
        with st.container(border=True):
            st.markdown(f"#### {selected_data['title']}")
            st.caption(f"**Engine Stack:** {selected_data['unity_stack']}")
            st.markdown(selected_data["description"])

    st.divider()

    st.subheader("Join the Closed Beta Waitlist")
    with st.form("unity_beta_form", clear_on_submit=True):
        beta_email = st.text_input("Enter your email for Closed Beta access")
        beta_sport = st.selectbox(
            "Which sport do you want to try first in 3D?",
            options=sorted(ath["sport"].unique().tolist()),
        )
        beta_submitted = st.form_submit_button("Join 3D Beta Waitlist")

        if beta_submitted:
            if beta_email.strip():
                st.success(
                    f"You're on the Closed Beta list for **{beta_sport}**! We'll notify **{beta_email}**."
                )
                st.balloons()
            else:
                st.warning("Please enter your email address.")