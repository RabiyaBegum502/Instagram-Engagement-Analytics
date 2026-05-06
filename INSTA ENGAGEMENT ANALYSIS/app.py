"""
Instagram Engagement Analytics Dashboard
Full Streamlit application implementing Phase 8 dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os, warnings
warnings.filterwarnings("ignore")

# ── Path setup — works regardless of where streamlit is launched from ────────
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.chdir(_HERE)  # make CWD the project folder

from modules.analytics import run_full_pipeline, compare_accounts
from data.generate_data import generate_dataset

# ── Theme / palette ──────────────────────────────────────────────────────────
PALETTE = {
    "reel"    : "#E040FB",
    "carousel": "#00BCD4",
    "video"   : "#FF7043",
    "photo"   : "#66BB6A",
}
BG        = "#0D0D0D"
CARD_BG   = "#1A1A2E"
ACCENT    = "#E040FB"
TEXT      = "#F0F0F0"
MUTED     = "#888888"
PLOTLY_BG = "rgba(0,0,0,0)"
FONT      = "DM Sans"

PLOT_LAYOUT = dict(
    paper_bgcolor=PLOTLY_BG,
    plot_bgcolor =PLOTLY_BG,
    font_color   =TEXT,
    font_family  =FONT,
    margin       =dict(l=30, r=30, t=40, b=30),
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title ="Instagram Analytics",
    page_icon  ="📊",
    layout     ="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.stApp { background: #0D0D0D; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111128 !important;
    border-right: 1px solid #2a2a4a;
}

/* Cards */
.metric-card {
    background: linear-gradient(135deg, #1A1A2E 0%, #16213E 100%);
    border: 1px solid #2a2a4a;
    border-radius: 16px;
    padding: 20px 24px;
    margin: 6px 0;
    transition: transform 0.2s, box-shadow 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(224,64,251,0.15);
}
.metric-title {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #888;
    margin-bottom: 8px;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 32px;
    font-weight: 700;
    background: linear-gradient(135deg, #E040FB, #00BCD4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}
.metric-sub {
    font-size: 12px;
    color: #888;
    margin-top: 4px;
}

/* Section headers */
.section-header {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: #F0F0F0;
    padding: 24px 0 12px 0;
    border-bottom: 2px solid #E040FB;
    margin-bottom: 20px;
}
.sub-header {
    font-size: 14px;
    color: #888;
    margin-top: -8px;
    margin-bottom: 16px;
}

/* Highlight badges */
.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin: 2px;
}
.badge-purple { background: rgba(224,64,251,0.2); color: #E040FB; border: 1px solid #E040FB; }
.badge-cyan   { background: rgba(0,188,212,0.2);  color: #00BCD4; border: 1px solid #00BCD4; }
.badge-green  { background: rgba(102,187,106,0.2);color: #66BB6A; border: 1px solid #66BB6A; }
.badge-orange { background: rgba(255,112,67,0.2); color: #FF7043; border: 1px solid #FF7043; }

/* Dividers */
.divider { border: none; border-top: 1px solid #2a2a4a; margin: 24px 0; }

/* Insight boxes */
.insight-box {
    background: linear-gradient(135deg, rgba(224,64,251,0.08), rgba(0,188,212,0.08));
    border: 1px solid rgba(224,64,251,0.3);
    border-radius: 12px;
    padding: 16px 20px;
    margin: 12px 0;
    font-size: 14px;
    color: #E0E0E0;
}
.insight-box strong { color: #E040FB; }

/* Dataframe */
.stDataFrame { border-radius: 12px; overflow: hidden; }

/* Tabs */
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif;
    font-weight: 600;
    color: #888;
}
.stTabs [aria-selected="true"] { color: #E040FB !important; }
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def load_data(uploaded=None, n_posts=1200):
    if uploaded is not None:
        df = pd.read_csv(uploaded)
    else:
        df = generate_dataset(n_posts=n_posts)
    results = run_full_pipeline(df)
    return results


# ── Helpers ───────────────────────────────────────────────────────────────────

def metric_card(title, value, sub=""):
    return f"""<div class="metric-card">
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{sub}</div>
    </div>"""

def section_header(title, subtitle=""):
    sub = f'<div class="sub-header">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="section-header">{title}</div>{sub}', unsafe_allow_html=True)

def insight(text):
    st.markdown(f'<div class="insight-box">{text}</div>', unsafe_allow_html=True)

def styled_bar(df, x, y, color_col=None, color_map=None, title="", h=340):
    if color_col and color_map:
        fig = px.bar(df, x=x, y=y, color=color_col, color_discrete_map=color_map, title=title)
    else:
        fig = px.bar(df, x=x, y=y, title=title,
                     color=y, color_continuous_scale=["#E040FB","#00BCD4"])
        fig.update_coloraxes(showscale=False)
    fig.update_layout(**PLOT_LAYOUT, height=h, title_font_size=14)
    fig.update_traces(marker_line_width=0)
    return fig


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 📊 Instagram Analytics")
    st.markdown("---")

    uploaded = st.file_uploader("Upload your CSV", type=["csv"],
                                help="Columns: post_type, timestamp, likes, comments, saves, reach, caption, hashtags, followers_at_post")

    n_posts = st.slider("Synthetic posts to generate", 500, 3000, 1200, 100,
                        disabled=uploaded is not None)

    st.markdown("---")
    st.markdown("### Filters")

    with st.spinner("Running analytics pipeline…"):
        results = load_data(uploaded, n_posts)

    df     = results["df"]
    sc     = results["scorecard"]
    pt     = results["post_types"]
    ht     = results["hashtags"]
    cap    = results["captions"]
    timing = results["timing"]

    # Sidebar filters
    all_types = sorted(df["post_type"].unique())
    sel_types = st.multiselect("Post Types", all_types, default=all_types)

    date_range = st.date_input("Date Range",
        value=(df["timestamp"].min().date(), df["timestamp"].max().date()),
        min_value=df["timestamp"].min().date(),
        max_value=df["timestamp"].max().date())

    st.markdown("---")
    st.markdown(f"""
    <div style="color:#888;font-size:12px;">
    <b style="color:#E040FB;">Account Health</b><br>
    {sc['health_rating']}<br>
    Tier: <b style="color:#00BCD4;">{sc['account_tier'].title()}</b>
    </div>
    """, unsafe_allow_html=True)


# ── Apply filters ──────────────────────────────────────────────────────────────

mask = (
    df["post_type"].isin(sel_types) &
    (df["timestamp"].dt.date >= date_range[0]) &
    (df["timestamp"].dt.date <= date_range[1])
)
df_f = df[mask].copy()


# ── Hero header ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:32px 0 8px 0;">
    <h1 style="font-family:'Space Grotesk',sans-serif;font-size:40px;font-weight:700;
               background:linear-gradient(135deg,#E040FB,#00BCD4);
               -webkit-background-clip:text;-webkit-text-fill-color:transparent;
               margin:0;line-height:1.1;">
        Instagram Engagement Analytics
    </h1>
    <p style="color:#888;font-size:15px;margin-top:8px;">
        Data-driven insights for content strategy · Post performance · Audience optimisation
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ╔══════════════════════════════════════════════════════════════════════════════
# ║  TAB NAVIGATION
# ╚══════════════════════════════════════════════════════════════════════════════
tabs = st.tabs([
    "🏠 Overview",
    "📱 Post Types",
    "🏷️ Hashtags",
    "📝 Captions",
    "⏰ Timing",
    "🔮 Segmentation",
    "📊 Account Compare",
])


# ════════════════════════════════════════════════════════
#  TAB 0: Overview / Scorecard
# ════════════════════════════════════════════════════════
with tabs[0]:
    section_header("📋 Account Scorecard", "Key performance indicators at a glance")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(metric_card("Avg Engagement Rate", f"{sc['avg_engagement']:.2f}%",
                                f"Benchmark: {sc['benchmark_good']}% = Good"), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_card("Total Posts Analysed", f"{len(df_f):,}",
                                f"Followers: {sc['followers']:,}"), unsafe_allow_html=True)
    with c3:
        st.markdown(metric_card("Best Post Type", sc["best_type"].title(),
                                f"Highest avg engagement"), unsafe_allow_html=True)
    with c4:
        st.markdown(metric_card("Avg Reach Ratio", f"{sc['avg_reach_ratio']:.2f}x",
                                "Reach ÷ Followers"), unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(metric_card("Best Posting Hour", f"{sc['best_hour']}:00",
                                "Peak engagement hour"), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_card("Best Day of Week", sc["best_day"],
                                "Highest avg engagement"), unsafe_allow_html=True)
    with c3:
        st.markdown(metric_card("Account Health", sc["health_rating"],
                                f"Tier: {sc['account_tier'].title()}"), unsafe_allow_html=True)

    # Insights
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("💡 Key Insights")

    col_a, col_b = st.columns(2)
    with col_a:
        insight(f"📱 <strong>{sc['best_type'].title()}s</strong> drive the highest engagement. Prioritise this format in your content calendar.")
        insight(f"⏰ Post at <strong>{sc['best_hour']}:00 on {sc['best_day']}</strong> for maximum reach and engagement.")
        insight(f"📈 Your account is classified as <strong>{sc['account_tier'].title()}</strong>. Industry benchmark for your tier: <strong>{sc['benchmark_good']}% = Good</strong>, <strong>{sc['benchmark_excellent']}% = Excellent</strong>.")

    with col_b:
        corr_cap = cap["correlations"]["caption_length"]["r"]
        corr_emoji = cap["correlations"]["emoji_count"]["r"]
        insight(f"📝 Caption length has a <strong>{'positive' if corr_cap > 0 else 'negative'}</strong> correlation with engagement (r={corr_cap}).")
        insight(f"😀 Emoji usage {'positively' if corr_emoji > 0 else 'negatively'} correlates with engagement (r={corr_emoji}). <strong>{cap['top10_emoji_pct']}%</strong> of top-10% posts use emojis.")
        if ht and "best_hashtag" in ht:
            insight(f"🏷️ Top performing hashtag: <strong>{ht['best_hashtag']}</strong>. Optimal hashtag count: <strong>8–15 per post</strong>.")

    # Engagement distribution
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("📈 Engagement Distribution")

    fig = px.histogram(df_f, x="engagement_rate", nbins=50, color="post_type",
                       color_discrete_map=PALETTE,
                       labels={"engagement_rate": "Engagement Rate (%)", "count": "Posts"},
                       title="Distribution of Engagement Rates by Post Type")
    fig.update_layout(**PLOT_LAYOUT, height=360, bargap=0.05)
    st.plotly_chart(fig, use_container_width=True)

    # Top 10 posts table
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("🏆 Top 10 Performing Posts")
    top = sc["top_posts"].copy()
    top["timestamp"] = top["timestamp"].dt.strftime("%d %b %Y %H:%M")
    top["engagement_rate"] = top["engagement_rate"].apply(lambda x: f"{x:.3f}%")
    top["caption"] = top["caption"].str[:60] + "…"
    st.dataframe(top.rename(columns={
        "post_id":"ID","timestamp":"Posted","post_type":"Type",
        "engagement_rate":"Eng. Rate","likes":"Likes","comments":"Comments",
        "saves":"Saves","reach":"Reach","caption":"Caption Preview"
    }), use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════
#  TAB 1: Post Types
# ════════════════════════════════════════════════════════
with tabs[1]:
    section_header("📱 Post Type Analysis", "Engagement performance by content format")

    pt_df = pd.DataFrame(pt["summary"])

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(pt_df, x="post_type", y="avg_engagement",
                     color="post_type", color_discrete_map=PALETTE,
                     text=pt_df["avg_engagement"].apply(lambda x: f"{x:.2f}%"),
                     title="Average Engagement Rate by Post Type")
        fig.update_traces(textposition="outside")
        fig.update_layout(**PLOT_LAYOUT, height=360, showlegend=False,
                          xaxis_title="Post Type", yaxis_title="Avg Engagement %")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.pie(pt_df, names="post_type", values="total_posts",
                     color="post_type", color_discrete_map=PALETTE,
                     title="Post Type Distribution", hole=0.5)
        fig.update_layout(**PLOT_LAYOUT, height=360)
        st.plotly_chart(fig, use_container_width=True)

    # Grouped bar: likes / comments / saves
    metrics = ["avg_likes", "avg_comments", "avg_saves"]
    melt = pt_df.melt(id_vars="post_type", value_vars=metrics,
                      var_name="Metric", value_name="Avg Count")
    melt["Metric"] = melt["Metric"].str.replace("avg_","").str.title()
    fig = px.bar(melt, x="Metric", y="Avg Count", color="post_type",
                 color_discrete_map=PALETTE, barmode="group",
                 title="Average Interactions by Post Type")
    fig.update_layout(**PLOT_LAYOUT, height=360)
    st.plotly_chart(fig, use_container_width=True)

    # Reach ratio
    fig = px.bar(pt_df, x="post_type", y="avg_reach_ratio",
                 color="post_type", color_discrete_map=PALETTE,
                 title="Average Reach Ratio (Reach ÷ Followers)")
    fig.update_layout(**PLOT_LAYOUT, height=300, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("📋 Post Type Summary Table")
    display_pt = pt_df.copy()
    display_pt = display_pt.rename(columns={
        "post_type":"Type","avg_engagement":"Avg Eng %","median_engagement":"Median Eng %",
        "avg_likes":"Avg Likes","avg_comments":"Avg Comments","avg_saves":"Avg Saves",
        "avg_reach":"Avg Reach","total_posts":"Posts","avg_reach_ratio":"Reach Ratio"
    })
    st.dataframe(display_pt, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════
#  TAB 2: Hashtags
# ════════════════════════════════════════════════════════
with tabs[2]:
    section_header("🏷️ Hashtag Analysis", "Which hashtags drive the most engagement?")

    if ht:
        top_eng = pd.DataFrame(ht["top_by_engagement"][:20])
        top_freq = pd.DataFrame(ht["top_by_frequency"][:20])

        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(top_eng, x="avg_engagement", y="hashtag",
                         orientation="h", color="avg_engagement",
                         color_continuous_scale=["#1A1A2E","#E040FB"],
                         title="Top 20 Hashtags by Avg Engagement")
            fig.update_coloraxes(showscale=False)
            fig.update_layout(**PLOT_LAYOUT, height=560, yaxis={"categoryorder":"total ascending"},
                              xaxis_title="Avg Engagement %", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig = px.bar(top_freq, x="count", y="hashtag",
                         orientation="h", color="count",
                         color_continuous_scale=["#1A1A2E","#00BCD4"],
                         title="Top 20 Hashtags by Frequency")
            fig.update_coloraxes(showscale=False)
            fig.update_layout(**PLOT_LAYOUT, height=560, yaxis={"categoryorder":"total ascending"},
                              xaxis_title="Post Count", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

        # Category breakdown
        cat_df = top_eng.groupby("category")["avg_engagement"].mean().reset_index()
        fig = px.pie(cat_df, names="category", values="avg_engagement",
                     color_discrete_sequence=["#E040FB","#00BCD4","#66BB6A"],
                     title="Avg Engagement by Hashtag Category", hole=0.5)
        fig.update_layout(**PLOT_LAYOUT, height=300)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        section_header("📋 Full Hashtag Table")
        full = results["hashtags"]["full_dataframe"].head(50)
        st.dataframe(full.rename(columns={
            "hashtag":"Hashtag","frequency":"Frequency",
            "avg_engagement":"Avg Eng %","median_engagement":"Median Eng %","category":"Category"
        }), use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════
#  TAB 3: Caption Analysis
# ════════════════════════════════════════════════════════
with tabs[3]:
    section_header("📝 Caption & NLP Analysis", "How caption style affects engagement")

    corr = cap["correlations"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        r = corr["caption_length"]["r"]
        st.markdown(metric_card("Caption Length Corr.", f"r = {r:+.3f}",
                                "vs Engagement Rate"), unsafe_allow_html=True)
    with c2:
        r = corr["emoji_count"]["r"]
        st.markdown(metric_card("Emoji Count Corr.", f"r = {r:+.3f}",
                                "vs Engagement Rate"), unsafe_allow_html=True)
    with c3:
        r = corr["hashtag_count"]["r"]
        st.markdown(metric_card("Hashtag Count Corr.", f"r = {r:+.3f}",
                                "vs Engagement Rate"), unsafe_allow_html=True)
    with c4:
        r = corr["word_count"]["r"]
        st.markdown(metric_card("Word Count Corr.", f"r = {r:+.3f}",
                                "vs Engagement Rate"), unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        bucket_df = cap["caption_by_bucket"]
        fig = px.bar(bucket_df, x="caption_bucket", y="engagement_rate",
                     color="engagement_rate", color_continuous_scale=["#1A1A2E","#E040FB"],
                     title="Avg Engagement by Caption Length")
        fig.update_coloraxes(showscale=False)
        fig.update_layout(**PLOT_LAYOUT, height=360,
                          xaxis_title="Caption Length", yaxis_title="Avg Engagement %")
        st.plotly_chart(fig, use_container_width=True)
        insight(f"📝 Best caption length: <strong>{cap['best_caption_length']}</strong> characters for max engagement.")

    with c2:
        emoji_df = cap["emoji_by_bucket"]
        fig = px.bar(emoji_df, x="emoji_bucket", y="engagement_rate",
                     color="engagement_rate", color_continuous_scale=["#1A1A2E","#00BCD4"],
                     title="Avg Engagement by Emoji Count")
        fig.update_coloraxes(showscale=False)
        fig.update_layout(**PLOT_LAYOUT, height=360,
                          xaxis_title="Emojis per Caption", yaxis_title="Avg Engagement %")
        st.plotly_chart(fig, use_container_width=True)
        insight(f"😀 <strong>{cap['top10_emoji_pct']}%</strong> of top-10% posts use at least one emoji.")

    # Hashtag count sweet spot
    hash_df = cap["hashtag_by_bucket"]
    fig = px.bar(hash_df, x="hashtag_bucket", y="engagement_rate",
                 color="engagement_rate", color_continuous_scale=["#1A1A2E","#66BB6A"],
                 title="Avg Engagement by Number of Hashtags Used")
    fig.update_coloraxes(showscale=False)
    fig.update_layout(**PLOT_LAYOUT, height=320,
                      xaxis_title="Hashtags per Post", yaxis_title="Avg Engagement %")
    st.plotly_chart(fig, use_container_width=True)

    # Scatter: caption length vs engagement
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("Scatter: Caption Length vs Engagement")
    fig = px.scatter(df_f.sample(min(600, len(df_f)), random_state=42),
                     x="caption_length", y="engagement_rate",
                     color="post_type", color_discrete_map=PALETTE,
                     opacity=0.6, trendline="ols",
                     labels={"caption_length":"Caption Length (chars)","engagement_rate":"Engagement Rate %"},
                     title="Caption Length vs Engagement Rate")
    fig.update_layout(**PLOT_LAYOUT, height=380)
    st.plotly_chart(fig, use_container_width=True)

    # TF-IDF phrases
    if cap.get("top_tfidf_phrases"):
        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        section_header("🔍 High-Engagement Caption Phrases (TF-IDF)")
        st.markdown("Words and phrases most associated with top-performing captions:")
        badges = " ".join(
            f'<span class="badge badge-{"purple" if i%4==0 else "cyan" if i%4==1 else "green" if i%4==2 else "orange"}">{p}</span>'
            for i, p in enumerate(cap["top_tfidf_phrases"])
        )
        st.markdown(badges, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
#  TAB 4: Timing
# ════════════════════════════════════════════════════════
with tabs[4]:
    section_header("⏰ Optimal Posting Times", "When to post for maximum engagement")

    pivot = timing["heatmap_pivot"]

    fig = go.Figure(data=go.Heatmap(
        z    =pivot.values,
        x    =pivot.columns.tolist(),
        y    =pivot.index.tolist(),
        colorscale=[
            [0.0, "#0D0D0D"], [0.3, "#1A1A2E"], [0.6, "#6A0080"],
            [0.8, "#E040FB"], [1.0, "#FFFFFF"]
        ],
        hoverongaps=False,
        hovertemplate="<b>%{x}</b> %{y}:00<br>Avg Engagement: %{z:.3f}%<extra></extra>",
        colorbar=dict(tickfont=dict(color=TEXT), outlinewidth=0),
    ))
    fig.update_layout(
        **PLOT_LAYOUT, height=520,
        title="Engagement Heatmap: Hour × Day of Week",
        xaxis_title="Day of Week", yaxis_title="Hour of Day",
        yaxis=dict(tickmode="linear", dtick=2, autorange="reversed"),
    )
    st.plotly_chart(fig, use_container_width=True)

    insight(f"⏰ Best time to post: <strong>{timing['best_day']} at {timing['best_hour']}:00</strong> — highest average engagement across the dataset.")

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        hourly = timing["hourly_analysis"]
        fig = px.line(hourly, x="hour", y="avg_engagement",
                      title="Avg Engagement by Hour of Day",
                      markers=True,
                      color_discrete_sequence=["#E040FB"])
        fig.add_hrect(y0=hourly["avg_engagement"].mean(), y1=hourly["avg_engagement"].mean(),
                      line_color="#888", line_dash="dot")
        fig.update_layout(**PLOT_LAYOUT, height=340,
                          xaxis_title="Hour (24h)", yaxis_title="Avg Engagement %")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        day_df = timing["day_analysis"]
        fig = px.bar(day_df, x="day_of_week", y="avg_engagement",
                     color="avg_engagement", color_continuous_scale=["#1A1A2E","#00BCD4"],
                     title="Avg Engagement by Day of Week")
        fig.update_coloraxes(showscale=False)
        fig.update_layout(**PLOT_LAYOUT, height=340,
                          xaxis_title="", yaxis_title="Avg Engagement %")
        st.plotly_chart(fig, use_container_width=True)

    # Monthly trend
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    section_header("📅 Monthly Engagement Trend")
    monthly = timing["monthly_trend"].sort_values(["year","month"])
    fig = px.line(monthly, x="period", y="engagement_rate",
                  color_discrete_sequence=["#E040FB"],
                  markers=True,
                  title="Monthly Average Engagement Rate Trend")
    fig.update_layout(**PLOT_LAYOUT, height=360,
                      xaxis=dict(tickangle=-45), xaxis_title="Month", yaxis_title="Avg Engagement %")
    st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════════
#  TAB 5: Segmentation (KMeans)
# ════════════════════════════════════════════════════════
with tabs[5]:
    section_header("🔮 Post Performance Segmentation", "KMeans clustering of content performance")

    seg_df = df_f.copy()
    seg_counts = seg_df["performance_segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Count"]

    c1, c2 = st.columns(2)
    with c1:
        seg_colors = {
            "🏆 Top Performer"  :"#E040FB",
            "✅ Above Average"  :"#00BCD4",
            "⚠️ Average"        :"#FFB300",
            "📉 Underperformer" :"#FF7043",
        }
        fig = px.pie(seg_counts, names="Segment", values="Count",
                     color="Segment", color_discrete_map=seg_colors,
                     title="Post Segments Distribution", hole=0.5)
        fig.update_layout(**PLOT_LAYOUT, height=380)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        seg_stats = seg_df.groupby("performance_segment")["engagement_rate"].agg(
            ["mean","median","count"]).reset_index()
        seg_stats.columns = ["Segment","Avg Eng %","Median Eng %","Posts"]
        fig = px.bar(seg_stats, x="Segment", y="Avg Eng %",
                     color="Segment", color_discrete_map=seg_colors,
                     title="Avg Engagement by Segment")
        fig.update_layout(**PLOT_LAYOUT, height=380, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Scatter: likes vs saves coloured by segment
    fig = px.scatter(seg_df.sample(min(500, len(seg_df)), random_state=42),
                     x="likes", y="saves", color="performance_segment",
                     color_discrete_map=seg_colors,
                     size="engagement_rate", opacity=0.7,
                     title="Likes vs Saves — Coloured by Performance Segment",
                     labels={"likes":"Likes","saves":"Saves"})
    fig.update_layout(**PLOT_LAYOUT, height=420)
    st.plotly_chart(fig, use_container_width=True)

    # Per-type segment breakdown
    cross = pd.crosstab(seg_df["post_type"], seg_df["performance_segment"])
    cross_pct = cross.div(cross.sum(axis=1), axis=0) * 100

    fig = go.Figure()
    for seg, col in seg_colors.items():
        if seg in cross_pct.columns:
            fig.add_trace(go.Bar(name=seg, x=cross_pct.index,
                                 y=cross_pct[seg], marker_color=col))
    fig.update_layout(**PLOT_LAYOUT, barmode="stack", height=360,
                      title="Segment Distribution Within Each Post Type",
                      xaxis_title="Post Type", yaxis_title="% of Posts")
    st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════════
#  TAB 6: Account Comparison (Phase 9)
# ════════════════════════════════════════════════════════
with tabs[6]:
    section_header("📊 Account Comparison", "Compare two time periods or account profiles")

    st.info("Split the dataset into two time windows to compare performance between periods.")

    col1, col2 = st.columns(2)
    with col1:
        split_date = st.date_input("Split date (Account A = before, B = after)",
                                   value=df["timestamp"].median().date(),
                                   min_value=df["timestamp"].min().date(),
                                   max_value=df["timestamp"].max().date())
        name_a = st.text_input("Label for Period A", "Period A (Earlier)")
        name_b = st.text_input("Label for Period B", "Period B (Later)")

    df_a = df[df["timestamp"].dt.date <  split_date]
    df_b = df[df["timestamp"].dt.date >= split_date]

    if len(df_a) > 10 and len(df_b) > 10:
        comp = compare_accounts(df_a, df_b, name_a, name_b)
        st.dataframe(comp.set_index("Account").T, use_container_width=True)

        # Side-by-side engagement by type
        def type_eng(df_x, label):
            g = df_x.groupby("post_type")["engagement_rate"].mean().reset_index()
            g["period"] = label
            return g

        combined = pd.concat([type_eng(df_a, name_a), type_eng(df_b, name_b)])
        fig = px.bar(combined, x="post_type", y="engagement_rate", color="period",
                     barmode="group",
                     color_discrete_sequence=["#E040FB","#00BCD4"],
                     title="Engagement by Post Type: Period Comparison")
        fig.update_layout(**PLOT_LAYOUT, height=360)
        st.plotly_chart(fig, use_container_width=True)

        # Monthly trend overlay
        def monthly_eng(df_x, label):
            g = df_x.groupby(["year","month"])["engagement_rate"].mean().reset_index()
            g["period_label"] = label
            g["date"] = pd.to_datetime(g[["year","month"]].assign(day=1))
            return g

        mc = pd.concat([monthly_eng(df_a, name_a), monthly_eng(df_b, name_b)])
        fig = px.line(mc, x="date", y="engagement_rate", color="period_label",
                      color_discrete_sequence=["#E040FB","#00BCD4"],
                      markers=True, title="Monthly Engagement Trend Comparison")
        fig.update_layout(**PLOT_LAYOUT, height=360)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Not enough data in one or both periods. Adjust the split date.")


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;color:#555;font-size:12px;padding:16px 0;">
    Instagram Engagement Analytics Dashboard · Built with Streamlit & Plotly ·
    <span style="color:#E040FB;">Phase 1–9 implemented</span>
</div>
""", unsafe_allow_html=True)
