import streamlit as st


def kpi_row(metrics: list[tuple]):
    """metrics: list of (label, value) or (label, value, delta)"""
    cols = st.columns(len(metrics))
    for col, item in zip(cols, metrics):
        label, value = item[0], item[1]
        delta = item[2] if len(item) > 2 else None
        col.metric(label=label, value=value, delta=delta)


def tier_badge(tier: str):
    css_class = "badge-strong" if tier == "Strong Match" else "badge-potential"
    st.markdown(f'<span class="btp-badge {css_class}">{tier}</span>', unsafe_allow_html=True)


def verification_chip(status: str):
    is_cert = status == "Certificate Attached"
    css_class = "badge-verified" if is_cert else "badge-self"
    icon = "✓ " if is_cert else "• "
    st.markdown(f'<span class="btp-badge {css_class}">{icon}{status}</span>', unsafe_allow_html=True)


def funding_bar(raised: float, goal: float):
    pct = min(max(raised / goal, 0.0), 1.0) if goal > 0 else 0.0
    gap = max(goal - raised, 0)
    st.progress(pct)
    st.caption(
        f"Raised **{raised:,.0f} EGP** of **{goal:,.0f} EGP** ({pct*100:.0f}%) • Remaining: **{gap:,.0f} EGP**"
    )


def athlete_card(row, score=None, tier=None, key_prefix="card"):
    """Reusable athlete card for Discovery & Sponsor Matcher pages.
    Returns True if the user clicks 'View Profile'.
    """
    with st.container(border=True):
        top_left, top_right = st.columns([3, 1])
        with top_left:
            st.markdown(f"### {row['full_name']}")
            st.caption(f"{row['sport']} ({row['discipline']}) • {row['governorate']}")
        with top_right:
            if score is not None:
                st.metric("Match", f"{score:.0f}%")

        if tier:
            tier_badge(tier)
        verification_chip(row["verification_status"])

        st.markdown(
            f"**Level:** {row['competition_level']} &nbsp;|&nbsp; "
            f"**Medals:** {row['total_medals']} &nbsp;|&nbsp; "
            f"**Need:** {row['support_need']}"
        )

        funding_bar(row["funding_raised_egp"], row["funding_goal_egp"])

        clicked = st.button(
            "View Profile",
            key=f"{key_prefix}_view_{row['athlete_id']}",
            use_container_width=True,
            type="primary"
        )
        return clicked