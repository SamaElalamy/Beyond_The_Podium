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