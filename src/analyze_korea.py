import pandas as pd
from pathlib import Path


# ============================================================
# 1. FILE PATHS
# ============================================================

file_path = Path(
    r"E:\spotify-top50\data\spotify-streaming-top-50-south-korea.csv"
)

output_file = Path(
    r"E:\spotify-top50\data\south_korea_top50_clean.csv"
)


# ============================================================
# 2. LOAD DATASET
# ============================================================

print("\n========== LOADING DATASET ==========")

df = pd.read_csv(file_path)

print("Dataset loaded successfully!")


# ============================================================
# 3. BASIC INFORMATION
# ============================================================

print("\n========== DATASET INFORMATION ==========")

print("Rows:", len(df))
print("Columns:", list(df.columns))


# ============================================================
# 4. CONVERT DATES
# ============================================================

print("\n========== CONVERTING DATES ==========")

# Chart date
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

# Release date
# Some values may contain only a year such as "1963".
# format="mixed" allows different date formats.
df["release_date"] = pd.to_datetime(
    df["release_date"],
    format="mixed",
    errors="coerce"
)

print("Date conversion completed.")


# ============================================================
# 5. CHECK INVALID DATES
# ============================================================

print("\n========== INVALID DATE CHECK ==========")

invalid_chart_dates = df["date"].isna().sum()
invalid_release_dates = df["release_date"].isna().sum()

print("Invalid chart dates:", invalid_chart_dates)
print("Invalid release dates:", invalid_release_dates)


# ============================================================
# 6. SORT DATA
# ============================================================

df = df.sort_values(
    ["song", "artist", "date"]
).reset_index(drop=True)


# ============================================================
# 7. CHECK DATE RANGE
# ============================================================

print("\n========== DATE RANGE ==========")

print(
    "Start date:",
    df["date"].min().date()
)

print(
    "End date:",
    df["date"].max().date()
)


# ============================================================
# 8. MISSING VALUES
# ============================================================

print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())


# ============================================================
# 9. UNIQUE SONGS
# ============================================================

print("\n========== UNIQUE SONGS ==========")

print(
    "Unique songs:",
    df["song"].nunique()
)


# ============================================================
# 10. UNIQUE ARTISTS
# ============================================================

print("\n========== UNIQUE ARTISTS ==========")

print(
    "Unique artists:",
    df["artist"].nunique()
)


# ============================================================
# 11. SONGS PER DAY
# ============================================================

print("\n========== SONGS PER DAY ==========")

songs_per_day = df.groupby("date").size()

print(
    "Minimum songs per day:",
    songs_per_day.min()
)

print(
    "Maximum songs per day:",
    songs_per_day.max()
)

print(
    "Average songs per day:",
    round(songs_per_day.mean(), 2)
)


# ============================================================
# 12. POSITION CHECK
# ============================================================

print("\n========== POSITION CHECK ==========")

print(
    "Minimum position:",
    df["position"].min()
)

print(
    "Maximum position:",
    df["position"].max()
)


# ============================================================
# 13. DUPLICATE CHECK
# ============================================================

print("\n========== DUPLICATE CHECK ==========")

duplicates = df.duplicated(
    subset=["date", "position"]
).sum()

print(
    "Duplicate date-position records:",
    duplicates
)


# ============================================================
# 14. DUPLICATE SONG RECORDS
# ============================================================

duplicate_songs = df.duplicated(
    subset=["date", "song", "artist"]
).sum()

print(
    "Duplicate date-song-artist records:",
    duplicate_songs
)


# ============================================================
# 15. CHECK TOP 50 VALIDITY
# ============================================================

print("\n========== TOP 50 VALIDATION ==========")

invalid_positions = df[
    (df["position"] < 1) |
    (df["position"] > 50)
]

print(
    "Records outside Top 50:",
    len(invalid_positions)
)


# ============================================================
# 16. DISPLAY SAMPLE DATA
# ============================================================

print("\n========== FIRST 10 ROWS ==========")

print(
    df[
        [
            "date",
            "position",
            "song",
            "artist",
            "popularity",
            "release_date"
        ]
    ].head(10).to_string(index=False)
)


# ============================================================
# 17. SAVE CLEAN DATASET
# ============================================================

print("\n========== SAVING CLEAN DATA ==========")

df.to_csv(
    output_file,
    index=False
)

print("Clean dataset saved successfully!")

print(
    "File:",
    output_file
)


# ============================================================
# 18. FINAL SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("              ANALYSIS PREPARATION COMPLETE")
print("=" * 60)

print("Total records       :", len(df))
print("Unique songs        :", df["song"].nunique())
print("Unique artists      :", df["artist"].nunique())
print("Chart start         :", df["date"].min().date())
print("Chart end           :", df["date"].max().date())
print("Invalid chart dates :", invalid_chart_dates)
print("Invalid release dates:", invalid_release_dates)
print("Duplicate positions :", duplicates)
print("Outside Top 50      :", len(invalid_positions))

print("\nClean dataset:")
print(output_file)

print("\nNext step: Chart Re-entry Analysis")
print("=" * 60)