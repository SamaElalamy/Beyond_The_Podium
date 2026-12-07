import altair as alt
import pandas as pd
from core.config import WEIGHTS


def build_athlete_breakdown_chart(athlete_row):
    parts = athlete_row["parts"] if isinstance(athlete_row, dict) else athlete_row.parts
    athlete_name = (
        athlete_row["full_name"]
        if isinstance(athlete_row, dict)
        else getattr(athlete_row, "full_name", getattr(athlete_row, "athlete_id", "Athlete"))
    )
    rows = []
    for criterion, raw_val in parts.items():
        weight = WEIGHTS.get(criterion, 0.0)
        weighted_points = round(float(raw_val) * float(weight), 2)
        rows.append({
            "Athlete": athlete_name,
            "Criterion": criterion.capitalize(),
            "Points": weighted_points,
        })
    chart_df = pd.DataFrame(rows)
    chart = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=alt.X("Points:Q", title="Match Points"),
            y=alt.Y("Athlete:N", title=""),
            color=alt.Color("Criterion:N", title="Criterion"),
            tooltip=[
                alt.Tooltip("Athlete:N"),
                alt.Tooltip("Criterion:N"),
                alt.Tooltip("Points:Q", format=".2f"),
            ],
        )
        .properties(
            title=f"Score Breakdown — {athlete_name}",
            height=160,
        )
    )
    return chart


def build_top_matches_chart(results_df):
    if results_df is None or results_df.empty:
        return None

    top_df = results_df.sort_values("score", ascending=False).head(10).copy()
    label_col = "full_name" if "full_name" in top_df.columns else "athlete_id"
    top_df["score_label"] = top_df["score"].apply(lambda v: f"{float(v):.1f}%")

    tier_scale = alt.Scale(
        domain=["Strong Match", "Potential Fit"],
        range=["#16a34a", "#f59e0b"],
    )

    tooltip_cols = [
        alt.Tooltip(f"{label_col}:N", title="Athlete"),
        alt.Tooltip("score:Q", title="Score", format=".1f"),
        alt.Tooltip("tier:N", title="Tier"),
    ]
    if "sport" in top_df.columns:
        tooltip_cols.append(alt.Tooltip("sport:N", title="Sport"))
    if "funding_gap_egp" in top_df.columns:
        tooltip_cols.append(alt.Tooltip("funding_gap_egp:Q", title="Funding Gap (EGP)", format=",.0f"))

    y_encoding = alt.Y(
        f"{label_col}:N",
        sort=alt.EncodingSortField(field="score", order="descending"),
        title="",
        axis=alt.Axis(labelLimit=220),
    )

    bars = (
        alt.Chart(top_df)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("score:Q", title="Match Score (%)", scale=alt.Scale(domain=[0, 105])),
            y=y_encoding,
            color=alt.Color("tier:N", title="Match Tier", scale=tier_scale),
            tooltip=tooltip_cols,
        )
    )

    labels = (
        alt.Chart(top_df)
        .mark_text(align="left", dx=5, fontSize=11, fontWeight="bold")
        .encode(
            x=alt.X("score:Q"),
            y=y_encoding,
            text="score_label:N",
            color=alt.value("#111827"),
        )
    )

    return (bars + labels).properties(
        title="Top 10 Matched Athletes by Tier",
        height=360,
    )