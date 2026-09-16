import pandas as pd
from pathlib import Path

# ============================================================
# 1. FILE PATHS
# ============================================================
BASE_DIR = Path(r"E:\spotify-top50")
DATA_DIR = BASE_DIR / "data"

# Input files (Outputs from our previous pipeline phases)
CLEAN_FILE = DATA_DIR / "south_korea_top50_clean.csv"
FANDOM_FILE = DATA_DIR / "south_korea_fandom_analysis.csv"

# Output file for the Streamlit Dashboard & Research Paper
FINAL_FILE = DATA_DIR / "south_korea_final_analytics.csv"

# ============================================================
# 2. LOAD DATA
# ============================================================
print("=" * 70)
print("SOUTH KOREA TOP 50 - FINAL ANALYTICS PIPELINE INTEGRATION")
print("=" * 70)

if not CLEAN_FILE.exists() or not FANDOM_FILE.exists():
    print("\nERROR: Required pipeline files are missing.")
    print("Ensure you have run data_validation.py through fandom_analysis.py")
    raise SystemExit

df_clean = pd.read_csv(CLEAN_FILE)
df_fandom = pd.read_csv(FANDOM_FILE)

print(f"Clean dataset loaded: {len(df_clean):,} rows")
print(f"Fandom proxy dataset loaded: {len(df_fandom):,} songs")

# ============================================================
# 3. EXTRACT CONTENT ATTRIBUTES
# ============================================================
# Extract static attributes for every unique song to merge into the final table
attributes_df = df_clean[
    ["song", "artist", "album_type", "total_tracks", "duration_ms", "is_explicit"]
].drop_duplicates(subset=["song", "artist"])

# Convert duration to minutes
attributes_df["duration_minutes"] = (attributes_df["duration_ms"] / 60000).round(2)
attributes_df = attributes_df.drop(columns=["duration_ms"])

# ============================================================
# 4. MERGE FINAL ANALYTICS DATASET
# ============================================================
print("\nMerging final metrics and attributes...")

final_df = pd.merge(
    df_fandom,
    attributes_df,
    on=["song", "artist"],
    how="left"
)

# Sort by the Fandom Intensity Proxy Score to establish the definitive leaderboard
final_df = final_df.sort_values("fandom_intensity_proxy_score", ascending=False).reset_index(drop=True)

# ============================================================
# 5. SAVE FINAL DATASET
# ============================================================
final_df.to_csv(FINAL_FILE, index=False, encoding="utf-8-sig")

# ============================================================
# 6. PIPELINE VERIFICATION SUMMARY
# ============================================================
print("\n" + "=" * 70)
print("FINAL PIPELINE VERIFICATION")
print("=" * 70)

print(f"Total Unique Comeback Songs : {len(final_df):,}")
print(f"Top Album Type for Comebacks: {final_df['album_type'].mode()[0].title()}")
print(f"Avg Fandom Intensity Score  : {final_df['fandom_intensity_proxy_score'].mean():.2f}")

print("\n" + "=" * 70)
print("TOP 5 OVERALL FANDOM INTENSITY LEADERS")
print("=" * 70)
top_cols = [
    "song", "artist", "fandom_intensity_proxy_score", "album_type", "fandom_behavior_type"
]
print(final_df[top_cols].head(5).to_string(index=False))

print("\n" + "=" * 70)
print("PIPELINE COMPLETE - READY FOR DASHBOARD")
print("=" * 70)
print(f"Final master dataset saved to:\n{FINAL_FILE}")
print("=" * 70)