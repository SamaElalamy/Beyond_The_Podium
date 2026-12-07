import os
from datetime import datetime
import pandas as pd
from core.auth import USERS_CSV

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
