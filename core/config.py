from pathlib import Path

# مسارات الفولدرات (تشتغل صح من أي مكان تشغلي منه Streamlit)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

# ألوان الهوية البصرية (Brand Palette)
PALETTE = {
    "red": "#B41515",
    "burnt": "#CA461F",
    "orange": "#F47B44",
    "beige": "#EDC39A",
    "beige_light": "#FAF3EB",
    "gold": "#FDC74F",
    "navy": "#224155",
    "blue": "#2B5C76",
    "mint": "#95C4B9",
}

SPORTS = [
    "Wushu Kung Fu",
    "Table Tennis",
    "Weightlifting",
    "Boxing",
    "Athletics",
]

SUPPORT_TYPES = [
    "Training Equipment",
    "International Travel",
    "Specialized Coaching",
    "Sports Psychology",
]

# أوزان محرك الـ Sponsor Matcher (مجموعهم = 100)
WEIGHTS = {
    "sport": 30,
    "support": 25,
    "budget": 20,
    "achievement": 15,
    "location": 10,
}

# حدود التصنيف (Thresholds)
STRONG_MIN = 75
POTENTIAL_MIN = 50

# إعدادات الخصوصية والبيزنس
K_MIN = 5
PLATFORM_FEE_RATE = 0.08  # 8% Added on Top