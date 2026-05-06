"""
Instagram Analytics - Synthetic Data Generator
Generates realistic post-level Instagram data for analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json

random.seed(42)
np.random.seed(42)

# ─── Hashtag pools ───────────────────────────────────────────────────────────
HASHTAGS_GENERAL = [
    "#instagood", "#photooftheday", "#love", "#beautiful", "#happy",
    "#fashion", "#style", "#art", "#photography", "#travel",
    "#nature", "#food", "#fitness", "#motivation", "#lifestyle",
    "#instadaily", "#follow", "#like4like", "#selfie", "#picoftheday",
]
HASHTAGS_NICHE = [
    "#streetphotography", "#portraitphotography", "#landscapephotography",
    "#foodphotography", "#travelphotography", "#ootd", "#skincare",
    "#workout", "#minimalstyle", "#architecturephotography",
    "#goldenhour", "#sunsetlovers", "#coffeelover", "#plantparent",
    "#bookstagram", "#petphotography", "#urbanphotography", "#wellness",
    "#homecooking", "#veganfood",
]
HASHTAGS_BRANDED = [
    "#nike", "#apple", "#adidas", "#gucci", "#zara", "#hm",
    "#starbucks", "#airbnb", "#sephora", "#lululemon",
]

ALL_HASHTAGS = HASHTAGS_GENERAL + HASHTAGS_NICHE + HASHTAGS_BRANDED

# ─── Caption templates ────────────────────────────────────────────────────────
CAPTION_TEMPLATES = [
    "Living my best life ✨ Every day is a new adventure and I'm here for all of it 🌟",
    "Good vibes only 🙌 Tag someone who needs to see this!",
    "Behind every successful photo is a story worth telling. Here's mine 📖",
    "This moment right here is why I do what I do 💫 Grateful for every sunrise.",
    "New week, new goals. Let's make it count! 💪",
    "Sometimes you just need to stop and appreciate the beauty around you 🌿",
    "Coffee and creativity go hand in hand ☕ Morning routine unlocked.",
    "Throwback to when life felt simpler 🌅 Do you ever feel nostalgic?",
    "Just a reminder that you are enough exactly as you are 💛",
    "Exploring new places, meeting new faces — this is the life 🗺️",
    "Recipe below! 👇 This one took three tries to perfect but SO worth it.",
    "The outfit details you've been asking about are finally in the bio link!",
    "5am club checking in 🌄 Early mornings hit different.",
    "Not all who wander are lost — but I definitely got lost finding this spot 😅",
    "Small moments, big memories. Cherish everything.",
    "Drop a 🔥 if you agree!",
    "Collab incoming 👀 Stay tuned for something special this Friday.",
    "Asked my followers what content they want to see more of. Results shocked me.",
    "This is your sign to book that trip, start that project, make that call.",
    "Less talking, more doing. Here's what happened when I went for it.",
]

EMOJIS = ["✨", "💫", "🌟", "🙌", "💪", "🔥", "❤️", "💛", "🌿", "☕", "🌅", "🗺️", "📖", "👇", "👀", "😅"]


def generate_hashtags(n=10):
    general = random.sample(HASHTAGS_GENERAL, min(5, n // 2))
    niche = random.sample(HASHTAGS_NICHE, min(4, n // 2))
    branded = random.sample(HASHTAGS_BRANDED, 1)
    pool = list(set(general + niche + branded))
    return " ".join(random.sample(pool, min(n, len(pool))))


def generate_caption(post_type):
    base = random.choice(CAPTION_TEMPLATES)
    emojis_extra = "".join(random.choices(EMOJIS, k=random.randint(0, 3)))
    if post_type == "reel":
        base = "🎬 " + base + " Save this for later!"
    elif post_type == "carousel":
        base = "Swipe → " + base + " (slide 1 of " + str(random.randint(3, 10)) + ")"
    return base + " " + emojis_extra


def generate_engagement(post_type, hour, day_of_week, followers, hashtag_count):
    """Simulate realistic engagement based on multiple factors"""
    base_rates = {"photo": 0.030, "video": 0.038, "reel": 0.065, "carousel": 0.055}
    base = base_rates.get(post_type, 0.03)

    # Time multiplier: peak hours 7-9am, 12-2pm, 6-9pm
    peak_hours = {7: 1.3, 8: 1.5, 9: 1.3, 12: 1.4, 13: 1.4, 18: 1.5, 19: 1.6, 20: 1.4, 21: 1.2}
    hour_mult = peak_hours.get(hour, 0.85)

    # Day multiplier
    day_mult = {0: 1.1, 1: 1.05, 2: 1.0, 3: 1.15, 4: 1.2, 5: 1.3, 6: 1.25}.get(day_of_week, 1.0)

    # Hashtag effect (sweet spot: 8-15 hashtags)
    if 8 <= hashtag_count <= 15:
        hashtag_mult = 1.15
    elif hashtag_count > 20:
        hashtag_mult = 0.95
    else:
        hashtag_mult = 1.0

    engagement_rate = base * hour_mult * day_mult * hashtag_mult
    engagement_rate += np.random.normal(0, 0.005)
    engagement_rate = max(0.005, min(0.15, engagement_rate))

    total_interactions = int(followers * engagement_rate)
    likes = int(total_interactions * np.random.uniform(0.70, 0.85))
    comments = int(total_interactions * np.random.uniform(0.05, 0.12))
    saves = int(total_interactions * np.random.uniform(0.08, 0.20))
    shares = int(total_interactions * np.random.uniform(0.02, 0.08))

    reach_mult = np.random.uniform(1.5, 4.5)
    reach = int(followers * reach_mult * engagement_rate * 10)
    impressions = int(reach * np.random.uniform(1.1, 1.8))

    return likes, comments, saves, shares, reach, impressions, engagement_rate


def generate_dataset(n_posts=1200, followers=45000):
    records = []
    post_types = ["photo", "video", "reel", "carousel"]
    type_weights = [0.40, 0.20, 0.25, 0.15]

    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)

    for i in range(n_posts):
        # Random timestamp
        delta = end_date - start_date
        random_days = random.randint(0, delta.days)
        base_date = start_date + timedelta(days=random_days)
        # Bias towards peak hours
        hour = random.choices(
            range(24),
            weights=[0.5, 0.3, 0.2, 0.2, 0.3, 0.5, 1.0, 2.0, 2.5, 2.0, 1.5, 1.5,
                     2.0, 2.0, 1.5, 1.5, 1.5, 2.0, 2.5, 2.5, 2.0, 1.8, 1.5, 1.0]
        )[0]
        minute = random.randint(0, 59)
        timestamp = base_date.replace(hour=hour, minute=minute)

        post_type = random.choices(post_types, weights=type_weights)[0]
        hashtag_str = generate_hashtags(random.randint(5, 25))
        hashtag_count = len(hashtag_str.split())
        caption = generate_caption(post_type)

        # Follower drift over time
        months_elapsed = (timestamp - start_date).days / 30
        current_followers = int(followers * (1 + 0.02 * months_elapsed))

        likes, comments, saves, shares, reach, impressions, eng_rate = generate_engagement(
            post_type, hour, timestamp.weekday(), current_followers, hashtag_count
        )

        # Video duration (for reels/videos)
        if post_type == "reel":
            video_duration = random.randint(15, 90)
        elif post_type == "video":
            video_duration = random.randint(30, 180)
        else:
            video_duration = None

        records.append({
            "post_id": f"POST_{i+1:04d}",
            "timestamp": timestamp,
            "post_type": post_type,
            "likes": likes,
            "comments": comments,
            "saves": saves,
            "shares": shares,
            "reach": reach,
            "impressions": impressions,
            "followers_at_post": current_followers,
            "engagement_rate": round(eng_rate * 100, 4),
            "caption": caption,
            "caption_length": len(caption),
            "word_count": len(caption.split()),
            "hashtags": hashtag_str,
            "hashtag_count": hashtag_count,
            "emoji_count": sum(caption.count(e) for e in EMOJIS),
            "video_duration": video_duration,
            "hour": hour,
            "day_of_week": timestamp.strftime("%A"),
            "day_num": timestamp.weekday(),
            "month": timestamp.month,
            "month_name": timestamp.strftime("%B"),
            "week": timestamp.isocalendar()[1],
            "year": timestamp.year,
        })

    df = pd.DataFrame(records).sort_values("timestamp").reset_index(drop=True)
    return df


if __name__ == "__main__":
    print("Generating Instagram dataset...")
    df = generate_dataset(n_posts=1200)
    df.to_csv("instagram_posts.csv", index=False)
    print(f"✅ Generated {len(df)} posts → instagram_posts.csv")
    print(df.describe())
