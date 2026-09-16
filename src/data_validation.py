import pandas as pd
from pathlib import Path


# ============================================================
# SOUTH KOREA TOP 50
# DATA VALIDATION & PREPARATION
# ============================================================

BASE_DIR = Path(r"E:\spotify-top50")
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "Atlantic_South_Korea.csv"
OUTPUT_FILE = DATA_DIR / "south_korea_top50_clean.csv"


print("=" * 70)
print("SOUTH KOREA TOP 50 - DATA VALIDATION")
print("=" * 70)


# ------------------------------------------------------------
# 1. CHECK FILE
# ------------------------------------------------------------

if not INPUT_FILE.exists():
    print("\nERROR: Dataset not found!")
    print(INPUT_FILE)
    raise SystemExit


# ------------------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------------------

print("\nLoading dataset...")

df = pd.read_csv(INPUT_FILE)

# Preserve original row order.
# This is important when duplicate snapshots exist.
df["_original_order"] = range(len(df))

print("Dataset loaded successfully.")


# ------------------------------------------------------------
# 3. REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "date",
    "position",
    "song",
    "artist",
    "popularity",
    "duration_ms",
    "album_type",
    "total_tracks",
    "is_explicit",
    "album_cover_url"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    print("\nMissing columns:")

    for col in missing_columns:
        print("-", col)

    raise SystemExit


print("\nAll required columns are present. ✓")


# ------------------------------------------------------------
# 4. DATE CONVERSION
# ------------------------------------------------------------

print("\nConverting dates...")

# Dataset uses day-month-year format
df["date"] = pd.to_datetime(
    df["date"],
    dayfirst=True,
    errors="coerce"
)


# ------------------------------------------------------------
# 5. NUMERIC CONVERSION
# ------------------------------------------------------------

df["position"] = pd.to_numeric(
    df["position"],
    errors="coerce"
)

df["popularity"] = pd.to_numeric(
    df["popularity"],
    errors="coerce"
)

df["duration_ms"] = pd.to_numeric(
    df["duration_ms"],
    errors="coerce"
)

df["total_tracks"] = pd.to_numeric(
    df["total_tracks"],
    errors="coerce"
)


# ------------------------------------------------------------
# 6. TEXT CLEANING
# ------------------------------------------------------------

df["song"] = (
    df["song"]
    .astype(str)
    .str.strip()
)

df["artist"] = (
    df["artist"]
    .astype(str)
    .str.strip()
)

df["album_type"] = (
    df["album_type"]
    .astype(str)
    .str.strip()
)


# ------------------------------------------------------------
# 7. DURATION IN MINUTES
# ------------------------------------------------------------

df["duration_minutes"] = (
    df["duration_ms"] / 60000
).round(2)


# ============================================================
# 8. ORIGINAL DATA INFORMATION
# ============================================================

print("\n")
print("=" * 70)
print("ORIGINAL DATASET")
print("=" * 70)

print(f"\nRows: {len(df):,}")

print(
    f"Date range: "
    f"{df['date'].min().date()} "
    f"to "
    f"{df['date'].max().date()}"
)

print(
    f"Unique songs: {df['song'].nunique()}"
)

print(
    f"Unique artists: {df['artist'].nunique()}"
)


# ============================================================
# 9. EXACT DUPLICATE REMOVAL
# ============================================================

print("\n")
print("=" * 70)
print("EXACT DUPLICATES")
print("=" * 70)


exact_duplicates = df.duplicated(
    subset=required_columns
).sum()


print(
    f"\nExact duplicate rows: {exact_duplicates}"
)


if exact_duplicates > 0:

    df = df.drop_duplicates(
        subset=required_columns,
        keep="first"
    ).copy()


# ============================================================
# 10. FIND DUPLICATE DATE SNAPSHOTS
# ============================================================

print("\n")
print("=" * 70)
print("DUPLICATE DATE SNAPSHOTS")
print("=" * 70)


songs_per_date = (
    df.groupby("date")
    .size()
)


duplicate_snapshot_dates = songs_per_date[
    songs_per_date > 50
]


if len(duplicate_snapshot_dates) == 0:

    print("\nNo duplicate snapshots detected.")

else:

    print(
        "\nDuplicate snapshot dates:"
    )

    print(
        duplicate_snapshot_dates
        .to_string()
    )


# ============================================================
# 11. KEEP ONE TOP-50 SNAPSHOT PER DATE
# ============================================================
#
# IMPORTANT:
#
# If a date contains more than 50 records, the dataset has
# multiple snapshots for that date.
#
# Since no timestamp is available, we retain the FIRST
# complete 1-50 snapshot according to the original file order.
#
# This gives us exactly one Top-50 chart per date.
#
# ============================================================

print("\n")
print("=" * 70)
print("DUPLICATE SNAPSHOT CLEANING")
print("=" * 70)


clean_parts = []


for current_date, group in df.groupby(
    "date",
    sort=True
):

    group = group.sort_values(
        "_original_order"
    ).copy()

    # Valid positions
    valid_group = group[
        group["position"].between(1, 50)
    ].copy()

    # --------------------------------------------------------
    # If exactly one complete Top 50 exists
    # --------------------------------------------------------

    if len(valid_group) == 50:

        selected = valid_group.copy()

    else:

        # ----------------------------------------------------
        # Look for a complete set of positions 1-50
        # ----------------------------------------------------

        position_counts = (
            valid_group["position"]
            .value_counts()
        )

        has_all_positions = all(
            position in position_counts.index
            for position in range(1, 51)
        )

        if has_all_positions:

            # Keep first occurrence of each position
            selected = (
                valid_group
                .drop_duplicates(
                    subset=["position"],
                    keep="first"
                )
                .sort_values("position")
            )

            # Make sure exactly 50 rows
            selected = selected.head(50)

        else:

            print(
                f"\nWARNING: {current_date.date()} "
                f"does not contain a complete Top 50."
            )

            selected = (
                valid_group
                .drop_duplicates(
                    subset=["position"],
                    keep="first"
                )
                .sort_values("position")
                .head(50)
            )

    clean_parts.append(selected)


# Combine all dates

df = pd.concat(
    clean_parts,
    ignore_index=True
)


# ============================================================
# 12. REMOVE INTERNAL HELPER COLUMN
# ============================================================

df = df.drop(
    columns=["_original_order"],
    errors="ignore"
)


# ============================================================
# 13. FINAL VALIDATION
# ============================================================

print("\n")
print("=" * 70)
print("FINAL VALIDATION")
print("=" * 70)


songs_per_day = (
    df.groupby("date")
    .size()
)


print(
    f"\nFinal rows: {len(df):,}"
)

print(
    f"Number of chart dates: "
    f"{df['date'].nunique():,}"
)

print(
    f"Minimum songs/day: "
    f"{songs_per_day.min()}"
)

print(
    f"Maximum songs/day: "
    f"{songs_per_day.max()}"
)

print(
    f"Average songs/day: "
    f"{songs_per_day.mean():.2f}"
)


# ------------------------------------------------------------
# Invalid days
# ------------------------------------------------------------

invalid_days = songs_per_day[
    songs_per_day != 50
]


print(
    f"\nDays not containing exactly 50 entries: "
    f"{len(invalid_days)}"
)


if len(invalid_days) > 0:

    print("\nProblematic dates:")

    print(
        invalid_days.to_string()
    )


# ------------------------------------------------------------
# Position validation
# ------------------------------------------------------------

invalid_positions = df[
    ~df["position"].between(1, 50)
]


print(
    f"\nPositions outside 1-50: "
    f"{len(invalid_positions)}"
)


# ------------------------------------------------------------
# Duplicate date-position
# ------------------------------------------------------------

duplicate_date_position = (
    df.duplicated(
        subset=["date", "position"]
    ).sum()
)


print(
    f"Duplicate date-position records: "
    f"{duplicate_date_position}"
)


# ------------------------------------------------------------
# Duplicate song-artist per day
# ------------------------------------------------------------

duplicate_song_artist = (
    df.duplicated(
        subset=[
            "date",
            "song",
            "artist"
        ]
    ).sum()
)


print(
    f"Duplicate date-song-artist records: "
    f"{duplicate_song_artist}"
)


# ------------------------------------------------------------
# Missing values
# ------------------------------------------------------------

print("\nMissing values:")

print(
    df.isnull()
    .sum()
    .to_string()
)


# ------------------------------------------------------------
# Popularity
# ------------------------------------------------------------

print("\nPopularity range:")

print(
    f"Minimum: {df['popularity'].min()}"
)

print(
    f"Maximum: {df['popularity'].max()}"
)


# ============================================================
# 14. SAVE CLEAN DATA
# ============================================================

df = df.sort_values(
    ["date", "position"]
).reset_index(drop=True)


df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# 15. FINAL SUMMARY
# ============================================================

print("\n")
print("=" * 70)
print("DATA VALIDATION COMPLETE")
print("=" * 70)

print(
    "\nClean dataset saved to:"
)

print(OUTPUT_FILE)

print("\nFinal dataset:")

print(
    f"Rows          : {len(df):,}"
)

print(
    f"Chart dates   : {df['date'].nunique():,}"
)

print(
    f"Unique songs  : {df['song'].nunique():,}"
)

print(
    f"Unique artists: {df['artist'].nunique():,}"
)

print(
    "\nReady for:"
)

print(
    "Chart Re-entry Detection"
)