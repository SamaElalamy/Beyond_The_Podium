import altair as alt
import pandas as pd

from core.config import PALETTE

def gap_heatmap(df:pd.DataFrame,y_col:str="governorate"):
    base=(alt.Chart(df)
        .mark_rect(cornerRadius=4, stroke="#FFF9F2", strokeWidth=2)
        .encode(
            x=alt.X("sport:N", title="Sport"),
            y=alt.Y(f"{y_col}:N", title=y_col.title()),
            color=alt.condition(
                alt.datum.suppressed,
                alt.value("#E0DCD7"),
                alt.Color(
                    "underserved_gap_score:Q",
                    title="Gap Score",
                    scale=alt.Scale(
                        range=[PALETTE["mint"], PALETTE["gold"], PALETTE["orange"], PALETTE["red"]]
                    ),
                ),
            ),
            tooltip=[y_col, "sport", "display_count", "facilities_count", "underserved_gap_score"],
        )
    )
    text = (alt.Chart(df).mark_text(fontWeight="bold")
            .encode(x="sport:N",y=f"{y_col}:N",text="display_count:N",color=alt.value(PALETTE["navy"]),))

    return (base + text).properties(height=380, title="Underserved Infrastructure Gap (Athletes vs. Facilities)")


def athlete_medal_timeline(comp_df: pd.DataFrame):
    medal_order = ["Gold", "Silver", "Bronze", "Finalist"]
    return (
        alt.Chart(comp_df)
        .mark_circle(size=220)
        .encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("medal_won:N", title="Result", sort=medal_order),
            color=alt.Color(
                "medal_won:N",
                title="Medal",
                scale=alt.Scale(
                    domain=medal_order,
                    range=[PALETTE["gold"], "#C0C0C0", "#CD7F32", PALETTE["blue"]],
                ),
            ),
            tooltip=["year", "tournament_name", "medal_won"],
        )
        .properties(height=220, title="Competition & Medal Timeline")
    )


def athletes_vs_facilities_chart(df: pd.DataFrame, group_col: str = "governorate"):
    grouped = (
        df.groupby(group_col, as_index=False)
        .agg({
            "athlete_count": "sum",
            "facilities_count": "sum",
        })
    )

    melted = pd.melt(
        grouped,
        id_vars=[group_col],
        value_vars=["athlete_count", "facilities_count"],
        var_name="Metric",
        value_name="Count",
    )

    melted["Metric"] = melted["Metric"].replace({
        "athlete_count": "Athletes",
        "facilities_count": "Facilities",
    })

    return (
        alt.Chart(melted)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(f"{group_col}:N", title=group_col.title()),
            y=alt.Y("Count:Q", title="Total Count"),
            xOffset="Metric:N",
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(
                    domain=["Athletes", "Facilities"],
                    range=[PALETTE["orange"], PALETTE["navy"]],
                ),
            ),
            tooltip=[group_col, "Metric", "Count"],
        )
        .properties(height=320, title="Athletes vs. Facilities by Location")
    )

