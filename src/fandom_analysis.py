import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# 1. FILE PATHS
# ============================================================
BASE_DIR = Path(r"E:\spotify-top50")
DATA_DIR = BASE_DIR / "data"

CLEAN_FILE = DATA_DIR / "south_korea_top50_clean.csv"
REENTRY_FILE = DATA_DIR / "south_korea_reentry_analysis.csv"
MOMENTUM_FILE = DATA_DIR / "south_korea_comeback_momentum.csv"
PERSISTENCE_FILE = DATA_DIR / "south_korea_chart_persistence.csv"
OUTPUT_FILE = DATA_DIR / "south_korea_fandom_analysis.csv"

# ============================================================
# 2. LOAD DATA
# ============================================================
print("=" * 70)
print("SOUTH KOREA TOP 50 - FANDOM INTENSITY PROXY ANALYSIS")
print("=" * 70)

for f in [CLEAN_FILE, REENTRY_FILE, MOMENTUM_FILE, PERSISTENCE_FILE]:
    if not f.exists():
        print(f"\nERROR: Required input file not found: {f}")
        raise SystemExit

df_clean = pd.read_csv(CLEAN_FILE)
df_reentry = pd.read_csv(REENTRY_FILE)
df_momentum = pd.read_csv(MOMENTUM_FILE)
df_persistence = pd.read_csv(PERSISTENCE_FILE)

print("Files successfully loaded.")

# ============================================================
# 3. MERGE EVENT-LEVEL METRICS
# ============================================================
# Merge re-entry indicators with momentum and persistence datasets
events = pd.merge(
    df_persistence,
    df_reentry[["song", "artist", "reentry_date", "days_absent", "rank_recovery"]],
    on=["song", "artist", "reentry_date"],
    how="left"
)

events["days_absent"] = events["days_absent"].fillna(1)
events["rank_recovery"] = events["rank_recovery"].fillna(events["rank_jump_magnitude"])

# Component 3 Event-level: Rank Recovery Speed = max(rank_recovery, 0) / max(days_absent, 1)
events["rank_recovery_speed"] = (
    np.maximum(events["rank_recovery"], 0) / np.maximum(events["days_absent"], 1)
)

# ============================================================
# 4. SONG-LEVEL AGGREGATION
# ============================================================
song_group = events.groupby(["song", "artist"])

proxy_df = song_group.agg(
    reentry_frequency=("reentry_number", "max"),
    avg_pop_spike_sharpness=("popularity_change_rate", lambda x: np.maximum(x, 0).mean()),
    avg_rank_recovery_speed=("rank_recovery_speed", "mean"),
    best_rank_recovery=("rank_recovery", "max"),
    avg_post_comeback_retention=("retention_observed_days", "mean"),
    avg_momentum_score=("momentum_intensity_score", "mean")
).reset_index()

# Also pull lifetime total chart appearances from df_clean
total_chart_days = df_clean.groupby(["song", "artist"])["date"].nunique().reset_index(name="total_chart_days")
proxy_df = pd.merge(proxy_df, total_chart_days, on=["song", "artist"], how="left")

# ============================================================
# 5. NORMALIZATION & FANDOM PROXY SCORE
# ============================================================
def min_max_scale(series):
    s_min = series.min()
    s_max = series.max()
    if s_max == s_min:
        return pd.Series(50.0, index=series.index)
    return ((series - s_min) / (s_max - s_min)) * 100

proxy_df["norm_reentry_freq"] = min_max_scale(proxy_df["reentry_frequency"])
proxy_df["norm_pop_sharpness"] = min_max_scale(proxy_df["avg_pop_spike_sharpness"])
proxy_df["norm_rec_speed"] = min_max_scale(proxy_df["avg_rank_recovery_speed"])

# Official Project-Defined Formula:
# 40% Re-entry Frequency + 30% Popularity Spike Sharpness + 30% Rank Recovery Speed
proxy_df["fandom_intensity_proxy_score"] = (
    (proxy_df["norm_reentry_freq"] * 0.40) +
    (proxy_df["norm_pop_sharpness"] * 0.30) +
    (proxy_df["norm_rec_speed"] * 0.30)
).round(2)

# ============================================================
# 6. BEHAVIOR CATEGORIZATION
# ============================================================
def categorize_fandom(score):
    if score >= 60.0:
        return "High"
    elif score >= 25.0:
        return "Medium"
    else:
        return "Low"

def classify_behavior(row):
    reentries = row["reentry_frequency"]
    recovery = row["best_rank_recovery"]
    retention = row["avg_post_comeback_retention"]
    
    if reentries >= 10 and recovery >= 15:
        return "Resilient Re-entry Surge"
    elif reentries >= 10:
        return "Frequent Re-entry Anchor"
    elif recovery >= 15:
        return "High-Impact Rank Comeback"
    elif retention >= 10:
        return "Sustained Post-Comeback Retention"
    else:
        return "Transitory Re-entry"

proxy_df["fandom_intensity_category"] = proxy_df["fandom_intensity_proxy_score"].apply(categorize_fandom)
proxy_df["fandom_behavior_type"] = proxy_df.apply(classify_behavior, axis=1)

proxy_df = proxy_df.sort_values("fandom_intensity_proxy_score", ascending=False).reset_index(drop=True)

# ============================================================
# 7. SAVE RESULTS
# ============================================================
proxy_df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

# ============================================================
# 8. CONSOLE SUMMARY
# ============================================================
print(f"\nAnalysis complete. Total unique re-entering songs analyzed: {len(proxy_df):,}")
print(f"Results saved to:\n{OUTPUT_FILE}\n")

print("=" * 70)
print("FANDOM INTENSITY PROXY LEADERBOARD (TOP 15)")
print("=" * 70)
top_cols = [
    "song", "artist", "reentry_frequency", 
    "avg_pop_spike_sharpness", "avg_rank_recovery_speed", 
    "fandom_intensity_proxy_score", "fandom_behavior_type"
]
print(proxy_df[top_cols].head(15).to_string(index=False))

print("\n" * 1 + "=" * 70)
print("BEHAVIOR CATEGORY DISTRIBUTION")
print("=" * 70)
print(proxy_df["fandom_behavior_type"].value_counts().to_string())
print("=" * 70)