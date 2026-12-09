import os
from datetime import datetime
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    from core.config import DATA_DIR as _CONFIG_DATA_DIR
    DATA_DIR = os.fspath(_CONFIG_DATA_DIR)
except Exception:
    DATA_DIR = os.path.join(BASE_DIR, "data")

REQUESTS_CSV = os.path.join(DATA_DIR, "sponsorship_requests.csv")
ATHLETES_CSV = os.path.join(DATA_DIR, "athletes.csv")
REQUEST_COLUMNS = [
    "request_id",
    "sponsor_id",
    "sponsor_name",
    "athlete_id",
    "athlete_name",
    "base_amount_egp",
    "fee_included",
    "total_amount_egp",
    "status",
    "created_at",
]


def _ensure_requests_csv():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(REQUESTS_CSV):
        pd.DataFrame(columns=REQUEST_COLUMNS).to_csv(REQUESTS_CSV, index=False, encoding="utf-8")


def load_requests_df() -> pd.DataFrame:
    _ensure_requests_csv()
    try:
        df = pd.read_csv(REQUESTS_CSV, dtype=str, encoding="utf-8").fillna("")
        for col in REQUEST_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df[REQUEST_COLUMNS]
    except Exception:
        return pd.DataFrame(columns=REQUEST_COLUMNS)


def save_requests_df(df: pd.DataFrame):
    _ensure_requests_csv()
    clean_df = df[REQUEST_COLUMNS].copy()
    clean_df.to_csv(REQUESTS_CSV, index=False, encoding="utf-8")


def _next_request_id(df: pd.DataFrame) -> str:
    if df.empty or "request_id" not in df.columns:
        return "REQ_001"
    nums = pd.to_numeric(
        df["request_id"].astype(str).str.replace("REQ_", "", regex=False).str.strip(),
        errors="coerce",
    ).dropna()
    next_num = int(nums.max()) + 1 if not nums.empty else 1
    return f"REQ_{next_num:03d}"


def upsert_sponsorship_request(
    sponsor_id: str,
    sponsor_name: str,
    athlete_id: str,
    athlete_name: str,
    base_amount_egp: float,
    fee_included: bool,
) -> tuple[bool, str]:
    sid = str(sponsor_id or "").strip()
    aid = str(athlete_id or "").strip()
    if not sid or not aid:
        return False, "Missing sponsor or athlete identifier."

    base_val = max(0.0, float(base_amount_egp or 0.0))
    has_fee = bool(fee_included)
    total_val = round(base_val * 1.08, 2) if has_fee else round(base_val, 2)

    df = load_requests_df()
    existing_mask = (
        (df["sponsor_id"].str.strip() == sid)
        & (df["athlete_id"].str.strip() == aid)
        & (df["status"].str.strip().str.lower() == "pending")
    )

    if existing_mask.any():
        idx = df.index[existing_mask][0]
        df.at[idx, "sponsor_name"] = str(sponsor_name or "").strip()
        df.at[idx, "athlete_name"] = str(athlete_name or "").strip()
        df.at[idx, "base_amount_egp"] = f"{base_val:.2f}"
        df.at[idx, "fee_included"] = "True" if has_fee else "False"
        df.at[idx, "total_amount_egp"] = f"{total_val:.2f}"
        df.at[idx, "created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_requests_df(df)
        return True, "Sponsorship request updated."

    new_row = {
        "request_id": _next_request_id(df),
        "sponsor_id": sid,
        "sponsor_name": str(sponsor_name or "").strip(),
        "athlete_id": aid,
        "athlete_name": str(athlete_name or "").strip(),
        "base_amount_egp": f"{base_val:.2f}",
        "fee_included": "True" if has_fee else "False",
        "total_amount_egp": f"{total_val:.2f}",
        "status": "pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    df = pd.concat([df, pd.DataFrame([new_row])[REQUEST_COLUMNS]], ignore_index=True)
    save_requests_df(df)
    return True, "Sponsorship request saved and sent to athlete."


def cancel_pending_request(sponsor_id: str, athlete_id: str) -> tuple[bool, str]:
    sid = str(sponsor_id or "").strip()
    aid = str(athlete_id or "").strip()
    df = load_requests_df()
    mask = (
        (df["sponsor_id"].str.strip() == sid)
        & (df["athlete_id"].str.strip() == aid)
        & (df["status"].str.strip().str.lower() == "pending")
    )
    if not mask.any():
        return False, "No pending request found to cancel."
    df = df[~mask].reset_index(drop=True)
    save_requests_df(df)
    return True, "Pending request cancelled."


def get_sponsor_requests(sponsor_id: str) -> pd.DataFrame:
    sid = str(sponsor_id or "").strip()
    df = load_requests_df()
    if not sid:
        return df.iloc[0:0].copy()
    return df[df["sponsor_id"].str.strip() == sid].copy().reset_index(drop=True)


def get_athlete_requests(athlete_id: str) -> pd.DataFrame:
    aid = str(athlete_id or "").strip()
    df = load_requests_df()
    if not aid:
        return df.iloc[0:0].copy()
    sub = df[df["athlete_id"].str.strip() == aid].copy()
    if not sub.empty and "created_at" in sub.columns:
        sub = sub.sort_values(by="created_at", ascending=False)
    return sub.reset_index(drop=True)


def accept_single_sponsorship_offer(request_id: str, athlete_id: str) -> tuple[bool, str]:
    rid = str(request_id or "").strip()
    aid = str(athlete_id or "").strip()
    df = load_requests_df()

    target_mask = (df["request_id"].str.strip() == rid) & (df["athlete_id"].str.strip() == aid)
    if not target_mask.any():
        return False, "Sponsorship offer not found."

    target_idx = df.index[target_mask][0]
    current_status = str(df.at[target_idx, "status"] or "").strip().lower()
    if current_status == "accepted":
        return False, "This sponsorship offer has already been accepted."

    accepted_amount = float(
        pd.to_numeric(df.at[target_idx, "base_amount_egp"], errors="coerce") or 0.0
    )

    df.at[target_idx, "status"] = "accepted"
    save_requests_df(df)


    updated_ath = False
    new_raised_val = None

    if os.path.exists(ATHLETES_CSV):
        ath_df = pd.read_csv(ATHLETES_CSV, dtype=str, encoding="utf-8").fillna("")
        if "athlete_id" in ath_df.columns:
            ath_match = ath_df["athlete_id"].astype(str).str.strip().str.lower() == aid.lower()
            if ath_match.any():
                if "has_active_sponsor" in ath_df.columns:
                    ath_df.loc[ath_match, "has_active_sponsor"] = "True"
                if "funding_raised_egp" in ath_df.columns:
                    cur_raised = float(
                        pd.to_numeric(ath_df.loc[ath_match, "funding_raised_egp"], errors="coerce")
                        .fillna(0.0)
                        .iloc[0]
                    )
                    new_raised_val = cur_raised + accepted_amount
                    ath_df.loc[ath_match, "funding_raised_egp"] = f"{new_raised_val:.2f}"
                ath_df.to_csv(ATHLETES_CSV, index=False, encoding="utf-8")
                updated_ath = True

    try:
        import streamlit as st
        st.cache_data.clear()
    except Exception:
        pass

    if not updated_ath:
        return False, f"Offer status updated to accepted, but athlete_id '{aid}' was not found in {ATHLETES_CSV}."

    return True, f"Offer accepted! Raised is now {new_raised_val:,.0f} EGP."