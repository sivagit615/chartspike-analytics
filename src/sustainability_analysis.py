import pandas as pd
from pathlib import Path

# ============================================================
# 1. FILE PATHS
# ============================================================
clean_file = Path(r"E:\spotify-top50\data\south_korea_top50_clean.csv")
momentum_file = Path(r"E:\spotify-top50\data\south_korea_comeback_momentum.csv")
output_file = Path(r"E:\spotify-top50\data\south_korea_chart_persistence.csv")

# ============================================================
# 2. LOAD DATA
# ============================================================
print("\n========== LOADING DATA ==========")
df_clean = pd.read_csv(clean_file)
df_clean["date"] = pd.to_datetime(df_clean["date"])

df_momentum = pd.read_csv(momentum_file)
df_momentum["reentry_date"] = pd.to_datetime(df_momentum["reentry_date"])

print(f"Momentum events loaded: {len(df_momentum):,}")

# ============================================================
# 3. GLOBAL OBSERVED CHART DATES MAPPING
# ============================================================
global_dates = sorted(df_clean["date"].unique())
date_to_index = {date: idx for idx, date in enumerate(global_dates)}

# ============================================================
# 4. CALCULATE SUSTAINABILITY METRICS
# ============================================================
sustainability_results = []

for _, row in df_momentum.iterrows():
    song = row["song"]
    artist = row["artist"]
    reentry_date = row["reentry_date"]
    
    # Filter the clean dataset for this specific song & artist
    song_df = df_clean[(df_clean["song"] == song) & (df_clean["artist"] == artist)].sort_values("date")
    
    # Focus only on dates on or after the re-entry
    post_reentry_df = song_df[song_df["date"] >= reentry_date].copy()
    
    continuous_run = []
    current_global_idx = date_to_index[reentry_date]
    
    for _, pr_row in post_reentry_df.iterrows():
        row_idx = date_to_index[pr_row["date"]]
        
        if row_idx == current_global_idx:
            continuous_run.append(pr_row)
            current_global_idx += 1
        else:
            break # Gap detected, continuous run ends
            
    run_df = pd.DataFrame(continuous_run)
    
    # A. Retention Days (Observed days in continuous run)
    retention_days = len(run_df)
    
    # B. Rank Decay Speed
    peak_idx = run_df["position"].idxmin()
    peak_rank = run_df.loc[peak_idx, "position"]
    peak_date = run_df.loc[peak_idx, "date"]
    
    end_rank = run_df.iloc[-1]["position"]
    end_date = run_df.iloc[-1]["date"]
    
    # Calendar days elapsed since peak within this run
    days_after_peak = (end_date - peak_date).days
    
    if days_after_peak > 0:
        # Positive value means losing ranks (e.g., dropping from 10 to 40 over 5 days = 6 ranks/day)
        rank_decay_speed = (end_rank - peak_rank) / days_after_peak
    else:
        rank_decay_speed = 0.0 # Peaked on the last day, no decay observed
        
    # C. Rank Volatility (Standard Deviation)
    rank_volatility = run_df["position"].std() if retention_days > 1 else 0.0
    
    # Merge with original momentum row
    result_dict = row.to_dict()
    result_dict.update({
        "retention_observed_days": retention_days,
        "end_of_run_rank": end_rank,
        "rank_decay_speed": round(rank_decay_speed, 2),
        "rank_volatility": round(rank_volatility, 2)
    })
    
    sustainability_results.append(result_dict)

# ============================================================
# 5. CREATE AND SAVE DATAFRAME
# ============================================================
sust_df = pd.DataFrame(sustainability_results)
sust_df = sust_df.sort_values("retention_observed_days", ascending=False).reset_index(drop=True)

sust_df.to_csv(output_file, index=False)

# ============================================================
# 6. SUMMARY CONSOLE OUTPUT
# ============================================================
print("\n========== MOMENTUM SUSTAINABILITY ANALYSIS ==========")
print(f"Total events analyzed: {len(sust_df):,}")
print(f"Average post-comeback retention: {sust_df['retention_observed_days'].mean():.2f} observed days")
print(f"Average rank decay speed: {sust_df['rank_decay_speed'].mean():.2f} positions/day")

print("\n========== MOST STABLE COMEBACKS (MIN 7 DAYS RETENTION) ==========")
# Find songs that stayed at least a week with the lowest volatility (most stable)
stable_df = sust_df[sust_df["retention_observed_days"] >= 7].sort_values("rank_volatility", ascending=True).head(10)
print(stable_df[[
    "song", "artist", "retention_observed_days", "rank_volatility", "momentum_intensity_score"
]].to_string(index=False))

print("\n" + "=" * 60)
print("     MOMENTUM SUSTAINABILITY ANALYSIS COMPLETE")
print("=" * 60)
print(f"Results saved to:\n{output_file}")
print("=" * 60)