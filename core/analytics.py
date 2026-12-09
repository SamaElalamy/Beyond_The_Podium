import pandas as pd

def build_gap_table(ath:pd.DataFrame,fac:pd.DataFrame)->pd.DataFrame:
    counts=(ath.groupby(["governorate","sport"]).size().reset_index(name="athlete_count"))

    merged_count=fac.merge(counts,on=["governorate","sport"],how="left")

    merged_count["athlete_count"]=merged_count["athlete_count"].fillna(0).astype(int)

    merged_count["underserved_gap_score"]=(merged_count["athlete_count"]/(merged_count["facilities_count"]+1)).round(2)

    return merged_count


def get_top_underserved(gap_df:pd.DataFrame,n=5)->pd.DataFrame:
    sorted_regions=gap_df.sort_values(by="underserved_gap_score",ascending=False).head(n)
    return sorted_regions

def generate_insights(gap_df: pd.DataFrame, group_col: str = "governorate") -> list[str]:
    if gap_df.empty:
        return ["No data available for the current filter selection."]

    insights = []


    top_row = get_top_underserved(gap_df, n=1).iloc[0]
    insights.append(
        f"**{top_row[group_col]} ({top_row['sport']})** has the highest infrastructure gap: "
        f"**{int(top_row['athlete_count'])} athletes** competing with only "
        f"**{int(top_row['facilities_count'])} facilities** (Gap Score: **{float(top_row['underserved_gap_score']):.2f}**)."
    )


    zero_fac = gap_df[(gap_df["facilities_count"] == 0) & (gap_df["athlete_count"] > 0)]
    if not zero_fac.empty:
        insights.append(
            f"**{len(zero_fac)}** {group_col}-sport combinations have active athletes with **zero specialized facilities**."
        )


    best_served = gap_df.sort_values(by="facilities_count", ascending=False).iloc[0]
    insights.append(
        f"In contrast, **{best_served[group_col]} ({best_served['sport']})** has the highest facility coverage "
        f"with **{int(best_served['facilities_count'])} facilities**."
    )

    return insights


def apply_athlete_filters(ath:pd.DataFrame,filters)->pd.DataFrame:
    filtered=ath.copy()
    if filters.get("sports"):
        filtered = filtered[filtered["sport"].isin(filters["sports"])]
    if filters.get("governorates"):
        filtered=filtered[filtered["governorate"].isin(filters["governorates"])]

    if filters.get("levels"):
        filtered=filtered[filtered["competition_level"].isin(filters["levels"])]

    if filters.get("support_needs"):
        filtered=filtered[filtered["support_need"].isin(filters["support_needs"])]

    if filters.get("hidden_gems_only"):
        filtered=filtered[(filtered["visibility_level"]=="Low")&(filtered["total_medals"]>=3)]

    if filters.get("search_query"):
        query=filters["search_query"].strip()
        filtered=filtered[filtered["full_name"].str.contains(query,case=False,na=False)]

    return filtered.reset_index(drop=True)
def compute_visibility_level(
    has_active_sponsor: bool,
    media_mentions: int,
    social_followers: int,
) -> str:
    sponsor_flag = bool(has_active_sponsor)
    mentions = max(0, int(media_mentions or 0))
    followers = max(0, int(social_followers or 0))

    if sponsor_flag or mentions >= 4 or followers >= 10000:
        return "High"
    if mentions >= 1 or followers >= 1500:
        return "Medium"
    return "Low"