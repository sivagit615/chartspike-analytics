import pandas as pd
from pathlib import Path

# ============================================================
# 1. FILE PATHS
# ============================================================
clean_file = Path(r"E:\spotify-top50\data\south_korea_top50_clean.csv")
persistence_file = Path(r"E:\spotify-top50\data\south_korea_chart_persistence.csv")
output_file = Path(r"E:\spotify-top50\data\south_korea_content_momentum.csv")

# ============================================================
# 2. LOAD DATA
# ============================================================
print("\n========== LOADING DATA ==========")
df_clean = pd.read_csv(clean_file)
df_pers = pd.read_csv(persistence_file)

print(f"Momentum events loaded: {len(df_pers):,}")

# ============================================================
# 3. EXTRACT METADATA & MERGE
# ============================================================
# Get unique attributes for each song-artist pair
attributes_df = df_clean[
    ["song", "artist", "album_type", "total_tracks", "duration_ms", "is_explicit"]
].drop_duplicates(subset=["song", "artist"])

# Convert duration to minutes as requested in methodology
attributes_df["duration_minutes"] = attributes_df["duration_ms"] / 60000

# Merge momentum data with content attributes
content_df = pd.merge(df_pers, attributes_df, on=["song", "artist"], how="left")

# ============================================================
# 4. CONTENT ATTRIBUTE ANALYSIS
# ============================================================
print("\n========== CONTENT ATTRIBUTE ANALYSIS ==========")

# A. Single vs Album Comparison
print("\n--- 1. Single vs Album Comeback Strength ---")
album_type_stats = content_df.groupby("album_type").agg(
    Event_Count=("song", "count"),
    Avg_Momentum=("momentum_intensity_score", "mean"),
    Avg_Retention_Days=("retention_observed_days", "mean")
).round(2)
print(album_type_stats)

# Highlight Compilation separately
compilations = content_df[content_df["album_type"] == "compilation"]
if not compilations.empty:
    print(f"\nNote: There are {len(compilations)} comeback event(s) associated with compilations (excluded from main Single/Album binary).")

# B. Album Size (Total Tracks) vs Resurgence
print("\n--- 2. Album Size vs Momentum ---")
# Correlation between track count and momentum score
album_corr = content_df["total_tracks"].corr(content_df["momentum_intensity_score"])
print(f"Correlation (Total Tracks vs Momentum Score): {album_corr:.4f}")
if abs(album_corr) < 0.3:
    print("Interpretation: Very weak or no linear relationship between album size and momentum.")
elif album_corr > 0:
    print("Interpretation: Positive relationship (larger albums tend to have slightly stronger comebacks).")
else:
    print("Interpretation: Negative relationship (smaller albums tend to have slightly stronger comebacks).")

# C. Duration vs Momentum Spike
print("\n--- 3. Duration vs Momentum Magnitude ---")
duration_corr = content_df["duration_minutes"].corr(content_df["momentum_intensity_score"])
print(f"Correlation (Duration vs Momentum Score): {duration_corr:.4f}")

# D. Explicit vs Clean Momentum Comparison
print("\n--- 4. Explicit vs Clean Content ---")
explicit_stats = content_df.groupby("is_explicit").agg(
    Event_Count=("song", "count"),
    Avg_Momentum=("momentum_intensity_score", "mean"),
    Avg_Rank_Jump=("rank_jump_magnitude", "mean"),
    Avg_Retention=("retention_observed_days", "mean")
).round(2)
explicit_stats.index = ["Clean (False)", "Explicit (True)"]
print(explicit_stats)

# ============================================================
# 5. SAVE MERGED RESULTS
# ============================================================
content_df.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("       CONTENT ATTRIBUTE ANALYSIS COMPLETE")
print("=" * 60)
print(f"Results merged and saved to:\n{output_file}")
print("=" * 60)