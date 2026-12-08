import os
import re
import hashlib
import streamlit as st
import pandas as pd
from core.analytics import compute_visibility_level

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERS_DIR = os.path.join(BASE_DIR, "data")
USERS_CSV = os.path.join(USERS_DIR, "users.csv")
ATHLETES_CSV = os.path.join(USERS_DIR, "athletes.csv")


def hash_password(password: str) -> str:
    return hashlib.sha256(str(password).strip().encode("utf-8")).hexdigest()


def is_strong_password(password: str) -> tuple[bool, str]:
    pwd = str(password or "").strip()
    if len(pwd) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", pwd):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", pwd):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", pwd):
        return False, "Password must contain at least one number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\/'`~;]", pwd):
        return False, "Password must contain at least one special character (e.g. !@#$%)."
    return True, ""


USER_COLUMNS = [
    "athlete_id", "user_id", "full_name", "email", "password",
    "role", "phone_number", "age", "sport", "gender", "governorate"
]

DEFAULT_USERS = [
    {
        "athlete_id": "ATH_101",
        "user_id": "USR_108",
        "full_name": "youssef hagag",
        "email": "zyoussefzahmed981@gmail.com",
        "password": "Pass123!",
        "role": "athlete",
        "phone_number": "+201027700839",
        "age": 18,
        "sport": "Table Tennis",
        "gender": "Male",
        "governorate": "Alexandria"
    },
    {
        "athlete_id": "",
        "user_id": "USR_109",
        "full_name": "Touch Media INT",
        "email": "info@touchmediaint.com",
        "password": "Pass123!",
        "role": "sponsor",
        "phone_number": "+20224158150",
        "age": "",
        "sport": "",
        "gender": "",
        "governorate": "Cairo"
    },
    {
        "athlete_id": "",
        "user_id": "USR_110",
        "full_name": "Platform Admin",
        "email": "admin1@btp.eg",
        "password": "Pass123!",
        "role": "admin",
        "phone_number": "+201267737826",
        "age": "",
        "sport": "",
        "gender": "",
        "governorate": ""
    }
]


def _ensure_users_csv():
    folder = os.path.dirname(USERS_CSV)
    if folder:
        os.makedirs(folder, exist_ok=True)
    if not os.path.exists(USERS_CSV):
        df = pd.DataFrame(DEFAULT_USERS, columns=USER_COLUMNS)
        df.to_csv(USERS_CSV, index=False, encoding="utf-8")


def load_users_csv():
    _ensure_users_csv()
    try:
        df = pd.read_csv(USERS_CSV, dtype=str, encoding="utf-8").fillna("")
        for col in USER_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df[USER_COLUMNS]
    except Exception:
        return pd.DataFrame(DEFAULT_USERS, columns=USER_COLUMNS)


def save_users_df(df: pd.DataFrame):
    _ensure_users_csv()
    clean_df = df[USER_COLUMNS].copy()
    clean_df.to_csv(USERS_CSV, index=False, encoding="utf-8")


def generate_next_id(series: pd.Series, prefix: str) -> str:
    nums = pd.to_numeric(
        series.astype(str).str.replace(prefix, "", regex=False).str.strip(),
        errors="coerce"
    ).dropna()
    next_num = int(nums.max()) + 1 if not nums.empty else 1
    return f"{prefix}{next_num:03d}"


class User:
    def __init__(self, user_id, full_name, email, password, role, phone_number="", governorate=""):
        self.user_id = str(user_id).strip()
        self.full_name = str(full_name).strip()
        self.email = str(email).strip().lower()
        self.password = str(password).strip()
        self.role = str(role).strip().lower()
        self.phone_number = str(phone_number).strip()
        self.governorate = str(governorate).strip()

    def allowed_pages(self):
        return []

    def can_access(self, page_name):
        return page_name in self.allowed_pages()

    def to_dict(self):
        return {
            "athlete_id": getattr(self, "athlete_id", ""),
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "password": self.password,
            "role": self.role,
            "phone_number": self.phone_number,
            "age": getattr(self, "age", ""),
            "sport": getattr(self, "sport", ""),
            "gender": getattr(self, "gender", ""),
            "governorate": self.governorate,
        }


class AthleteUser(User):
    def __init__(self, user_id, full_name, email, password, athlete_id, phone_number="", age="", sport="", gender="", governorate=""):
        super().__init__(user_id, full_name, email, password, "athlete", phone_number, governorate)
        self.athlete_id = str(athlete_id).strip()
        self.age = str(age).strip()
        self.sport = str(sport).strip()
        self.gender = str(gender).strip()

    def allowed_pages(self):
        return ["home", "athlete_profile", "my_sponsorships", "fan_arena"]


class SponsorUser(User):
    def __init__(self, user_id, full_name, email, password, phone_number="", governorate=""):
        super().__init__(user_id, full_name, email, password, "sponsor", phone_number, governorate)

    def allowed_pages(self):
        return ["home", "sponsor_matcher", "athlete_discovery", "underserved_heatmap", "fan_arena"]


class AdminUser(User):
    def __init__(self, user_id, full_name, email, password, phone_number="", governorate=""):
        super().__init__(user_id, full_name, email, password, "admin", phone_number, governorate)

    def allowed_pages(self):
        return ["admin_dashboard", "manage_users", "sponsor_matcher", "athlete_profile", "fan_arena"]


class FanUser(User):
    def __init__(self, user_id, full_name, email, password, phone_number="", governorate="", gender="", age="", sport=""):
        super().__init__(user_id, full_name, email, password, "fan", phone_number, governorate)
        self.age = str(age).strip()
        self.gender = str(gender).strip()
        self.sport = str(sport).strip()

    def allowed_pages(self):
        return ["home", "fan_arena"]


def user_from_row(row: dict) -> User:
    role = str(row.get("role", "")).strip().lower()
    if role == "athlete":
        return AthleteUser(
            row.get("user_id", ""), row.get("full_name", ""), row.get("email", ""),
            row.get("password", ""), row.get("athlete_id", ""), row.get("phone_number", ""),
            row.get("age", ""), row.get("sport", ""), row.get("gender", ""), row.get("governorate", "")
        )
    if role == "sponsor":
        return SponsorUser(
            row.get("user_id", ""), row.get("full_name", ""), row.get("email", ""),
            row.get("password", ""), row.get("phone_number", ""), row.get("governorate", "")
        )
    if role == "fan":
        return FanUser(
            row.get("user_id", ""), row.get("full_name", ""), row.get("email", ""),
            row.get("password", ""), row.get("phone_number", ""), row.get("governorate", ""),
            row.get("gender", ""), row.get("age", ""), row.get("sport", "")
        )
    return AdminUser(
        row.get("user_id", ""), row.get("full_name", ""), row.get("email", ""),
        row.get("password", ""), row.get("phone_number", ""), row.get("governorate", "")
    )


def init_auth_state():
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("current_user", None)


def logout_user():
    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None


def login_user(email: str, password: str):
    df = load_users_csv()
    email = str(email or "").strip().lower()
    raw_password = str(password or "").strip()

    if not email or not raw_password:
        return False, "Please enter your email and password.", None

    hashed_input = hash_password(raw_password)
    matched = df[
        (df["email"].str.strip().str.lower() == email) &
        (
            (df["password"].str.strip() == hashed_input) |
            (df["password"].str.strip() == raw_password)
        )
    ]
    if matched.empty:
        return False, "Invalid email or password.", None

    user_obj = user_from_row(matched.iloc[0].to_dict())
    st.session_state["authenticated"] = True
    st.session_state["current_user"] = user_obj
    return True, "Logged in successfully.", user_obj


def register_user(full_name, email, password, role, phone_number="", age="", sport="", gender="", governorate=""):
    df = load_users_csv()
    email = str(email or "").strip().lower()
    role = str(role or "").strip().lower()
    raw_password = str(password or "").strip()

    if not full_name or not email or not raw_password:
        return False, "Full name, email, and password are required.", None
    if role not in ["athlete", "sponsor", "fan"]:
        return False, "Invalid account role.", None

    valid_pwd, pwd_msg = is_strong_password(raw_password)
    if not valid_pwd:
        return False, pwd_msg, None

    secured_password = hash_password(raw_password)
    new_user_id = generate_next_id(df["user_id"], "USR_")

    if role == "athlete":
        new_athlete_id = generate_next_id(df["athlete_id"], "ATH_")
        user_obj = AthleteUser(
            new_user_id, full_name, email, secured_password, new_athlete_id,
            phone_number, age, sport, gender, governorate
        )
    elif role == "sponsor":
        user_obj = SponsorUser(new_user_id, full_name, email, secured_password, phone_number, governorate)
    elif role == "fan":
        user_obj = FanUser(
            new_user_id, full_name, email, secured_password,
            phone_number, governorate, gender, age, sport
        )
    else:
        user_obj = AdminUser(new_user_id, full_name, email, secured_password, phone_number, governorate)

    updated_df = pd.concat([df, pd.DataFrame([user_obj.to_dict()])[USER_COLUMNS]], ignore_index=True)
    save_users_df(updated_df)

    if isinstance(user_obj, AthleteUser):
        row = {
            "athlete_id": user_obj.athlete_id,
            "full_name": user_obj.full_name,
            "age": str(user_obj.age).strip() or "18",
            "sport": user_obj.sport,
            "gender": user_obj.gender,
            "governorate": user_obj.governorate,
            "visibility_level": "Low",
        }
        if os.path.exists(ATHLETES_CSV):
            ath_df = pd.read_csv(ATHLETES_CSV, dtype=str, encoding="utf-8").fillna("")
            for col in row.keys():
                if col not in ath_df.columns:
                    ath_df[col] = ""
            for col in ath_df.columns:
                if col not in row:
                    col_lower = col.lower()
                    if any(k in col_lower for k in ["funding", "goal", "raised", "medal", "count"]):
                        row[col] = "0"
                    else:
                        row[col] = "Unknown"
            ath_df = pd.concat([ath_df, pd.DataFrame([row])[ath_df.columns]], ignore_index=True)
        else:
            ath_df = pd.DataFrame([row])
        ath_df.to_csv(ATHLETES_CSV, index=False, encoding="utf-8")

    return True, "Account created successfully.", user_obj


def require_page(page_name: str):
    init_auth_state()
    user = st.session_state.get("current_user")
    if not st.session_state.get("authenticated") or user is None:
        st.markdown("<style>[data-testid='stSidebar'] {display: none;}</style>", unsafe_allow_html=True)
        st.warning("Please log in first.")
        st.stop()
    if not user.can_access(page_name):
        st.error("You do not have permission to access this page.")
        st.stop()
    apply_role_navigation(user)
    return user


def apply_role_navigation(user):
    if not user.can_access("sponsor_matcher"):
        st.markdown(
            """
            <style>
            [data-testid="stSidebarNav"] a[href*="Sponsor_Matcher"] {
                display: none !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


def update_user_profile(
    user_id: str,
    full_name: str,
    phone_number: str = "",
    governorate: str = "",
    age: str = "",
    sport: str = "",
    gender: str = "",
):
    df = load_users_csv()
    user_id = str(user_id or "").strip()
    full_name = str(full_name or "").strip()

    if not full_name:
        return False, "Full name is required.", None

    idx = df.index[df["user_id"].str.strip() == user_id].tolist()
    if not idx:
        return False, "User account not found.", None

    row_idx = idx[0]
    df.at[row_idx, "full_name"] = full_name
    df.at[row_idx, "phone_number"] = str(phone_number or "").strip()
    df.at[row_idx, "governorate"] = str(governorate or "").strip()

    role = str(df.at[row_idx, "role"]).strip().lower()
    athlete_id = str(df.at[row_idx, "athlete_id"]).strip()

    if role in ["athlete", "fan"]:
        df.at[row_idx, "age"] = str(age or "").strip()
        df.at[row_idx, "sport"] = str(sport or "").strip()
        df.at[row_idx, "gender"] = str(gender or "").strip()

    save_users_df(df)

    if role == "athlete" and athlete_id and os.path.exists(ATHLETES_CSV):
        ath_df = pd.read_csv(ATHLETES_CSV, dtype=str, encoding="utf-8").fillna("")
        ath_matches = ath_df.index[ath_df["athlete_id"].str.strip() == athlete_id].tolist()
        if ath_matches:
            a_idx = ath_matches[0]
            ath_df.at[a_idx, "full_name"] = full_name
            ath_df.at[a_idx, "governorate"] = str(governorate or "").strip()
            if "age" in ath_df.columns:
                ath_df.at[a_idx, "age"] = str(age or "").strip()
            if "sport" in ath_df.columns:
                ath_df.at[a_idx, "sport"] = str(sport or "").strip()
            if "gender" in ath_df.columns:
                ath_df.at[a_idx, "gender"] = str(gender or "").strip()
            ath_df.to_csv(ATHLETES_CSV, index=False, encoding="utf-8")

    updated_user = user_from_row(df.loc[row_idx].to_dict())
    st.session_state["current_user"] = updated_user
    return True, "Profile updated successfully.", updated_user
def complete_athlete_profile(athlete_id: str, profile_data: dict, self_reported_confirmed: bool):
    aid = str(athlete_id or "").strip()
    if not aid:
        return False, "Athlete ID is missing."
    if not self_reported_confirmed:
        return False, "Please check the self-reported confirmation box to complete your profile."
    if not os.path.exists(ATHLETES_CSV):
        return False, "Athletes data file not found."

    goal_val = float(pd.to_numeric(profile_data.get("funding_goal_egp", 0), errors="coerce") or 0.0)
    raised_val = float(pd.to_numeric(profile_data.get("funding_raised_egp", 0), errors="coerce") or 0.0)
    if goal_val <= raised_val:
        return False, "Funding Goal (EGP) must be greater than Funding Raised (EGP)."

    ath_df = pd.read_csv(ATHLETES_CSV, dtype=str, encoding="utf-8").fillna("")
    matches = ath_df.index[ath_df["athlete_id"].str.strip() == aid].tolist()
    if not matches:
        return False, "Athlete record not found."

    idx = matches[0]

    if "self_reported" in ath_df.columns:
        ath_df = ath_df.drop(columns=["self_reported"])
    if "upcoming" in ath_df.columns and "upcoming_event" in ath_df.columns:
        ath_df = ath_df.drop(columns=["upcoming"])

    has_sponsor = bool(profile_data.get("has_active_sponsor", False))
    mentions_val = int(pd.to_numeric(profile_data.get("media_mentions", 0), errors="coerce") or 0)
    followers_val = int(pd.to_numeric(profile_data.get("social_followers", 0), errors="coerce") or 0)

    visibility = compute_visibility_level(
        has_active_sponsor=has_sponsor,
        media_mentions=mentions_val,
        social_followers=followers_val,
    )

    upcoming_val = str(profile_data.get("upcoming", "")).strip()
    target_upcoming_col = "upcoming_event" if "upcoming_event" in ath_df.columns else "upcoming"

    field_map = {
        "discipline": str(profile_data.get("discipline", "")).strip(),
        "years_competing": str(profile_data.get("years_competing", 0)).strip(),
        "competition_level": str(profile_data.get("competition_level", "")).strip(),
        "total_medals": str(profile_data.get("total_medals", 0)).strip(),
        "support_need": str(profile_data.get("support_need", "")).strip(),
        "funding_goal_egp": str(goal_val),
        "funding_raised_egp": str(raised_val),
        target_upcoming_col: upcoming_val,
        "short_story": str(profile_data.get("short_story", "")).strip(),
        "has_active_sponsor": str(has_sponsor),
        "media_mentions": str(max(0, mentions_val)),
        "social_followers": str(max(0, followers_val)),
        "visibility_level": visibility,
        "verification_status": "self_reported",
        "profile_completed": "True",
    }

    env_val = str(profile_data.get("training_enviroment", "")).strip()
    if "training_enviroment" in ath_df.columns or "training_environment" not in ath_df.columns:
        field_map["training_enviroment"] = env_val
    if "training_environment" in ath_df.columns:
        field_map["training_environment"] = env_val

    for col, val in field_map.items():
        if col not in ath_df.columns:
            ath_df[col] = ""
        ath_df.at[idx, col] = val

    ath_df.to_csv(ATHLETES_CSV, index=False, encoding="utf-8")
    return True, f"Profile completed and saved as self_reported! Visibility level: {visibility}"