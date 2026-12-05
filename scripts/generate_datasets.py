#!/usr/bin/env python3
"""
generate_datasets.py
Synthetic, relationally consistent datasets for "Beyond the Podium"
(Egypt's individual sports ecosystem MVP). All data is illustrative.

Outputs (written next to this script):
    athletes.csv, regional_facilities.csv, competitions_history.csv

Requires: pandas, numpy (random is stdlib). Seed fixed to 42.
"""
import random
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUT_DIR = Path(__file__).resolve().parent

# --------------------------------------------------------------------------
# Reference data
# --------------------------------------------------------------------------
GOVERNORATES = ["Cairo", "Giza", "Alexandria", "Dakahlia", "Gharbia",
                "Sharqia", "Ismailia", "Port Said", "Assiut", "Minya"]
REGION = {"Cairo": "Greater Cairo", "Giza": "Greater Cairo",
          "Alexandria": "Alexandria",
          "Dakahlia": "Delta", "Gharbia": "Delta", "Sharqia": "Delta",
          "Ismailia": "Canal", "Port Said": "Canal",
          "Assiut": "Upper Egypt", "Minya": "Upper Egypt"}
COORDS = {  # governorate capital / centroid (lat, lon)
    "Cairo": (30.0444, 31.2357), "Giza": (30.0131, 31.2089),
    "Alexandria": (31.2001, 29.9187), "Dakahlia": (31.0409, 31.3785),
    "Gharbia": (30.7865, 31.0004), "Sharqia": (30.5877, 31.5020),
    "Ismailia": (30.5965, 32.2715), "Port Said": (31.2653, 32.3019),
    "Assiut": (27.1809, 31.1837), "Minya": (28.1099, 30.7503),
}
BIG3 = ["Cairo", "Giza", "Alexandria"]

SPORTS = ["Wushu Kung Fu", "Table Tennis", "Athletics", "Weightlifting", "Boxing"]
# (male_count, female_count) -> 28/22/20/16/14 with 65/55/60/70/80 % male
SPORT_SPEC = {"Wushu Kung Fu": (18, 10), "Table Tennis": (12, 10),
              "Athletics": (12, 8), "Weightlifting": (11, 5), "Boxing": (11, 3)}

SPORT_SHORT = {"Wushu Kung Fu": "Wushu", "Table Tennis": "Table Tennis",
               "Athletics": "Athletics", "Weightlifting": "Weightlifting",
               "Boxing": "Boxing"}

GOV_WEIGHTS = {
    "Wushu Kung Fu": {"Dakahlia": 30, "Gharbia": 25, "Alexandria": 20, "Assiut": 15,
                      "Cairo": 3, "Sharqia": 3, "Minya": 2, "Giza": 1, "Port Said": 1, "Ismailia": 1},
    "Table Tennis":  {"Cairo": 25, "Alexandria": 22, "Port Said": 20, "Dakahlia": 15,
                      "Ismailia": 12, "Giza": 3, "Gharbia": 2, "Sharqia": 1},
    "Athletics":     {"Dakahlia": 15, "Gharbia": 15, "Sharqia": 15, "Assiut": 18, "Minya": 18,
                      "Cairo": 3, "Giza": 3, "Alexandria": 3, "Ismailia": 2, "Port Said": 2},
    "Weightlifting": {"Ismailia": 25, "Gharbia": 22, "Sharqia": 22, "Minya": 22,
                      "Cairo": 2, "Giza": 2, "Alexandria": 2, "Assiut": 2, "Dakahlia": 2},
    "Boxing":        {"Cairo": 25, "Alexandria": 25, "Port Said": 22, "Assiut": 22,
                      "Giza": 4, "Dakahlia": 2, "Minya": 2, "Gharbia": 1},
}

DISCIPLINES = {
    "Wushu Kung Fu": {
        "Male": ["Sanda 60kg", "Sanda 70kg", "Sanda 75kg", "Taolu Changquan", "Taolu Nanquan", "Taolu Taijiquan"],
        "Female": ["Sanda 52kg", "Sanda 56kg", "Sanda 60kg", "Taolu Changquan", "Taolu Nanquan", "Taolu Taijiquan"]},
    "Table Tennis": {
        "Male": ["Singles", "Doubles", "Mixed Doubles"],
        "Female": ["Singles", "Doubles", "Mixed Doubles"]},
    "Athletics": {
        "Male": ["100m Sprint", "400m", "800m", "Long Jump", "110m Hurdles", "Shot Put"],
        "Female": ["100m Sprint", "400m", "800m", "Long Jump", "100m Hurdles", "Javelin Throw"]},
    "Weightlifting": {
        "Male": ["73kg Class", "81kg Class", "89kg Class", "96kg Class"],
        "Female": ["55kg Class", "59kg Class", "64kg Class", "71kg Class"]},
    "Boxing": {
        "Male": ["Featherweight 57kg", "Lightweight 60kg", "Welterweight 67kg", "Middleweight 75kg"],
        "Female": ["Featherweight 57kg", "Lightweight 60kg", "Welterweight 67kg"]},
}

MALE_FIRST = ["Ahmed", "Mohamed", "Mahmoud", "Mostafa", "Omar", "Youssef", "Karim", "Hassan",
              "Ali", "Khaled", "Tarek", "Hossam", "Amr", "Ibrahim", "Abdelrahman", "Ziad",
              "Mazen", "Seif", "Yassin", "Adham", "Hamza", "Marwan", "Walid", "Sherif",
              "Osama", "Islam", "Ramy", "Hazem", "Bassem", "Essam", "Moataz", "Samir"]
FEMALE_FIRST = ["Fatma", "Mariam", "Nour", "Salma", "Aya", "Mona", "Hana", "Jana", "Farida",
                "Habiba", "Yasmin", "Rawan", "Nada", "Dina", "Rana", "Sara", "Heba", "Esraa",
                "Menna", "Reem", "Shahd", "Malak", "Laila", "Amira", "Basma", "Doaa", "Nourhan",
                "Sondos", "Eman", "Jouri"]
FAMILY = ["El-Sayed", "Hassan", "Abdelrahman", "Mostafa", "Salem", "Farouk", "Fahmy", "Gaber",
          "Nasr", "Khalil", "Mansour", "Abdelaziz", "Shehata", "Soliman", "Ramadan", "Zaki",
          "Attia", "Hegazy", "Badawy", "Said", "El-Masry", "Taha", "Morsy", "Lotfy", "Fouad",
          "Awad", "Barakat", "Helal", "Younis", "Darwish", "Kamel", "Metwally", "Ghanem",
          "El-Shazly", "Abou Zeid", "El-Tahan"]

FUNDING_RANGE = {"Training Equipment": (8000, 25000), "Specialized Coaching": (10000, 30000),
                 "Sports Psychology": (6000, 15000), "International Travel": (35000, 85000)}
SUPPORT_OPTIONS = ["Training Equipment", "International Travel", "Specialized Coaching", "Sports Psychology"]
SUPPORT_WEIGHTS = {"Local": [45, 5, 30, 20], "National": [30, 25, 30, 15], "International": [20, 45, 20, 15]}

EVENTS = {
    "Wushu Kung Fu": {
        "Local": ["Egypt National Qualifiers 2027", "{gov} Governorate Wushu Championship 2027", "Egyptian Wushu Youth Cup 2027"],
        "National": ["Egypt National Wushu Championship 2027", "Egypt National Qualifiers 2027", "African Wushu Championships 2027"],
        "International": ["World Wushu Championship 2027", "African Wushu Championships 2027", "Arab Games 2027"]},
    "Table Tennis": {
        "Local": ["Egypt Youth Table Tennis Qualifiers 2027", "{gov} Governorate Table Tennis Cup 2027"],
        "National": ["Egypt National Table Tennis Championship 2027", "Egypt National Qualifiers 2027", "African Youth Table Tennis Championships 2027"],
        "International": ["African Table Tennis Championships 2027", "Arab Games 2027", "World Table Tennis Championships 2027"]},
    "Athletics": {
        "Local": ["{gov} Governorate Athletics Meet 2027", "Egypt National Qualifiers 2027"],
        "National": ["Egypt National Athletics Championships 2027", "Egyptian Athletics Federation Open 2027", "African U20 Athletics Championships 2027"],
        "International": ["African Athletics Championships 2027", "Arab Athletics Championships 2027", "Arab Games 2027"]},
    "Weightlifting": {
        "Local": ["Egypt National Qualifiers 2027", "{gov} Governorate Weightlifting Cup 2027"],
        "National": ["Egypt National Weightlifting Championship 2027", "African Junior Weightlifting Championships 2027"],
        "International": ["African Weightlifting Championships 2027", "World Weightlifting Championships 2027", "Arab Games 2027"]},
    "Boxing": {
        "Local": ["{gov} Governorate Boxing Tournament 2027", "Egypt National Qualifiers 2027"],
        "National": ["Egypt National Boxing Championship 2027", "Egyptian Boxing Federation Cup 2027"],
        "International": ["African Boxing Championships 2027", "Arab Boxing Championships 2027", "Arab Games 2027"]},
}


def wchoice(options, weights):
    return random.choices(options, weights=weights, k=1)[0]


# --------------------------------------------------------------------------
# Dataset 1: athletes
# --------------------------------------------------------------------------
def make_name(gender, used):
    pool = MALE_FIRST if gender == "Male" else FEMALE_FIRST
    while True:
        first, father, family = random.choice(pool), random.choice(MALE_FIRST), random.choice(FAMILY)
        name = f"{first} {father} {family}"
        if first != father and name not in used:
            used.add(name)
            return name


def make_story(a):
    first = a["full_name"].split()[0]
    he, poss = ("He", "his") if a["gender"] == "Male" else ("She", "her")
    sport, disc, gov, event = a["sport"], a["discipline"], a["governorate"], a["upcoming_event"]
    env = {
        "Youth Center": "trains at a local youth center",
        "Self-Trained": f"trains mostly on {poss} own with limited access to coaching",
        "Specialized Club": f"trains with a specialized {SPORT_SHORT[sport]} club",
    }[a["training_environment"]]
    s1 = random.choice([
        f"{first}, {a['age']}, competes in {sport} ({disc}) out of {gov} and {env}.",
        f"A {sport} athlete from {gov}, {first} specializes in {disc} and {env}.",
    ])
    s2 = random.choice({
        "Training Equipment": [f"{he} is raising funds for better training equipment ahead of the {event}.",
                               f"{he} needs proper equipment to prepare for the {event} and keep progressing."],
        "International Travel": [f"{he} is raising travel funds to represent Egypt at the {event}.",
                                 f"{he} hopes to cover travel and entry costs for the {event}."],
        "Specialized Coaching": [f"{he} is looking for specialized coaching to sharpen {poss} {disc} ahead of the {event}.",
                                 f"{he} wants access to a specialist coach before the {event}."],
        "Sports Psychology": [f"{he} is seeking sports psychology support to handle competition pressure before the {event}.",
                              f"{he} wants a sports psychologist to build mental resilience for the {event}."],
    }[a["support_need"]])
    return f"{s1} {s2}"


def build_athletes():
    roster = []
    for sport, (m, f) in SPORT_SPEC.items():
        roster += [(sport, "Male")] * m + [(sport, "Female")] * f
    roster.remove(("Wushu Kung Fu", "Male"))          # slot taken by the spotlight row
    random.shuffle(roster)
    roster = [("Wushu Kung Fu", "Male")] + roster

    used = {"Ammar Sonbol"}
    athletes = []
    for i, (sport, gender) in enumerate(roster, start=1):
        a = {"athlete_id": f"ATH_{i:03d}", "gender": gender, "sport": sport}
        if i == 1:  # ---- Spotlight row: Ammar Sonbol ----
            a.update(
                full_name="Ammar Sonbol", age=22, governorate="Dakahlia", discipline="Sanda 70kg",
                years_competing=10, competition_level="International", total_medals=15,
                support_need="International Travel", funding_goal_egp=85000, funding_raised_egp=30000,
                upcoming_event="World Wushu Championship 2027", visibility_level="Low",
                training_environment="Youth Center", verification_status="Certificate Attached",
                short_story=("Three-time Wushu World Champion from Dakahlia who still trains at a local youth center "
                             "and rarely receives mainstream media coverage. He is raising travel funds to defend "
                             "his titles at the World Wushu Championship 2027."))
        else:
            gw = GOV_WEIGHTS[sport]
            a["full_name"] = make_name(gender, used)
            a["age"] = random.randint(15, 28)
            a["governorate"] = wchoice(list(gw), list(gw.values()))
            a["discipline"] = random.choice(DISCIPLINES[sport][gender])
            a["years_competing"] = random.randint(2, min(10, a["age"] - 10))
        athletes.append(a)

    others = [a for a in athletes if a["athlete_id"] != "ATH_001"]

    # Competition level: exactly 15 International (incl. ATH_001) / 40 National / 45 Local
    others.sort(key=lambda a: a["years_competing"] + random.uniform(-2, 2), reverse=True)
    for k, a in enumerate(others):
        a["competition_level"] = "International" if k < 14 else "National" if k < 54 else "Local"

    # Medals correlated with level and experience
    medal_range = {"Local": (1, 5), "National": (4, 12), "International": (8, 20)}
    for a in others:
        lo, hi = medal_range[a["competition_level"]]
        frac = min(1.0, max(0.0, a["years_competing"] / 10 + random.uniform(-0.2, 0.2)))
        a["total_medals"] = lo + round((hi - lo) * frac)

    # Visibility: 65 Low / 25 Medium / 10 High, with 10 "Hidden Gems" (incl. ATH_001) kept Low
    cands = sorted([a for a in others if a["competition_level"] != "Local"],
                   key=lambda a: a["total_medals"], reverse=True)
    gem_ids = {a["athlete_id"] for a in cands[:9]}
    for a in others:
        if a["athlete_id"] in gem_ids:
            a["visibility_level"] = "Low"
    rest = [a for a in others if a["athlete_id"] not in gem_ids]
    rank = {"Local": 0, "National": 1, "International": 2}
    rest.sort(key=lambda a: rank[a["competition_level"]] + random.random() * 1.5, reverse=True)
    for a in rest[:10]:
        a["visibility_level"] = "High"
    remaining = rest[10:]
    random.shuffle(remaining)
    for k, a in enumerate(remaining):
        a["visibility_level"] = "Medium" if k < 25 else "Low"

    # Verification: 60 Self-Reported / 40 Certificate Attached (ATH_001 is certified)
    ver = ["Certificate Attached"] * 39 + ["Self-Reported"] * 60
    random.shuffle(ver)

    # Remaining fields
    for a, v in zip(others, ver):
        a["verification_status"] = v
        a["support_need"] = wchoice(SUPPORT_OPTIONS, SUPPORT_WEIGHTS[a["competition_level"]])
        lo, hi = FUNDING_RANGE[a["support_need"]]
        a["funding_goal_egp"] = random.randrange(lo, hi + 1, 1000)
        max_steps = int(a["funding_goal_egp"] * 0.75 // 500)
        a["funding_raised_egp"] = random.randint(0, max_steps) * 500
        a["upcoming_event"] = random.choice(EVENTS[a["sport"]][a["competition_level"]]).format(gov=a["governorate"])
        if a["governorate"] in BIG3:
            a["training_environment"] = wchoice(["Specialized Club", "Youth Center", "Self-Trained"], [55, 30, 15])
        else:
            a["training_environment"] = wchoice(["Youth Center", "Self-Trained", "Specialized Club"], [45, 40, 15])
        a["short_story"] = make_story(a)

    cols = ["athlete_id", "full_name", "gender", "age", "governorate", "sport", "discipline",
            "years_competing", "competition_level", "total_medals", "support_need",
            "funding_goal_egp", "funding_raised_egp", "upcoming_event", "visibility_level",
            "training_environment", "verification_status", "short_story"]
    return pd.DataFrame(athletes)[cols]


# --------------------------------------------------------------------------
# Dataset 2: regional facilities (10 governorates x 5 sports = 50 rows)
# --------------------------------------------------------------------------
def build_facilities():
    rows = []
    for gov in GOVERNORATES:
        reg = REGION[gov]
        lat, lon = COORDS[gov]
        for sport in SPORTS:
            if gov in BIG3:                                   # well-served hubs (Giza included, per spec: 4-12)
                count = random.randint(4, 12)
                quality = round(random.uniform(3.4, 4.9), 1)
            elif sport == "Athletics":                        # athletics gap outside Cairo/Alexandria
                count = random.choice([0, 1])
                quality = round(random.uniform(1.2, 3.0), 1)
            elif gov == "Dakahlia" and sport == "Wushu Kung Fu":   # flagship underserved hub
                count, quality = 0, 0.0
            elif reg == "Canal":
                count = random.randint(2, 5)
                quality = round(random.uniform(2.6, 4.0), 1)
            else:                                             # Delta / Upper Egypt
                count = wchoice([0, 1, 2], [25, 45, 30])
                quality = round(random.uniform(1.2, 3.4), 1)
            if count == 0:
                quality = 0.0
            status = "None" if count == 0 else ("Limited" if count <= 2 or quality < 3.0 else "Adequate")
            rows.append({"governorate": gov, "region": reg, "latitude": lat, "longitude": lon,
                         "sport": sport, "facilities_count": count,
                         "facility_quality_score": quality, "facility_status": status})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Dataset 3: competitions history (2-5 chronological records per athlete)
# --------------------------------------------------------------------------
TOURNAMENTS = {
    "Local": ["{gov} Governorate {s} Championship", "Egyptian {s} Youth Championship"],
    "National": ["Egyptian {s} National Championship", "Egypt {s} Federation Cup", "Egyptian {s} Open"],
    "Regional": ["African {s} Championships", "Arab {s} Championships", "Pan-Arab {s} Cup"],
    "World": ["World {s} Championships"],
}
TIER_ORDER = ["Local", "National", "Regional", "World"]
TIER_WEIGHTS = {"Local": [60, 35, 5, 0], "National": [15, 55, 30, 0], "International": [0, 20, 40, 40]}
SKILL = {"Local": 0, "National": 1, "International": 2}


def build_competitions(ath):
    ids = ath["athlete_id"].tolist()
    counts = {i: wchoice([2, 3, 4, 5], [30, 35, 25, 10]) for i in ids}
    counts["ATH_001"] = 5
    others = [i for i in ids if i != "ATH_001"]
    while sum(counts.values()) > 350:
        i = random.choice([x for x in others if counts[x] > 2]); counts[i] -= 1
    while sum(counts.values()) < 250:
        i = random.choice([x for x in others if counts[x] < 5]); counts[i] += 1

    rows = []
    # Spotlight: 3x World Champion trajectory (2022, 2024, 2026 World golds)
    for y, t, m in [(2022, "World Wushu Championships", "Gold"), (2023, "African Wushu Championships", "Gold"),
                    (2024, "World Wushu Championships", "Gold"), (2025, "Arab Wushu Championships", "Gold"),
                    (2026, "World Wushu Championships", "Gold")]:
        rows.append({"athlete_id": "ATH_001", "year": y, "tournament_name": t, "medal_won": m})

    for _, a in ath[ath["athlete_id"] != "ATH_001"].iterrows():
        n, s = counts[a["athlete_id"]], SPORT_SHORT[a["sport"]]
        avail = list(range(max(2021, 2027 - a["years_competing"]), 2027))
        if n <= len(avail):
            years = sorted(random.sample(avail, n))
        else:
            years = sorted(avail + random.choices(avail, k=n - len(avail)))
        skill, seen = SKILL[a["competition_level"]], set()
        for idx, y in enumerate(years):
            t = idx / (n - 1)                                   # progress through career (0..1)
            for _ in range(6):
                tier = wchoice(TIER_ORDER, TIER_WEIGHTS[a["competition_level"]])
                name = random.choice(TOURNAMENTS[tier]).format(gov=a["governorate"], s=s)
                if (y, name) not in seen:
                    break
            seen.add((y, name))
            w = [0.10 + 0.10 * skill + 0.12 * t, 0.18 + 0.04 * skill + 0.05 * t,
                 0.30, max(0.03, 0.42 - 0.12 * skill - 0.15 * t)]
            medal = wchoice(["Gold", "Silver", "Bronze", "Finalist"], w)
            rows.append({"athlete_id": a["athlete_id"], "year": y, "tournament_name": name, "medal_won": medal})

    df = pd.DataFrame(rows)
    return df.sort_values(["athlete_id", "year"], kind="stable").reset_index(drop=True)


# --------------------------------------------------------------------------
# Main + validation
# --------------------------------------------------------------------------
def main():
    athletes = build_athletes()
    facilities = build_facilities()
    comps = build_competitions(athletes)

    athletes.to_csv(OUT_DIR / "athletes.csv", index=False)
    facilities.to_csv(OUT_DIR / "regional_facilities.csv", index=False)
    comps.to_csv(OUT_DIR / "competitions_history.csv", index=False)

    # Reload from disk; keep literal "None" (facility_status) from being parsed as NaN
    rd = lambda f: pd.read_csv(OUT_DIR / f, keep_default_na=False, na_values=[""])
    ath, fac, com = rd("athletes.csv"), rd("regional_facilities.csv"), rd("competitions_history.csv")

    # ---- integrity assertions ----
    assert len(ath) == 100 and len(fac) == 50 and 250 <= len(com) <= 350
    assert set(com["athlete_id"]) == set(ath["athlete_id"])
    assert set(ath["governorate"]) <= set(fac["governorate"])
    assert set(ath["sport"]) == set(fac["sport"])
    assert set(zip(ath["governorate"], ath["sport"])) <= set(zip(fac["governorate"], fac["sport"]))
    assert (ath["years_competing"] <= ath["age"] - 10).all()
    assert (ath["funding_raised_egp"] <= 0.75 * ath["funding_goal_egp"]).all()
    assert (ath["funding_goal_egp"] % 1000 == 0).all() and (ath["funding_raised_egp"] % 500 == 0).all()
    assert ath["full_name"].is_unique
    assert com.groupby("athlete_id").size().between(2, 5).all()

    print("=" * 64)
    print("BEYOND THE PODIUM - DATASET VALIDATION SUMMARY")
    print("=" * 64)
    print(f"\nRow counts: athletes={len(ath)} | regional_facilities={len(fac)} | competitions_history={len(com)}")
    print("\nSport x Gender (athletes):")
    print(pd.crosstab(ath["sport"], ath["gender"], margins=True))
    print("\nCompetition level:", ath["competition_level"].value_counts().to_dict())
    print("Visibility level :", ath["visibility_level"].value_counts().to_dict())
    print("Verification     :", ath["verification_status"].value_counts().to_dict())
    gems = ath[(ath["visibility_level"] == "Low") & (ath["competition_level"] != "Local") & (ath["total_medals"] >= 10)]
    print(f"Hidden Gems (Low visibility, National/International, >=10 medals): {len(gems)}")
    print("\nAthletes by governorate:", ath["governorate"].value_counts().to_dict())
    print("Facility status  :", fac["facility_status"].value_counts().to_dict())
    print("Records per athlete:", com.groupby("athlete_id").size().value_counts().sort_index().to_dict())
    print("Medals in history:", com["medal_won"].value_counts().to_dict())
    print("\nSpotlight row:")
    print(ath[ath["athlete_id"] == "ATH_001"].T.to_string(header=False))
    print("\nATH_001 history:")
    print(com[com["athlete_id"] == "ATH_001"].to_string(index=False))

    print("\nMissing values (NaN or empty strings):")
    for name, df in [("athletes", ath), ("regional_facilities", fac), ("competitions_history", com)]:
        missing = int(df.isna().sum().sum() + (df.astype(str).apply(lambda c: c.str.strip() == "")).sum().sum())
        print(f"  {name}: {missing}")
        assert missing == 0
    print("\nAll integrity checks passed. Zero missing values.")


if __name__ == "__main__":
    main()
