# 📊 Instagram Engagement Analytics

A full-stack data analytics project that transforms Instagram post-level data into actionable insights via an interactive dashboard.

## 🗂️ Project Structure

```
instagram_analytics/
├── app.py                    # Streamlit dashboard (Phase 8)
├── requirements.txt
├── data/
│   └── generate_data.py      # Synthetic data generator
├── modules/
│   └── analytics.py          # Full analytics engine (Phases 1–9)
└── notebooks/
    └── EDA_Analysis.ipynb    # Jupyter EDA notebook
```

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch dashboard
streamlit run app.py
```

## 📋 Phases Implemented

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Engagement Rate Definition & Benchmarking | ✅ |
| 2 | Data Loading & Validation | ✅ |
| 3 | Timestamp Parsing & Feature Engineering | ✅ |
| 4 | Post Type Analysis with Charts | ✅ |
| 5 | Hashtag Extraction & Performance Ranking | ✅ |
| 6 | Caption NLP (Pearson Corr + TF-IDF) | ✅ |
| 7 | Timing Heatmap & Monthly Trend | ✅ |
| 8 | Full Dashboard + KMeans Segmentation | ✅ |
| 9 | Account / Period Comparison | ✅ |

## 📊 Dashboard Tabs

- **Overview** — Account scorecard, KPIs, top posts
- **Post Types** — Engagement by format (photo/video/reel/carousel)
- **Hashtags** — Top 20 by engagement and frequency, TF-IDF analysis
- **Captions** — Length, emoji, hashtag count correlation with engagement
- **Timing** — Heatmap hour×day, monthly trends, peak hours
- **Segmentation** — KMeans clusters: Top Performer, Above Average, Average, Underperformer
- **Account Compare** — Split-period A/B comparison

## 📥 Using Your Own Data

Upload a CSV with these columns:

| Column | Type | Description |
|--------|------|-------------|
| `post_id` | string | Unique post identifier |
| `timestamp` | datetime | Post date/time |
| `post_type` | string | photo/video/reel/carousel |
| `likes` | int | Like count |
| `comments` | int | Comment count |
| `saves` | int | Save count |
| `shares` | int | Share count |
| `reach` | int | Unique accounts reached |
| `followers_at_post` | int | Follower count at time of post |
| `caption` | string | Full caption text |
| `hashtags` | string | Space-separated hashtags |

## 🔬 Algorithms Used

- **Pearson Correlation** — Caption length, emoji count, hashtag count vs. engagement
- **TF-IDF** — High-engagement phrase extraction from top 20% posts
- **KMeans Clustering** — 4-segment post performance classification
- **Pivot Table Aggregation** — Hour × day engagement heatmap

## 📈 Evaluation Metrics

- Average Engagement Rate % by post type
- Best Hour/Day combination
- Top 20 hashtags by avg engagement
- Caption length sweet spot
- Emoji usage in top 10% posts
- Reach-to-follower ratio

## 🛠️ Tech Stack

Python | Pandas | Plotly | Seaborn | Streamlit | scikit-learn | NLTK | SciPy
