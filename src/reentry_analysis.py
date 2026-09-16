import pandas as pd
from pathlib import Path
import numpy as np

# ============================================================
# 1. FILE PATHS
# ============================================================
input_file = Path(r"E:\spotify-top50\data\south_korea_top50_clean.csv")
output_file = Path(r"E:\spotify-top50\data\south_korea_reentry_analysis.csv")

# ============================================================
# 2. LOAD CLEAN DATA
# ============================================================
print("\n========== LOADING CLEAN DATA ==========")
df = pd.read_csv(input_file)
df["date"] = pd.to_datetime(df["date"])

# Sort by song, artist and date
df = df.sort_values(["song", "artist", "date"]).reset_index(drop=True)
print(f"Rows loaded: {len(df):,}")

# ============================================================
# 3. GLOBAL OBSERVED CHART DATES MAPPING
# ============================================================
# Extract strictly observed chart dates
global_dates = sorted(df["date"].unique())
date_to_index = {date: idx for idx, date in enumerate(global_dates)}

print(f"Total OBSERVED chart dates: {len(global_dates)}")

# ============================================================
# 4. DETECT RE-ENTRIES (OBSERVED GAPS)
# ============================================================
reentries = []

for (song, artist), group in df.groupby(["song", "artist"]):
    group = group.sort_values("date")
    
    previous_date = None
    previous_rank = None
    reentry_counter = 0
    
    for _, row in group.iterrows():
        current_date = row["date"]
        current_rank = row["position"]
        
        # First appearance
        if previous_date is None:
            previous_date = current_date
            previous_rank = current_rank
            continue
            
        prev_idx = date_to_index[previous_date]
        curr_idx = date_to_index[current_date]
        
        # Gap based strictly on missing observed chart snapshots
        observed_days_absent = curr_idx - prev_idx - 1
        
        if observed_days_absent > 0:
            reentry_counter += 1
            rank_recovery = previous_rank - current_rank
            rank_recovery_percent = (rank_recovery / previous_rank) * 100
            
            # Determine recovery type
            if rank_recovery > 0:
                recovery_type = "Positive"
            elif rank_recovery < 0:
                recovery_type = "Negative"
            else:
                recovery_type = "Neutral"
                
            reentries.append({
                "song": song,
                "artist": artist,
                "reentry_number": reentry_counter,
                "last_chart_date": previous_date.date(),
                "last_rank": previous_rank,
                "reentry_date": current_date.date(),
                "reentry_rank": current_rank,
                "days_absent": observed_days_absent, # observed chart snapshots absent
                "rank_recovery": rank_recovery,
                "rank_recovery_percent": round(rank_recovery_percent, 2),
                "rank_jump_magnitude": rank_recovery, # As defined in momentum spec
                "recovery_type": recovery_type
            })
            
        previous_date = current_date
        previous_rank = current_rank

# ============================================================
# 5. CREATE AND SAVE RE-ENTRY DATAFRAME
# ============================================================
reentry_df = pd.DataFrame(reentries)

if reentry_df.empty:
    print("\nNo re-entry events were detected.")
else:
    reentry_df = reentry_df.sort_values("reentry_date").reset_index(drop=True)
    reentry_df.to_csv(output_file, index=False)
    
    # ========================================================
    # 6. SUMMARY CONSOLE OUTPUT
    # ========================================================
    print("\n========== RE-ENTRY ANALYSIS ==========")
    print(f"Total re-entry events: {len(reentry_df):,}")
    print(f"Unique songs with re-entry: {reentry_df['song'].nunique():,}")
    
    print("\n========== TOP RE-ENTERING SONGS ==========")
    top_reentries = reentry_df.groupby(["song", "artist"])["reentry_number"].max().reset_index()
    top_reentries = top_reentries.sort_values("reentry_number", ascending=False).head(10)
    print(top_reentries.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("          RE-ENTRY ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"Results saved to:\n{output_file}")
    print("=" * 60)