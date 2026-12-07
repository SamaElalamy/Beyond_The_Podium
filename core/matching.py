import pandas as pd
from core.config import WEIGHTS,STRONG_MIN,POTENTIAL_MIN
competition_levels={'International':1.0,'National':.6,'Local':.25}
medals_limit=10
def _to_float(val, default=0.0):
    num = pd.to_numeric(val, errors="coerce")
    return float(default) if pd.isna(num) else float(num)


def budget_matching(gap_amount,max_budget):
    gap = _to_float(gap_amount, 0.0)
    budget = _to_float(max_budget, 0.0)
    if max_budget <= 0 :
        return 0.0
    elif gap_amount <= max_budget :
        return 1.0
    elif gap_amount > max_budget :
        if (gap_amount/max_budget) <= 1.25:
            return 0.5
        else:
            return 0.0


def achievement_matching(row, medals_limit=10):
    if isinstance(row, dict):
        raw_medals = row.get("total_medals", 0)
    elif hasattr(row, "get") and not hasattr(row, "_fields"):
        raw_medals = row.get("total_medals", 0)
    else:
        raw_medals = getattr(row, "total_medals", 0)

    medals = _to_float(raw_medals, 0.0)
    limit = _to_float(medals_limit, 10.0)
    if limit <= 0:
        limit = 1.0

    return min(max(medals, 0.0) / limit, 1.0)

def explain(row):
    reasons=[]
    p=row.parts
    if p["sport"] > 0 :
        reasons.append(f"Matches your sport selection ({row.sport})")
    if p["support"] > 0:
        reasons.append(f"Needs {row.support_need}, which aligns with your support offer")
    if p["budget"] == 1.0:
        reasons.append("Remaining funding goal fits within your budget")
    elif p["budget"] > 0:
        reasons.append("Remaining funding goal is slightly above your budget (within tolerance)")
    if p["location"] > 0:
        reasons.append(f"Based in {row.governorate}")
    reasons.append(f"{row.competition_level} competitor with {row.total_medals} medals")
    return ",".join(reasons)


def rank_athletes(df,sport,support_type,max_budget,governorate,min_level=None):
    if min_level and min_level != "All":
        df=df[df["competition_level"]==min_level].copy()
    results=[]
    for r in df.itertuples():
        parts={"sport" : 1.0 if sport == "All" or r.sport == sport else 0.0,
               "support": 1.0 if (support_type in (None, "None", "All")
                       or (isinstance(support_type, (list, tuple, set)) and (
                       len(support_type) == 0 or r.support_need in support_type))
                       or r.support_need == support_type
               ) else 0.0,
               "budget": budget_matching(r.funding_goal_egp - r.funding_raised_egp,max_budget),
               "achievement": achievement_matching(r),
               "location": 1.0 if governorate == "All Egypt" or r.governorate == governorate else 0.0}
        total_score=0.0
        for k,v in parts.items():
            total_score += v*WEIGHTS[k]
        final_score=round(total_score,1)
        core_hits=sum(1 for key in ("sport","support","budget")if parts [key]==1.0)
        results.append({**r._asdict(), "score": final_score, "core_hits": core_hits, "parts": parts})
    df = pd.DataFrame(results)
    if not results: return pd.DataFrame()
    df["funding_gap_egp"] = (df["funding_goal_egp"] - df["funding_raised_egp"]).clip(lower=0)
    if df.empty:
        return df
    df=df[df["score"]>=POTENTIAL_MIN]
    if df.empty:
        return df
    df["tier"]=df.apply(lambda row: "Strong Match" if row["score"] >= STRONG_MIN and row["core_hits"] == 3 else "Potential Fit",axis=1)
    df["reasons"] = df.apply(explain, axis=1)
    return df.sort_values("score", ascending=False).reset_index(drop=True)
