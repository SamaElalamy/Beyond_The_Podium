import os
import shutil
from datetime import datetime
import pandas as pd

DATA_DIR = "data"
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

EGYPT_GOVS_MAP = {
    "cairo": "Cairo",
    "giza": "Giza",
    "alexandria": "Alexandria",
    "dakahlia": "Dakahlia",
    "red sea": "Red Sea",
    "beheira": "Beheira",
    "faiyum": "Faiyum",
    "gharbia": "Gharbia",
    "ismailia": "Ismailia",
    "menofia": "Menofia",
    "minya": "Minya",
    "qalyubia": "Qalyubia",
    "new valley": "New Valley",
    "suez": "Suez",
    "aswan": "Aswan",
    "assiut": "Assiut",
    "beni suef": "Beni Suef",
    "port said": "Port Said",
    "damietta": "Damietta",
    "sharkia": "Sharkia",
    "south sinai": "South Sinai",
    "kafr el sheikh": "Kafr El Sheikh",
    "matrouh": "Matrouh",
    "luxor": "Luxor",
    "qena": "Qena",
    "north sinai": "North Sinai",
    "sohag": "Sohag",
    "egypt": "Egypt",
}


def backup_files(filenames: list[str]):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for fname in filenames:
        src = os.path.join(DATA_DIR, fname)
        if os.path.exists(src):
            dst = os.path.join(BACKUP_DIR, f"{stamp}_{fname}")
            shutil.copy2(src, dst)


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    return df


def clean_text_series(s: pd.Series, default: str = "") -> pd.Series:
    cleaned = (
        s.fillna("")
        .astype(str)
        .str.strip()
        .replace({"nan": "", "NaN": "", "None": "", "none": "", "null": ""})
    )
    if default:
        cleaned = cleaned.replace({"": default})
    return cleaned


def clean_governorate(s: pd.Series, default: str = "Egypt") -> pd.Series:
    base = clean_text_series(s, default=default)
    return base.apply(lambda x: EGYPT_GOVS_MAP.get(x.lower(), x.title() if x else default))


def clean_numeric_series(s: pd.Series, as_int: bool = True, min_val: float = 0.0):
    num = pd.to_numeric(s, errors="coerce").fillna(0.0).clip(lower=min_val)
    return num.astype(int) if as_int else num.astype(float)


def clean_bool_str(s: pd.Series, default: str = "False") -> pd.Series:
    truthy = {"true", "1", "yes", "y"}
    falsy = {"false", "0", "no", "n"}

    def _conv(val):
        v = str(val).strip().lower()
        if v in truthy:
            return "True"
        if v in falsy:
            return "False"
        return default

    return s.fillna("").apply(_conv)


def clean_verification_status(s: pd.Series) -> pd.Series:
    mapping = {
        "self-reported": "Self-Reported",
        "self_reported": "Self-Reported",
        "self reported": "Self-Reported",
        "certificate attached": "Certificate Attached",
        "certificate_attached": "Certificate Attached",
    }

    def _norm(val):
        v = str(val or "").strip()
        if not v or v.lower() in {"nan", "none", "null"}:
            return ""
        return mapping.get(v.lower(), v)

    return s.fillna("").apply(_norm)


def compute_visibility_level(row) -> str:
    has_sponsor = str(row.get("has_active_sponsor", "False")).strip().lower() == "true"
    mentions = int(row.get("media_mentions", 0) or 0)
    followers = int(row.get("social_followers", 0) or 0)

    if has_sponsor or mentions >= 10 or followers >= 50000:
        return "High"
    if mentions >= 3 or followers >= 10000:
        return "Medium"
    return "Low"


def clean_athletes():
    path = os.path.join(DATA_DIR, "athletes.csv")
    if not os.path.exists(path):
        print("Skipping athletes.csv (not found)")
        return

    df = pd.read_csv(path, dtype=str, encoding="utf-8")
    df = normalize_columns(df)

    rename_map = {
        "training_enviroment": "training_environment",
        "upcoming": "upcoming_event",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns and v not in df.columns})

    if "athlete_id" in df.columns:
        raw_ids = clean_text_series(df["athlete_id"])
        valid_pattern = raw_ids.str.match(r"^ATH_\d+$")

        def _id_num(val: str) -> int:
            try:
                return int(str(val).split("_", 1)[1])
            except Exception:
                return 999999

        id_nums = raw_ids.apply(_id_num)
        keep_mask = valid_pattern & (id_nums <= 100)
        df = df[keep_mask].copy()
        df["athlete_id"] = raw_ids[keep_mask]

    df = df.drop_duplicates().reset_index(drop=True)

    text_cols = [
        "full_name",
        "gender",
        "sport",
        "discipline",
        "competition_level",
        "support_need",
        "training_environment",
        "upcoming_event",
        "short_story",
    ]
    for col in text_cols:
        if col in df.columns:
            df[col] = clean_text_series(df[col])

    if "verification_status" in df.columns:
        df["verification_status"] = clean_verification_status(df["verification_status"])

    if "governorate" in df.columns:
        df["governorate"] = clean_governorate(df["governorate"], default="Egypt")

    int_cols = ["age", "years_competing", "total_medals", "media_mentions", "social_followers"]
    for col in int_cols:
        if col in df.columns:
            df[col] = clean_numeric_series(df[col], as_int=True, min_val=0)

    if "age" in df.columns:
        df["age"] = df["age"].clip(lower=0, upper=100)

    float_cols = ["funding_goal_egp", "funding_raised_egp"]
    for col in float_cols:
        if col in df.columns:
            df[col] = clean_numeric_series(df[col], as_int=False, min_val=0.0)

    for bcol in ["has_active_sponsor", "profile_completed"]:
        if bcol in df.columns:
            df[bcol] = clean_bool_str(df[bcol], default="False")

    if {"has_active_sponsor", "media_mentions", "social_followers"}.issubset(df.columns):
        df["visibility_level"] = df.apply(compute_visibility_level, axis=1)

    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Cleaned athletes.csv -> {len(df)} rows")


def clean_users():
    path = os.path.join(DATA_DIR, "users.csv")
    if not os.path.exists(path):
        print("Skipping users.csv (not found)")
        return

    df = pd.read_csv(path, dtype=str, encoding="utf-8")
    df = normalize_columns(df)
    df = df.drop_duplicates().reset_index(drop=True)

    df = df.iloc[:100].copy().reset_index(drop=True)

    if "user_id" in df.columns:
        df["user_id"] = clean_text_series(df["user_id"])
        df = df[df["user_id"] != ""].drop_duplicates(subset=["user_id"], keep="first")

    for col in ["athlete_id", "full_name", "role", "sport", "gender", "phone_number", "age"]:
        if col in df.columns:
            df[col] = clean_text_series(df[col])

    if "email" in df.columns:
        df["email"] = clean_text_series(df["email"]).str.lower()

    if "role" in df.columns:
        df["role"] = df["role"].str.lower()

    if "governorate" in df.columns:
        df["governorate"] = clean_governorate(df["governorate"], default="Egypt")

    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Cleaned users.csv -> {len(df)} rows")


def clear_posts_and_cheers():
    posts_path = os.path.join(DATA_DIR, "posts.csv")
    if os.path.exists(posts_path):
        posts_df = pd.read_csv(posts_path, dtype=str, encoding="utf-8")
        posts_df = normalize_columns(posts_df)
        posts_df.iloc[0:0].to_csv(posts_path, index=False, encoding="utf-8")
        print("Cleared posts.csv (0 rows)")

    explicit_cheers = os.path.join(DATA_DIR, "post_cheers.csv")
    if os.path.exists(explicit_cheers):
        cheers_df = pd.read_csv(explicit_cheers, dtype=str, encoding="utf-8")
        cheers_df = normalize_columns(cheers_df)
        cheers_df.iloc[0:0].to_csv(explicit_cheers, index=False, encoding="utf-8")
        print("Cleared post_cheers.csv (0 rows)")

    if os.path.exists(DATA_DIR):
        for fname in os.listdir(DATA_DIR):
            if fname == "post_cheers.csv":
                continue
            fpath = os.path.join(DATA_DIR, fname)
            if os.path.isfile(fpath) and "cheer" in fname.lower():
                if fname.lower().endswith(".csv"):
                    cdf = pd.read_csv(fpath, dtype=str, encoding="utf-8")
                    cdf = normalize_columns(cdf)
                    cdf.iloc[0:0].to_csv(fpath, index=False, encoding="utf-8")
                    print(f"Cleared {fname} (0 rows)")
                else:
                    os.remove(fpath)
                    print(f"Removed {fname}")


if __name__ == "__main__":
    target_files = ["athletes.csv", "users.csv", "posts.csv", "post_cheers.csv"]
    if os.path.exists(DATA_DIR):
        for fname in os.listdir(DATA_DIR):
            fpath = os.path.join(DATA_DIR, fname)
            if os.path.isfile(fpath) and "cheer" in fname.lower() and fname not in target_files:
                target_files.append(fname)

    backup_files(target_files)
    clean_athletes()
    clean_users()
    clear_posts_and_cheers()
    print("All done! Backups saved in data/backups/")