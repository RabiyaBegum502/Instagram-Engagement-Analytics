"""
Instagram Analytics Engine
Implements all phases from the roadmap:
  Phase 1: Engagement rate definition & benchmarking
  Phase 2: Data loading & validation
  Phase 3: Timestamp parsing & feature engineering
  Phase 4: Post type analysis
  Phase 5: Hashtag extraction & analysis
  Phase 6: Caption NLP analysis
  Phase 7: Time & day optimisation heatmap
  Phase 8: Dashboard data preparation
  Phase 9: Account comparison utilities
"""

import pandas as pd
import numpy as np
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from scipy.stats import pearsonr
import warnings
warnings.filterwarnings("ignore")


# ─── Phase 1: Engagement Rate Benchmark ──────────────────────────────────────

ENGAGEMENT_BENCHMARKS = {
    "nano"    : {"min_followers": 1_000,    "max_followers": 10_000,   "good": 5.0, "excellent": 8.0},
    "micro"   : {"min_followers": 10_000,   "max_followers": 100_000,  "good": 3.0, "excellent": 6.0},
    "macro"   : {"min_followers": 100_000,  "max_followers": 1_000_000,"good": 1.5, "excellent": 3.0},
    "mega"    : {"min_followers": 1_000_000,"max_followers": float("inf"), "good": 1.0, "excellent": 2.0},
}

def classify_account(followers):
    for tier, v in ENGAGEMENT_BENCHMARKS.items():
        if v["min_followers"] <= followers < v["max_followers"]:
            return tier
    return "mega"

def get_benchmark(followers):
    tier = classify_account(followers)
    return ENGAGEMENT_BENCHMARKS[tier]

def rate_engagement(eng_rate, followers):
    bench = get_benchmark(followers)
    if eng_rate >= bench["excellent"]:
        return "🏆 Excellent"
    elif eng_rate >= bench["good"]:
        return "✅ Good"
    elif eng_rate >= bench["good"] * 0.5:
        return "⚠️ Average"
    else:
        return "❌ Below Average"


# ─── Phase 2 & 3: Data Loading & Feature Engineering ─────────────────────────

def load_and_prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Phase 2+3: validate, parse timestamps, compute all features"""
    df = df.copy()

    # Ensure datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Phase 3 features
    df["hour"]       = df["timestamp"].dt.hour
    df["day_num"]    = df["timestamp"].dt.dayofweek
    df["day_of_week"]= df["timestamp"].dt.day_name()
    df["month"]      = df["timestamp"].dt.month
    df["month_name"] = df["timestamp"].dt.month_name()
    df["week"]       = df["timestamp"].dt.isocalendar().week.astype(int)
    df["year"]       = df["timestamp"].dt.year
    df["quarter"]    = df["timestamp"].dt.quarter

    # Recompute engagement rate to guarantee consistency
    df["engagement_rate"] = (
        (df["likes"] + df["comments"] + df["saves"]) / df["followers_at_post"] * 100
    ).round(4)

    # Reach ratio
    df["reach_ratio"] = (df["reach"] / df["followers_at_post"]).round(4)

    # Caption features
    df["caption_length"] = df["caption"].fillna("").str.len()
    df["word_count"]     = df["caption"].fillna("").str.split().str.len()
    df["emoji_count"]    = df["caption"].fillna("").apply(_count_emojis)

    # Hashtag features
    df["hashtag_count"]  = df["hashtags"].fillna("").apply(
        lambda x: len(re.findall(r"#\w+", x))
    )

    return df


def _count_emojis(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F9FF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "]+",
        flags=re.UNICODE
    )
    return len(emoji_pattern.findall(text))


# ─── Phase 4: Post Type Analysis ─────────────────────────────────────────────

def analyse_post_types(df: pd.DataFrame) -> dict:
    grp = df.groupby("post_type").agg(
        avg_engagement   =("engagement_rate", "mean"),
        median_engagement=("engagement_rate", "median"),
        avg_likes        =("likes", "mean"),
        avg_comments     =("comments", "mean"),
        avg_saves        =("saves", "mean"),
        avg_reach        =("reach", "mean"),
        total_posts      =("post_id", "count"),
        avg_reach_ratio  =("reach_ratio", "mean"),
    ).reset_index().round(4)

    grp["engagement_share"] = (grp["avg_engagement"] / grp["avg_engagement"].sum() * 100).round(2)

    # Best post type
    best = grp.loc[grp["avg_engagement"].idxmax(), "post_type"]

    return {
        "summary"   : grp.to_dict(orient="records"),
        "best_type" : best,
        "dataframe" : grp,
    }


# ─── Phase 5: Hashtag Analysis ────────────────────────────────────────────────

def analyse_hashtags(df: pd.DataFrame, top_n=30) -> dict:
    rows = []
    for _, row in df.iterrows():
        tags = re.findall(r"#\w+", str(row["hashtags"]).lower())
        for tag in tags:
            rows.append({"hashtag": tag, "engagement_rate": row["engagement_rate"], "post_id": row["post_id"]})

    if not rows:
        return {}

    tag_df = pd.DataFrame(rows)

    agg = tag_df.groupby("hashtag").agg(
        frequency       =("post_id", "count"),
        avg_engagement  =("engagement_rate", "mean"),
        median_engagement=("engagement_rate","median"),
    ).reset_index().round(4)

    # Filter tags used at least 3 times
    agg = agg[agg["frequency"] >= 3].sort_values("avg_engagement", ascending=False)

    # Classify hashtags
    def classify_hashtag(tag):
        if tag in ["#instagood","#photooftheday","#love","#beautiful","#follow","#like4like"]:
            return "Generic"
        elif any(b in tag for b in ["#nike","#apple","#adidas","#gucci","#zara"]):
            return "Branded"
        else:
            return "Niche"

    agg["category"] = agg["hashtag"].apply(classify_hashtag)
    top_tags = agg.head(top_n)

    # Frequency counter
    all_tags = [r["hashtag"] for r in rows]
    frequency = Counter(all_tags).most_common(top_n)

    return {
        "top_by_engagement" : top_tags.to_dict(orient="records"),
        "top_by_frequency"  : [{"hashtag": t, "count": c} for t, c in frequency],
        "full_dataframe"    : agg,
        "best_hashtag"      : top_tags.iloc[0]["hashtag"] if len(top_tags) > 0 else "N/A",
    }


# ─── Phase 6: Caption NLP Analysis ───────────────────────────────────────────

def analyse_captions(df: pd.DataFrame) -> dict:
    # Pearson correlation
    caption_corr, caption_p = pearsonr(df["caption_length"], df["engagement_rate"])
    emoji_corr, emoji_p     = pearsonr(df["emoji_count"],    df["engagement_rate"])
    hashtag_corr, hashtag_p = pearsonr(df["hashtag_count"],  df["engagement_rate"])
    word_corr, word_p       = pearsonr(df["word_count"],     df["engagement_rate"])

    # Caption length buckets
    df = df.copy()
    df["caption_bucket"] = pd.cut(
        df["caption_length"],
        bins=[0, 50, 150, 300, 500, 1000, 9999],
        labels=["Micro\n(<50)", "Short\n(50–150)", "Medium\n(150–300)",
                "Long\n(300–500)", "Very Long\n(500–1000)", "Essay\n(1000+)"]
    )
    bucket_eng = df.groupby("caption_bucket", observed=True)["engagement_rate"].mean().reset_index()
    best_bucket = bucket_eng.loc[bucket_eng["engagement_rate"].idxmax(), "caption_bucket"]

    # Emoji count buckets
    df["emoji_bucket"] = pd.cut(df["emoji_count"], bins=[-1,0,2,5,10,100],
                                labels=["None","1–2","3–5","6–10","10+"])
    emoji_eng = df.groupby("emoji_bucket", observed=True)["engagement_rate"].mean().reset_index()

    # Hashtag count buckets
    df["hashtag_bucket"] = pd.cut(df["hashtag_count"], bins=[-1,0,5,10,15,20,30],
                                  labels=["None","1–5","6–10","11–15","16–20","21+"])
    hashtag_eng = df.groupby("hashtag_bucket", observed=True)["engagement_rate"].mean().reset_index()

    # TF-IDF on top 20% posts
    top_posts  = df[df["engagement_rate"] >= df["engagement_rate"].quantile(0.80)]
    tfidf_phrases = _tfidf_phrases(top_posts["caption"].tolist())

    # Top 10% emoji usage
    top_10_emoji = (df[df["engagement_rate"] >= df["engagement_rate"].quantile(0.90)]["emoji_count"] > 0).mean() * 100

    return {
        "correlations": {
            "caption_length": {"r": round(caption_corr, 4), "p": round(caption_p, 4)},
            "emoji_count"   : {"r": round(emoji_corr, 4),   "p": round(emoji_p, 4)},
            "hashtag_count" : {"r": round(hashtag_corr, 4), "p": round(hashtag_p, 4)},
            "word_count"    : {"r": round(word_corr, 4),    "p": round(word_p, 4)},
        },
        "caption_by_bucket"  : bucket_eng,
        "emoji_by_bucket"    : emoji_eng,
        "hashtag_by_bucket"  : hashtag_eng,
        "best_caption_length": str(best_bucket),
        "top_tfidf_phrases"  : tfidf_phrases[:15],
        "top10_emoji_pct"    : round(top_10_emoji, 1),
        "df_with_buckets"    : df,
    }


def _tfidf_phrases(texts):
    if len(texts) < 5:
        return []
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1,2), max_features=50)
        vec.fit_transform(texts)
        scores = zip(vec.get_feature_names_out(), vec.idf_)
        return [w for w, _ in sorted(scores, key=lambda x: -x[1])][:15]
    except Exception:
        return []


# ─── Phase 7: Time & Day Optimisation ────────────────────────────────────────

def analyse_timing(df: pd.DataFrame) -> dict:
    # Heatmap: avg engagement by hour × day
    pivot = df.pivot_table(
        values="engagement_rate",
        index="hour",
        columns="day_of_week",
        aggfunc="mean",
    )
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    pivot = pivot.reindex(columns=[d for d in day_order if d in pivot.columns])

    # Best hour and day
    flat = df.groupby(["hour","day_of_week"])["engagement_rate"].mean()
    best_combo = flat.idxmax()
    best_hour, best_day = best_combo

    # Monthly trend
    monthly = df.groupby(["year","month","month_name"])["engagement_rate"].mean().reset_index()
    monthly["period"] = monthly["month_name"] + " " + monthly["year"].astype(str)

    # Hour analysis
    hourly = df.groupby("hour")["engagement_rate"].agg(["mean","std","count"]).reset_index()
    hourly.columns = ["hour","avg_engagement","std_engagement","post_count"]

    # Day analysis
    day_analysis = df.groupby("day_of_week")["engagement_rate"].agg(["mean","count"]).reset_index()
    day_analysis.columns = ["day_of_week","avg_engagement","post_count"]
    day_analysis["day_num"] = day_analysis["day_of_week"].map(
        {"Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,"Friday":4,"Saturday":5,"Sunday":6}
    )
    day_analysis = day_analysis.sort_values("day_num")

    return {
        "heatmap_pivot"  : pivot,
        "best_hour"      : best_hour,
        "best_day"       : best_day,
        "monthly_trend"  : monthly,
        "hourly_analysis": hourly,
        "day_analysis"   : day_analysis,
    }


# ─── Phase 8: Content Performance Scorecard ──────────────────────────────────

def build_scorecard(df: pd.DataFrame) -> dict:
    avg_eng   = df["engagement_rate"].mean()
    median_eng= df["engagement_rate"].median()
    best_hour = df.groupby("hour")["engagement_rate"].mean().idxmax()
    best_day  = df.groupby("day_of_week")["engagement_rate"].mean().idxmax()
    best_type = df.groupby("post_type")["engagement_rate"].mean().idxmax()
    avg_reach = df["reach_ratio"].mean()
    total_posts = len(df)
    followers = int(df["followers_at_post"].iloc[-1])

    top_posts = df.nlargest(10, "engagement_rate")[
        ["post_id","timestamp","post_type","engagement_rate","likes","comments","saves","reach","caption"]
    ]
    bottom_posts = df.nsmallest(5, "engagement_rate")[
        ["post_id","timestamp","post_type","engagement_rate","likes","comments","saves"]
    ]

    account_tier = classify_account(followers)
    bench = get_benchmark(followers)
    health_rating = rate_engagement(avg_eng, followers)

    return {
        "avg_engagement"  : round(avg_eng, 3),
        "median_engagement": round(median_eng, 3),
        "total_posts"     : total_posts,
        "followers"       : followers,
        "account_tier"    : account_tier,
        "health_rating"   : health_rating,
        "benchmark_good"  : bench["good"],
        "benchmark_excellent": bench["excellent"],
        "best_hour"       : best_hour,
        "best_day"        : best_day,
        "best_type"       : best_type,
        "avg_reach_ratio" : round(avg_reach, 3),
        "top_posts"       : top_posts,
        "bottom_posts"    : bottom_posts,
    }


# ─── Phase 8: KMeans Post Segmentation ───────────────────────────────────────

def segment_posts(df: pd.DataFrame, n_clusters=4) -> pd.DataFrame:
    features = ["engagement_rate","likes","comments","saves","reach","hashtag_count","caption_length"]
    X = df[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df = df.copy()
    df["cluster"] = km.fit_predict(X_scaled)

    # Label clusters
    cluster_eng = df.groupby("cluster")["engagement_rate"].mean()
    order = cluster_eng.rank(ascending=False).astype(int)
    labels = {c: ["🏆 Top Performer","✅ Above Average","⚠️ Average","📉 Underperformer"][v-1]
              for c, v in order.items()}
    df["performance_segment"] = df["cluster"].map(labels)
    return df


# ─── Phase 9: Account Comparison ─────────────────────────────────────────────

def compare_accounts(df_a: pd.DataFrame, df_b: pd.DataFrame, name_a="Account A", name_b="Account B") -> pd.DataFrame:
    def summarise(df, name):
        return {
            "Account"          : name,
            "Total Posts"      : len(df),
            "Avg Engagement %"  : round(df["engagement_rate"].mean(), 3),
            "Best Post Type"   : df.groupby("post_type")["engagement_rate"].mean().idxmax(),
            "Best Hour"        : df.groupby("hour")["engagement_rate"].mean().idxmax(),
            "Best Day"         : df.groupby("day_of_week")["engagement_rate"].mean().idxmax(),
            "Avg Reach Ratio"  : round(df["reach_ratio"].mean(), 3),
            "Avg Hashtags"     : round(df["hashtag_count"].mean(), 1),
            "Avg Caption Length": round(df["caption_length"].mean(), 1),
        }

    return pd.DataFrame([summarise(df_a, name_a), summarise(df_b, name_b)])


# ─── Full Pipeline ────────────────────────────────────────────────────────────

def run_full_pipeline(df: pd.DataFrame) -> dict:
    """Run all phases and return consolidated results dict"""
    print("Phase 3: Feature engineering...")
    df = load_and_prepare(df)

    print("Phase 4: Post type analysis...")
    post_type_results = analyse_post_types(df)

    print("Phase 5: Hashtag analysis...")
    hashtag_results = analyse_hashtags(df)

    print("Phase 6: Caption analysis...")
    caption_results = analyse_captions(df)
    df = caption_results.pop("df_with_buckets")  # merge back enriched df

    print("Phase 7: Timing analysis...")
    timing_results = analyse_timing(df)

    print("Phase 8: Scorecard + segmentation...")
    scorecard = build_scorecard(df)
    df = segment_posts(df)

    return {
        "df"          : df,
        "post_types"  : post_type_results,
        "hashtags"    : hashtag_results,
        "captions"    : caption_results,
        "timing"      : timing_results,
        "scorecard"   : scorecard,
    }
