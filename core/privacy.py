import pandas as pd

from core.config import K_MIN

def suppress_small_cells(df:pd.DataFrame,k:int=K_MIN)->pd.DataFrame:
    gap_df_copy = df.copy()

    gap_df_copy["suppressed"]=gap_df_copy["athlete_count"]<k
    gap_df_copy["display_count"]=gap_df_copy["athlete_count"].astype(str)

    gap_df_copy.loc[gap_df_copy["suppressed"],"display_count"]=f"<{k}"
    return gap_df_copy

def roll_up_to_region(gap_df):
    regions_df=(gap_df.groupby(["region","sport"],as_index=False).agg({
        "athlete_count":"sum",
        "facilities_count":"sum",
        "facility_quality_score":"mean",
    }))
    regions_df["facility_quality_score"] = regions_df["facility_quality_score"].round(2)
    regions_df["underserved_gap_score"] = (regions_df["athlete_count"] / (regions_df["facilities_count"] + 1)).round(2)

    return regions_df


def prepare_anonymized_export(df):
    whitelist_cols = [
        "governorate", "region", "sport", "display_count",
        "facilities_count", "facility_quality_score",
        "facility_status", "underserved_gap_score","suppressed"
    ]

    available_cols = [col for col in whitelist_cols if col in df.columns]
    DaaS = df[available_cols].copy()

    if "suppressed" in df.columns and "underserved_gap_score" in DaaS.columns:
        DaaS["underserved_gap_score"] = DaaS["underserved_gap_score"].astype(object)
        DaaS.loc[df["suppressed"], "underserved_gap_score"] = "Suppressed"

    DaaS = DaaS.rename(columns={"display_count": "athlete_count_anonymized"})
    return DaaS
