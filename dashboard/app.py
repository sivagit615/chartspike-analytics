from datetime import date
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# 1. PAGE CONFIGURATION & BRAND LOGO
# ============================================================
st.set_page_config(
    page_title="ChartSpike Analytics | South Korea Top 50",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT_DIR / "assets" / "logo.svg"
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH))

# ============================================================
# 2. MUSIC-THEMED BACKGROUND, CLEAN HEADER & CARD CSS
# ============================================================
st.markdown("""
<style>
    /* Hide Streamlit Deploy button & extra dev clutter */
    .stDeployButton, [data-testid="stDeployButton"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* Subtle Music Equalizer & Soundwave Background (High-Contrast Light Friendly) */
    .stApp {
        background-color: #F8FAFC;
        background-image:
            radial-gradient(circle at 12% 18%, rgba(16, 185, 129, 0.08) 0%, transparent 38%),
            radial-gradient(circle at 88% 82%, rgba(99, 102, 241, 0.07) 0%, transparent 40%),
            url("data:image/svg+xml,%3Csvg width='160' height='80' viewBox='0 0 160 80' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%2310B981' stroke-opacity='0.09' stroke-width='1.5'%3E%3Cpath d='M0 40 Q 20 15, 40 40 T 80 40 T 120 40 T 160 40'/%3E%3Cpath d='M0 48 Q 20 68, 40 48 T 80 48 T 120 48 T 160 48' stroke='%236366F1' stroke-opacity='0.07'/%3E%3Cline x1='20' y1='32' x2='20' y2='48'/%3E%3Cline x1='60' y1='26' x2='60' y2='54'/%3E%3Cline x1='100' y1='30' x2='100' y2='50'/%3E%3Cline x1='140' y1='24' x2='140' y2='56'/%3E%3C/g%3E%3C/svg%3E");
        background-attachment: fixed;
    }

    /* Glassmorphic Studio Metric Cards */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(16, 185, 129, 0.22);
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(16, 185, 129, 0.12);
    }
    div[data-testid="metric-container"] > div > div > div > div {
        color: #059669 !important;
        font-weight: 700 !important;
    }

    /* Polished Tab Bar */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.85);
        padding: 6px 10px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.25);
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 0.98rem;
        font-weight: 600;
    }

    /* Hero Banner Styling */
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 65%, #064E3B 100%);
        color: #F8FAFC;
        padding: 22px 28px;
        border-radius: 16px;
        border: 1px solid rgba(16, 185, 129, 0.35);
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.12);
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 16px;
    }
    .hero-badge {
        background: rgba(16, 185, 129, 0.18);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.4);
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. LOAD DATA (Relative Path for Local & Streamlit Cloud)
# ============================================================
@st.cache_data
def load_data():
    base_dir = ROOT_DIR / "data"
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
# 4. HELPER FUNCTIONS FOR ADVANCED ANALYTICS
# ============================================================
def _normalize_series(series: pd.Series) -> pd.Series:
    min_val = series.min()
    max_val = series.max()
    if pd.isna(min_val) or pd.isna(max_val) or max_val == min_val:
        return pd.Series([50.0] * len(series), index=series.index)
    return ((series - min_val) / (max_val - min_val)) * 100.0


def build_fandom_radar(df: pd.DataFrame, song_a: str, song_b: str, metric_map: dict[str, str]) -> go.Figure:
    working = df.copy()
    norm_cols = []
    for col in metric_map.keys():
        norm_col = f"{col}_norm"
        working[norm_col] = _normalize_series(working[col])
        norm_cols.append(norm_col)

    row_a = working[working["song"] == song_a].iloc[0]
    row_b = working[working["song"] == song_b].iloc[0]

    labels = list(metric_map.values())
    theta = labels + [labels[0]]
    vals_a = [float(row_a[c]) for c in norm_cols] + [float(row_a[norm_cols[0]])]
    vals_b = [float(row_b[c]) for c in norm_cols] + [float(row_b[norm_cols[0]])]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals_a, theta=theta, fill="toself", name=song_a, line_color="#10B981"
    ))
    fig.add_trace(go.Scatterpolar(
        r=vals_b, theta=theta, fill="toself", name=song_b, line_color="#6366F1"
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        margin=dict(t=40, b=30, l=40, r=40),
    )
    return fig


def build_milestone_timeline(
    df_song: pd.DataFrame,
    y_col: str,
    milestones: list[tuple[date, str]],
    title: str,
    invert_y: bool = False,
) -> go.Figure:
    plot_df = df_song.dropna(subset=["date", y_col]).sort_values("date")

    fig = px.line(
        plot_df, x="date", y=y_col, markers=True, title=title, color_discrete_sequence=["#10B981"]
    )
    if invert_y:
        fig.update_yaxes(autorange="reversed")

    for event_date, label in milestones:
        if not label.strip():
            continue
        ts_ms = pd.Timestamp(event_date).timestamp() * 1000
        fig.add_vline(x=ts_ms, line_width=2, line_dash="dash", line_color="#E11D48")
        fig.add_annotation(
            x=event_date, y=1.0, yref="paper", text=label.strip(),
            showarrow=False, yshift=10,
            bgcolor="rgba(225, 29, 72, 0.12)", bordercolor="#E11D48", borderwidth=1,
        )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.7)",
        hovermode="x unified",
        margin=dict(t=50, b=20, l=10, r=10),
    )
    return fig

# ============================================================
# 5. SIDEBAR CONTROLS
# ============================================================
st.sidebar.markdown("### 🎛️ Studio Control Panel")
st.sidebar.caption("Filter chart logs & isolate comeback behaviors")
st.sidebar.divider()

search_query = st.sidebar.text_input("🔍 Search Song or Artist", placeholder="e.g. Ditto, NewJeans, BTS")

min_reentry = int(df_final["reentry_frequency"].min())
max_reentry = int(df_final["reentry_frequency"].max())
reentry_filter = st.sidebar.slider("Minimum Re-entries", min_value=min_reentry, max_value=max_reentry, value=min_reentry)

album_types = ["All"] + list(df_final["album_type"].dropna().unique())
album_filter = st.sidebar.selectbox("Release Format", album_types)

artists = ["All"] + sorted(list(df_final["artist"].unique()))
artist_filter = st.sidebar.selectbox("Artist Spotlight", artists)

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

st.sidebar.divider()
st.sidebar.markdown("### 📥 Export Analytics")
csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")
st.sidebar.download_button(
    label="Download Filtered CSV",
    data=csv_data,
    file_name="chartspike_filtered_analytics.csv",
    mime="text/csv",
    use_container_width=True,
)

# ============================================================
# 6. CUSTOM MUSIC HERO BANNER & KPI CARDS
# ============================================================
st.markdown("""
<div class="hero-card">
    <div style="display: flex; align-items: center; gap: 18px;">
        <svg width="56" height="56" viewBox="0 0 56 56" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="2" width="52" height="52" rx="14" fill="#020617" stroke="#10B981" stroke-width="2"/>
            <rect x="13" y="31" width="4.5" height="14" rx="2" fill="#34D399"/>
            <rect x="21" y="22" width="4.5" height="23" rx="2" fill="#10B981"/>
            <rect x="29" y="27" width="4.5" height="18" rx="2" fill="#34D399"/>
            <rect x="37" y="15" width="4.5" height="30" rx="2" fill="#10B981"/>
            <path d="M12 25L22 17L30 21L43 11" stroke="#F8FAFC" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M36 11H43V18" stroke="#F8FAFC" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div>
            <div style="font-size: 2rem; font-weight: 800; letter-spacing: -0.8px; line-height: 1.1;">
                ChartSpike <span style="color: #34D399;">Analytics</span>
            </div>
            <div style="color: #CBD5E1; font-size: 0.98rem; margin-top: 4px;">
                South Korea Top 50 • Comeback Momentum, Chart Re-Entry & Fandom Intensity Engine
            </div>
        </div>
    </div>
    <div style="display: flex; gap: 10px; flex-wrap: wrap;">
        <span class="hero-badge">🎧 SPOTIFY KR TOP 50</span>
        <span class="hero-badge">📈 FANDOM PROXY v2.0</span>
    </div>
</div>
""", unsafe_allow_html=True)

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Chart Days Tracked", f"{df_clean['date'].nunique():,}")
kpi2.metric("Target Songs", f"{len(filtered_df):,}")
kpi3.metric("Avg Re-entries", f"{filtered_df['reentry_frequency'].mean():.1f}" if len(filtered_df) > 0 else "0")
kpi4.metric("Avg Momentum Score", f"{filtered_df['avg_momentum_score'].mean():.2f}" if len(filtered_df) > 0 else "0")
kpi5.metric("Avg Retention (Days)", f"{filtered_df['avg_post_comeback_retention'].mean():.1f}" if len(filtered_df) > 0 else "0")

st.write("")

# ============================================================
# 7. MULTI-SCREEN INTERACTIVE TABS (6 MODULES)
# ============================================================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏆 Fandom Matrix",
    "🚀 Momentum Dynamics",
    "💿 Content Strategy",
    "⚔️ Rivalry Radar",
    "📅 Milestone Timeline",
    "🎤 Artist Power & Simulator",
])

# ------------------------------------------------------------
# TAB 1: THE FANDOM MATRIX
# ------------------------------------------------------------
with tab1:
    st.markdown("#### Top Tier Fandom Intensity Leaderboard")
    st.caption("Ranked by our 3-component Fandom Intensity Proxy Index: Re-entry Frequency (40%), Spike Sharpness (30%), and Rank Recovery Speed (30%).")
    
    display_cols = [
        "song", "artist", "fandom_intensity_proxy_score", 
        "reentry_frequency", "avg_momentum_score", "fandom_behavior_type"
    ]
    
    if len(filtered_df) > 0:
        st.dataframe(
            filtered_df[display_cols].sort_values("fandom_intensity_proxy_score", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=360
        )
    else:
        st.warning("No records match your active search or filter criteria.")
    
    st.divider()
    st.markdown("#### Market Behavior Segmentation")
    if len(filtered_df) > 0:
        behavior_counts = filtered_df["fandom_behavior_type"].value_counts().reset_index()
        behavior_counts.columns = ["Behavior Type", "Count"]
        
        fig_behavior = px.pie(
            behavior_counts, values="Count", names="Behavior Type", hole=0.52,
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_behavior.update_traces(textposition="inside", textinfo="percent+label")
        fig_behavior.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=10, l=10, r=10), showlegend=False)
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
            fig_scatter1.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_scatter1, use_container_width=True)
            
        with col2:
            st.markdown("#### Momentum vs. Stickiness")
            fig_scatter2 = px.scatter(
                filtered_df, x="avg_momentum_score", y="avg_post_comeback_retention", 
                hover_data=["song", "artist"], color="fandom_behavior_type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_scatter2.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10))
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
            fig_album.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
            st.plotly_chart(fig_album, use_container_width=True)
            
        with col2:
            st.markdown("#### Explicit Content Viability")
            explicit_stats = filtered_df.groupby("is_explicit", as_index=False)["avg_momentum_score"].mean()
            explicit_stats["is_explicit"] = explicit_stats["is_explicit"].astype(str)
            fig_explicit = px.bar(
                explicit_stats, x="is_explicit", y="avg_momentum_score", color="is_explicit",
                color_discrete_sequence=["#6366F1", "#10B981"]
            )
            fig_explicit.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10), showlegend=False)
            st.plotly_chart(fig_explicit, use_container_width=True)
            
        st.divider()
        col3, col4 = st.columns(2)
        with col3:
            st.markdown("#### Album Size vs. Comeback Strength")
            fig_size = px.scatter(
                filtered_df, x="total_tracks", y="avg_momentum_score", trendline="ols",
                hover_data=["song", "artist"], color_discrete_sequence=["#F59E0B"]
            )
            fig_size.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_size, use_container_width=True)
            
        with col4:
            st.markdown("#### Track Duration Trends")
            fig_dur = px.scatter(
                filtered_df, x="duration_minutes", y="avg_momentum_score", trendline="ols",
                hover_data=["song", "artist"], color_discrete_sequence=["#0EA5E9"]
            )
            fig_dur.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_dur, use_container_width=True)
    else:
        st.info("Adjust your filters to display content strategy charts.")

# ------------------------------------------------------------
# TAB 4: FANDOM RIVALRY RADAR
# ------------------------------------------------------------
with tab4:
    st.markdown("#### Head-to-Head Fandom Rivalry Radar Matrix")
    st.caption("Compare two tracks across normalized (0–100) behavioral dimensions simultaneously.")

    radar_metrics = {
        "fandom_intensity_proxy_score": "Fandom Proxy Score",
        "reentry_frequency": "Re-entry Frequency",
        "avg_momentum_score": "Momentum Score",
        "avg_post_comeback_retention": "Post-Comeback Retention",
    }
    available_metrics = {k: v for k, v in radar_metrics.items() if k in df_final.columns}
    song_options = sorted(df_final["song"].dropna().unique().tolist())

    if len(song_options) >= 2 and len(available_metrics) >= 3:
        rc1, rc2 = st.columns(2)
        song_a = rc1.selectbox("Select Contender A", song_options, index=0, key="radar_song_a")
        song_b = rc2.selectbox("Select Contender B", song_options, index=1, key="radar_song_b")

        radar_fig = build_fandom_radar(df_final, song_a, song_b, available_metrics)
        st.plotly_chart(radar_fig, use_container_width=True)

        comp_df = df_final[df_final["song"].isin([song_a, song_b])][
            ["song", "artist"] + list(available_metrics.keys())
        ]
        st.dataframe(comp_df, use_container_width=True, hide_index=True)
    else:
        st.info("Need at least two songs and three numeric metrics to build the radar matrix.")

# ------------------------------------------------------------
# TAB 5: PROMOTIONAL CAMPAIGN MILESTONE OVERLAY
# ------------------------------------------------------------
with tab5:
    st.markdown("#### Promotional Campaign Milestone Overlay")
    st.caption("Inspect daily chart trajectories from `south_korea_top50_clean.csv` and mark comeback or promotional dates.")

    clean_songs = sorted(df_clean["song"].dropna().unique().tolist()) if "song" in df_clean.columns else []
    clean_numeric_cols = df_clean.select_dtypes(include="number").columns.tolist()

    if clean_songs and clean_numeric_cols:
        mc1, mc2 = st.columns(2)
        selected_song = mc1.selectbox("Select Track for Daily Trajectory", clean_songs, index=0, key="milestone_song")
        default_y_idx = next((i for i, c in enumerate(clean_numeric_cols) if "rank" in c.lower() or "position" in c.lower()), 0)
        selected_metric = mc2.selectbox("Select Daily Metric", clean_numeric_cols, index=default_y_idx, key="milestone_metric")

        song_daily_df = df_clean[df_clean["song"] == selected_song].copy()
        min_song_date = song_daily_df["date"].min().date()
        max_song_date = song_daily_df["date"].max().date()

        ec1, ec2, ec3 = st.columns([1, 2, 1])
        event_d1 = ec1.date_input(
            "Milestone Date", value=min_song_date, min_value=min_song_date, max_value=max_song_date, key="milestone_date_1"
        )
        event_l1 = ec2.text_input("Milestone Label", value="Comeback Teaser / MV Drop", key="milestone_label_1")
        invert_y = ec3.checkbox(
            "Invert Y-Axis (#1 at Top)",
            value=("rank" in selected_metric.lower() or "position" in selected_metric.lower()),
            key="milestone_invert_y",
        )

        timeline_fig = build_milestone_timeline(
            df_song=song_daily_df,
            y_col=selected_metric,
            milestones=[(event_d1, event_l1)],
            title=f"{selected_song} — Daily {selected_metric}",
            invert_y=invert_y,
        )
        st.plotly_chart(timeline_fig, use_container_width=True)
    else:
        st.info("Ensure `south_korea_top50_clean.csv` has `song`, `date`, and numeric chart columns.")

# ------------------------------------------------------------
# TAB 6: ARTIST POWER INDEX & FANDOM PROXY SIMULATOR (NEW!)
# ------------------------------------------------------------
with tab6:
    st.markdown("#### Top 10 Artists by Cumulative Fandom Power")
    st.caption("Aggregated artist-level dominance across charting songs, re-entries, and momentum scores.")

    if len(filtered_df) > 0:
        artist_agg = (
            filtered_df.groupby("artist", as_index=False)
            .agg(
                charting_songs=("song", "count"),
                total_reentries=("reentry_frequency", "sum"),
                avg_fandom_score=("fandom_intensity_proxy_score", "mean"),
            )
            .sort_values("avg_fandom_score", ascending=False)
            .head(10)
        )

        fig_artist = px.bar(
            artist_agg,
            x="avg_fandom_score",
            y="artist",
            orientation="h",
            color="total_reentries",
            text="charting_songs",
            color_continuous_scale="Tealgrn",
            labels={
                "avg_fandom_score": "Avg Fandom Intensity Score",
                "artist": "Artist",
                "total_reentries": "Total Re-entries",
            },
        )
        fig_artist.update_traces(texttemplate="%{text} tracks", textposition="outside")
        fig_artist.update_yaxes(autorange="reversed")
        fig_artist.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, b=20, l=10, r=30))
        st.plotly_chart(fig_artist, use_container_width=True)

    st.divider()
    st.markdown("#### 🧪 Interactive Fandom Intensity Proxy Simulator")
    st.caption("Test our proprietary formula: $F_i = 0.40 \\cdot RF_i + 0.30 \\cdot SS_i + 0.30 \\cdot RS_i$ in real time.")

    sc1, sc2, sc3 = st.columns(3)
    sim_rf = sc1.slider("Re-entry Frequency Score (RF — 40%)", 0.0, 100.0, 75.0, 1.0)
    sim_ss = sc2.slider("Spike Sharpness Score (SS — 30%)", 0.0, 100.0, 82.0, 1.0)
    sim_rs = sc3.slider("Rank Recovery Speed (RS — 30%)", 0.0, 100.0, 68.0, 1.0)

    simulated_index = (0.40 * sim_rf) + (0.30 * sim_ss) + (0.30 * sim_rs)

    if simulated_index >= 75:
        tier_label = "🔥 Hyper-Mobilized Fandom Surge"
    elif simulated_index >= 50:
        tier_label = "⚡ Strong Comeback Momentum"
    else:
        tier_label = "🌊 Organic / Casual Chart Presence"

    res1, res2 = st.columns(2)
    res1.metric("Simulated Fandom Intensity Index ($F_i$)", f"{simulated_index:.2f} / 100")
    res2.metric("Predicted Behavioral Classification", tier_label)