import os
from datetime import datetime
import pandas as pd
from core.auth import USERS_CSV

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHEERS_CSV = os.path.join(DATA_DIR, "post_cheers.csv")
CHEER_COLUMNS = ["post_id", "user_id", "cheers"]
DATA_DIR = os.path.dirname(USERS_CSV)
POSTS_CSV = os.path.join(DATA_DIR, "posts.csv")


POST_COLUMNS = [
    "post_id",
    "author_user_id",
    "author_name",
    "author_role",
    "sport",
    "governorate",
    "content",
    "created_at",
]

def _load_cheers_df() -> pd.DataFrame:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CHEERS_CSV):
        return pd.DataFrame(columns=CHEER_COLUMNS)
    try:
        df = pd.read_csv(CHEERS_CSV, dtype=str, encoding="utf-8").fillna("")
        for col in CHEER_COLUMNS:
            if col not in df.columns:
                df[col] = "0" if col == "cheers" else ""
        return df[CHEER_COLUMNS]
    except Exception:
        return pd.DataFrame(columns=CHEER_COLUMNS)


def get_post_cheers(post_id: str) -> int:
    pid = str(post_id or "").strip()
    if not pid:
        return 0
    df = _load_cheers_df()
    if df.empty:
        return 0
    matched = df[df["post_id"].str.strip() == pid]
    if matched.empty:
        return 0
    nums = pd.to_numeric(matched["cheers"], errors="coerce").fillna(0)
    return int(nums.sum())


def add_post_cheer(post_id: str, user_id: str) -> tuple[bool, str]:
    pid = str(post_id or "").strip()
    uid = str(user_id or "").strip()
    if not pid:
        return False, "Invalid post."

    df = _load_cheers_df()
    mask = (df["post_id"].str.strip() == pid) & (df["user_id"].str.strip() == uid)

    if mask.any():
        idx = df.index[mask][0]
        current_val = int(pd.to_numeric(df.at[idx, "cheers"], errors="coerce") or 0)
        df.at[idx, "cheers"] = str(current_val + 1)
    else:
        new_row = pd.DataFrame([{"post_id": pid, "user_id": uid, "cheers": "1"}])
        df = pd.concat([df, new_row], ignore_index=True)

    df.to_csv(CHEERS_CSV, index=False, encoding="utf-8")
    return True, "Cheer sent!"

def _ensure_posts_csv():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(POSTS_CSV):
        pd.DataFrame(columns=POST_COLUMNS).to_csv(POSTS_CSV, index=False, encoding="utf-8")


def load_posts() -> pd.DataFrame:
    _ensure_posts_csv()
    df = pd.read_csv(POSTS_CSV, dtype=str, encoding="utf-8").fillna("")
    for col in POST_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[POST_COLUMNS]


def create_post(user, content: str) -> tuple[bool, str]:
    text = str(content or "").strip()
    if not text:
        return False, "Post content cannot be empty."

    df = load_posts()
    next_num = len(df) + 1
    post_id = f"PST_{next_num:03d}"
    while post_id in set(df["post_id"].str.strip()):
        next_num += 1
        post_id = f"PST_{next_num:03d}"

    new_row = {
        "post_id": post_id,
        "author_user_id": str(getattr(user, "user_id", "")).strip(),
        "author_name": str(getattr(user, "full_name", "")).strip(),
        "author_role": str(getattr(user, "role", "")).strip(),
        "sport": str(getattr(user, "sport", "") or "").strip(),
        "governorate": str(getattr(user, "governorate", "") or "").strip(),
        "content": text,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    updated = pd.concat([df, pd.DataFrame([new_row])[POST_COLUMNS]], ignore_index=True)
    updated.to_csv(POSTS_CSV, index=False, encoding="utf-8")
    return True, "Post published on your account."


def get_user_posts(user_id: str) -> pd.DataFrame:
    df = load_posts()
    uid = str(user_id or "").strip()
    user_posts = df[df["author_user_id"].str.strip() == uid].copy()
    return user_posts.iloc[::-1].reset_index(drop=True)
def get_other_athletes_posts(current_user_id: str, sport: str = "All", governorate: str = "All") -> pd.DataFrame:
    df = load_posts()
    if df.empty:
        return df

    uid = str(current_user_id or "").strip()
    filtered = df[
        (df["author_user_id"].str.strip() != uid) &
        (df["author_role"].str.strip().str.lower() == "athlete")
    ].copy()

    if sport and sport != "All":
        filtered = filtered[filtered["sport"].str.strip() == sport]

    if governorate and governorate != "All":
        filtered = filtered[filtered["governorate"].str.strip() == governorate]

    return filtered.iloc[::-1].reset_index(drop=True)
def get_community_feed_posts(
    current_user_id: str,
    allowed_roles=None,
    sport: str = "All",
    governorate: str = "All",
):
    posts_df = load_posts()
    if posts_df.empty:
        return posts_df

    df = posts_df.copy()
    if "user_id" in df.columns:
        df = df[df["user_id"].astype(str).str.strip() != str(current_user_id).strip()]

    if allowed_roles and "role" in df.columns:
        roles_lower = [r.lower() for r in allowed_roles]
        df = df[df["role"].astype(str).str.strip().str.lower().isin(roles_lower)]

    if sport and sport != "All" and "sport" in df.columns:
        df = df[df["sport"].astype(str).str.strip() == sport]

    if governorate and governorate != "All" and "governorate" in df.columns:
        df = df[df["governorate"].astype(str).str.strip() == governorate]

    if "created_at" in df.columns:
        df = df.sort_values(by="created_at", ascending=False)

    return df
