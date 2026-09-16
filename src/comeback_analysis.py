import pandas as pd
from pathlib import Path

# ============================================================
# 1. FILE PATHS
# ============================================================
clean_file = Path(r"E:\spotify-top50\data\south_korea_top50_clean.csv")
reentry_file = Path(r"E:\spotify-top50\data\south_korea_reentry_analysis.csv")
output_file = Path(r"E:\spotify-top50\data\south_korea_comeback_momentum.csv")

# ============================================================
# 2. LOAD DATA
# ============================================================
print("\n========== LOADING DATA ==========")
df_clean = pd.read_csv(clean_file)
df_clean["date"] = pd.to_datetime(df_clean["date"])

df_reentry = pd.read_csv(reentry_file)
df_reentry["last_chart_date"] = pd.to_datetime(df_reentry["last_chart_date"])
df_reentry["reentry_date"] = pd.to_datetime(df_reentry["reentry_date"])

print(f"Clean records loaded: {len(df_clean):,}")
print(f"Re-entry events loaded: {len(df_reentry):,}")

# ============================================================
# 3. GLOBAL DATES MAPPING
# ============================================================
# Map strictly observed chart dates to identify continuous runs
global_dates = sorted(df_clean["date"].unique())
date_to_index = {date: idx for idx, date in enumerate(global_dates)}

# ============================================================
# 4. CALCULATE MOMENTUM METRICS PER RE-ENTRY
# ============================================================
momentum_results = []

for _, row in df_reentry.iterrows():
    song = row["song"]
    artist = row["artist"]
    reentry_date = row["reentry_date"]
    last_date = row["last_chart_date"]
    rank_jump = row["rank_jump_magnitude"]
    
    # Filter the clean dataset for this specific song & artist
    song_df = df_clean[(df_clean["song"] == song) & (df_clean["artist"] == artist)].sort_values("date")
    
    # A. Popularity Change Rate
    prev_pop_series = song_df[song_df["date"] == last_date]["popularity"].values
    reentry_pop_series = song_df[song_df["date"] == reentry_date]["popularity"].values
    
    prev_pop = prev_pop_series[0] if len(prev_pop_series) > 0 else 0
    reentry_pop = reentry_pop_series[0] if len(reentry_pop_series) > 0 else 0
    
    popularity_change = reentry_pop - prev_pop
    popularity_change_rate = (popularity_change / max(abs(prev_pop), 1)) * 100
    
    # B. Continuous Post-Re-entry Run Detection
    post_reentry_df = song_df[song_df["date"] >= reentry_date].copy()
    
    continuous_run = []
    current_global_idx = date_to_index[reentry_date]
    
    for _, pr_row in post_reentry_df.iterrows():
        row_idx = date_to_index[pr_row["date"]]
        
        # If the date matches the next expected observed date, it's continuous
        if row_idx == current_global_idx:
            continuous_run.append(pr_row)
            current_global_idx += 1
        else:
            break # Gap detected, continuous run ends
            
    run_df = pd.DataFrame(continuous_run)
    
    # C. Peak Rank After Re-entry
    peak_rank = run_df["position"].min()
    peak_date = run_df.loc[run_df["position"].idxmin(), "date"]
    days_to_peak = (peak_date - reentry_date).days # Calendar days to peak
    
    # D. Momentum Intensity Score (Project-Defined Proxy)
    # --------------------------------------------------------
    # Component 1: Rank Jump (Max possible jump is 49. Normalize to 0-100)
    norm_rank_jump = max(0, min((rank_jump / 49) * 100, 100))
    
    # Component 2: Popularity Spike (Cap positive spikes at 50% increase for max points)
    norm_pop_spike = max(0, min((popularity_change_rate / 50) * 100, 100))
    
    # Component 3: Peak Rank Performance (Rank 1 = 100 pts, Rank 50 = ~2 pts)
    norm_peak = ((51 - peak_rank) / 50) * 100
    
    # Weights: 40% Rank Jump, 30% Popularity Spike, 30% Peak Rank
    momentum_score = (norm_rank_jump * 0.40) + (norm_pop_spike * 0.30) + (norm_peak * 0.30)
    
    momentum_results.append({
        "song": song,
        "artist": artist,
        "reentry_number": row["reentry_number"],
        "reentry_date": reentry_date.date(),
        "rank_jump_magnitude": rank_jump,
        "popularity_change": popularity_change,
        "popularity_change_rate": round(popularity_change_rate, 2),
        "post_reentry_peak_rank": peak_rank,
        "days_to_peak": days_to_peak,
        "momentum_intensity_score": round(momentum_score, 2)
    })

# ============================================================
# 5. CREATE AND SAVE DATAFRAME
# ============================================================
momentum_df = pd.DataFrame(momentum_results)
momentum_df = momentum_df.sort_values("momentum_intensity_score", ascending=False).reset_index(drop=True)

momentum_df.to_csv(output_file, index=False)

# ============================================================
# 6. SUMMARY CONSOLE OUTPUT
# ============================================================
print("\n========== MOMENTUM SPIKE ANALYSIS ==========")
print(f"Total comeback events analyzed: {len(momentum_df):,}")
print(f"Average Momentum Intensity Score: {momentum_df['momentum_intensity_score'].mean():.2f}")

print("\n========== TOP 10 STRONGEST COMEBACKS (MOMENTUM SCORE) ==========")
top_momentum = momentum_df[[
    "song", "artist", "reentry_date", "rank_jump_magnitude", 
    "popularity_change_rate", "post_reentry_peak_rank", "momentum_intensity_score"
]].head(10)
print(top_momentum.to_string(index=False))

print("\n" + "=" * 60)
print("       COMEBACK MOMENTUM ANALYSIS COMPLETE")
print("=" * 60)
print(f"Results saved to:\n{output_file}")
print("=" * 60)