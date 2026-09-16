import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ============================================================
# 1. PAGE CONFIGURATION & ADAPTIVE CSS
# ============================================================
st.set_page_config(
    page_title="ChartSpike Analytics | South Korea Top 50",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Adaptive CSS that works seamlessly in both Light and Dark themes
st.markdown("""
<style>
    div[data-testid="metric-container"] {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    div[data-testid="metric-container"] > div > div > div > div {
        color: #10B981 !important; 
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 2. LOAD DATA
# ============================================================
@st.cache_data
def load_data():
    base_dir = Path(r"E:\spotify-top50\data")
    final_file = base_dir / "south_korea_final_analytics.csv"
    clean_file = base_dir / "south_korea_top50_clean.csv"
    
    df_final = pd.read_csv(final_file)
    df_clean = pd.read_csv(clean_file)
    df_clean["date"] = pd.to_datetime(df_clean["date"])
    
    return df_final, df_clean

try:
    df_final, df_clean = load_data()
except Exception as e:
    st.error(f"Error loading data. Ensure pipeline is complete. Details: {e}")
    st.stop()

# ============================================================
# 3. ADVANCED SIDEBAR CONTROLS
# ============================================================
st.sidebar.markdown("## ⚙️ Control Panel")
st.sidebar.markdown("Filter analytics & isolate track behaviors.")
st.sidebar.divider()

# Search Box Feature
search_query = st.sidebar.text_input("🔍 Search Song or Artist", placeholder="e.g. Ditto, NewJeans")

# Re-entry Count Slider
min_reentry = int(df_final["reentry_frequency"].min())
max_reentry = int(df_final["reentry_frequency"].max())
reentry_filter = st.sidebar.slider("Minimum Re-entries", min_value=min_reentry, max_value=max_reentry, value=min_reentry)

# Album Type Filter
album_types = ["All"] + list(df_final["album_type"].dropna().unique())
album_filter = st.sidebar.selectbox("Release Format", album_types)

# Artist Filter
artists = ["All"] + sorted(list(df_final["artist"].unique()))
artist_filter = st.sidebar.selectbox("Artist Spotlight", artists)

# Apply Filters
filtered_df = df_final[df_final["reentry_frequency"] >= reentry_filter]

if album_filter != "All":
    filtered_df = filtered_df[filtered_df["album_type"] == album_filter]

if artist_filter != "All":
    filtered_df = filtered_df[filtered_df["artist"] == artist_filter]

if search_query:
    query = search_query.lower()
    filtered_df = filtered_df[
        filtered_df["song"].str.lower().str.contains(query, na=False) |
        filtered_df["artist"].str.lower().str.contains(query, na=False)
    ]

# Sidebar Download Feature
st.sidebar.divider()
st.sidebar.markdown("### 📥 Export Dataset")
csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")
st.sidebar.download_button(
    label="Download Filtered CSV",
    data=csv_data,
    file_name="chartspike_filtered_analytics.csv",
    mime="text/csv",
)

# ============================================================
# 4. DASHBOARD HEADER & KPIS (Theme Adaptive)
# ============================================================
st.markdown("""
    <div style='display: flex; align-items: center; gap: 15px; margin-bottom: 0px;'>
        <svg width="42" height="42" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect width="24" height="24" rx="6" fill="var(--secondary-background-color)" stroke="rgba(128,128,128,0.3)" stroke-width="1.5"/>
            <path d="M4 16L8.5 11L12.5 14L19.5 7" stroke="#10B981" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M15 7H19.5V11.5" stroke="#10B981" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div>
            <h1 style='font-weight: 800; letter-spacing: -1px; margin: 0px; font-size: 2.2rem; line-height: 1.1;'>
                <span style='color: var(--text-color);'>ChartSpike</span> 
                <span style='color: #10B981;'>Analytics</span>
            </h1>
        </div>
    </div>
    <p style='color: var(--text-color); opacity: 0.7; font-size: 1.05rem; margin-top: 8px; margin-bottom: 15px;'>
        South Korea Top 50: Comeback Momentum & Fandom Intensity Engine
    </p>
    <hr style='border: 1px solid rgba(128,128,128,0.2); margin-top: 5px; margin-bottom: 25px;'>
""", unsafe_allow_html=True)

# KPI Cards
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Chart Days Tracked", f"{df_clean['date'].nunique():,}")
kpi2.metric("Target Songs", f"{len(filtered_df):,}")
kpi3.metric("Avg Re-entries", f"{filtered_df['reentry_frequency'].mean():.1f}" if len(filtered_df) > 0 else "0")
kpi4.metric("Avg Momentum Score", f"{filtered_df['avg_momentum_score'].mean():.2f}" if len(filtered_df) > 0 else "0")
kpi5.metric("Avg Retention (Days)", f"{filtered_df['avg_post_comeback_retention'].mean():.1f}" if len(filtered_df) > 0 else "0")

st.write("")

# ============================================================
# 5. DASHBOARD TABS
# ============================================================
tab1, tab2, tab3 = st.tabs(["🏆 The Fandom Matrix", "🚀 Momentum Dynamics", "💿 Content Strategy"])

# ------------------------------------------------------------
# TAB 1: THE FANDOM MATRIX (Leaderboard)
# ------------------------------------------------------------
with tab1:
    st.markdown("#### Top Tier Fandom Intensity Leaderboard")
    st.markdown("Ranked by our proprietary 3-component proxy: Re-entry Frequency, Rank Recovery Speed, and Spike Sharpness.")
    
    display_cols = [
        "song", "artist", "fandom_intensity_proxy_score", 
        "reentry_frequency", "avg_momentum_score", "fandom_behavior_type"
    ]
    
    if len(filtered_df) > 0:
        st.dataframe(
            filtered_df[display_cols].sort_values("fandom_intensity_proxy_score", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=380
        )
    else:
        st.warning("No records match your active search or filter criteria.")
    
    st.write("---")
    st.markdown("#### Market Behavior Segmentation")
    if len(filtered_df) > 0:
        behavior_counts = filtered_df["fandom_behavior_type"].value_counts().reset_index()
        behavior_counts.columns = ["Behavior Type", "Count"]
        
        fig_behavior = px.pie(
            behavior_counts, values="Count", names="Behavior Type", hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_behavior.update_traces(textposition='inside', textinfo='percent+label')
        fig_behavior.update_layout(margin=dict(t=30, b=10, l=10, r=10), showlegend=False)
        st.plotly_chart(fig_behavior, use_container_width=True)

# ------------------------------------------------------------
# TAB 2: MOMENTUM DYNAMICS
# ------------------------------------------------------------
with tab2:
    if len(filtered_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Frequency vs. Impact")
            fig_scatter1 = px.scatter(
                filtered_df, x="reentry_frequency", y="avg_momentum_score", 
                hover_data=["song", "artist"], color="fandom_intensity_proxy_score",
                color_continuous_scale="Tealgrn", size="avg_post_comeback_retention"
            )
            fig_scatter1.update_layout(margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_scatter1, use_container_width=True)
            
        with col2:
            st.markdown("#### Momentum vs. Stickiness")
            fig_scatter2 = px.scatter(
                filtered_df, x="avg_momentum_score", y="avg_post_comeback_retention", 
                hover_data=["song", "artist"], color="fandom_behavior_type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_scatter2.update_layout(margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_scatter2, use_container_width=True)
    else:
        st.info("Adjust your filters to display momentum charts.")

# ------------------------------------------------------------
# TAB 3: CONTENT STRATEGY
# ------------------------------------------------------------
with tab3:
    if len(filtered_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Release Format Performance")
            album_stats = filtered_df.groupby("album_type", as_index=False)["avg_momentum_score"].mean()
            fig_album = px.bar(
                album_stats, x="album_type", y="avg_momentum_score", color="album_type",
                color_discrete_sequence=px.colors.qualitative.Vivid
            )
            fig_album.update_layout(margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
            st.plotly_chart(fig_album, use_container_width=True)
            
        with col2:
            st.markdown("#### Explicit Content Viability")
            explicit_stats = filtered_df.groupby("is_explicit", as_index=False)["avg_momentum_score"].mean()
            explicit_stats["is_explicit"] = explicit_stats["is_explicit"].astype(str)
            fig_explicit = px.bar(
                explicit_stats, x="is_explicit", y="avg_momentum_score", color="is_explicit",
                color_discrete_sequence=["#8A2BE2", "#10B981"]
            )
            fig_explicit.update_layout(margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
            st.plotly_chart(fig_explicit, use_container_width=True)
            
        st.divider()
        
        col3, col4 = st.columns(2)
        with col3:
            st.markdown("#### Album Size vs. Comeback Strength")
            fig_size = px.scatter(
                filtered_df, x="total_tracks", y="avg_momentum_score", trendline="ols",
                hover_data=["song", "artist"], color_discrete_sequence=["#FF7F50"]
            )
            fig_size.update_layout(margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_size, use_container_width=True)
            
        with col4:
            st.markdown("#### Track Duration Trends")
            fig_dur = px.scatter(
                filtered_df, x="duration_minutes", y="avg_momentum_score", trendline="ols",
                hover_data=["song", "artist"], color_discrete_sequence=["#00BFFF"]
            )
            fig_dur.update_layout(margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_dur, use_container_width=True)
    else:
        st.info("Adjust your filters to display content strategy charts.")