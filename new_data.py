# Source: GBIF / iNaturalist Research-grade Observations
# Export: gbif_strict.csv — 18,867 observations
# Export: gbif_broad.csv — 34,797 observations
# Coordinate uncertainty threshold: 1,000 meters

import pandas as pd
from pathlib import Path

df = pd.read_csv(
    "data/raw/gbif.csv",
    sep="\t",
    dtype={"speciesKey": str}
)

original_count = len(df)

columns = [
    "gbifID",
    "kingdom",
    "class",
    "species",
    "speciesKey",
    "taxonRank",
    "decimalLatitude",
    "decimalLongitude",
    "coordinateUncertaintyInMeters",
    "year",
    "month",
    "recordedBy"
]

df = df[columns].copy()

# Print number of missing values
print("Missing values:")
print(df.isna().sum())

# Remove duplicates (by ID)
df = df.drop_duplicates(subset="gbifID")

# Remove rows with empty geographic coordinates
df = df.dropna(
    subset=["decimalLatitude", "decimalLongitude"]
)

# Coordinate uncertainty split
uncertainty = df["coordinateUncertaintyInMeters"]

valid = uncertainty.between(0, 1000)
unknown = uncertainty.isna()

# Df 1: geographic accuracy
df_strict = df[valid].copy()

# Df 2: includes empty uncertainty
df_broad = df[valid | unknown].copy()

print(df_strict.shape)

# Data for broad uncertainty
unknown_uncertainty = uncertainty.isna()

df_broad = df[
    valid | unknown
].copy()

print(df_broad.shape)

# Print counts
print("Counts:")
print("Original:", original_count)
print("Strict:", len(df_strict))
print("Broad:", len(df_broad))

# Retention percentages
strict_retention = len(df_strict) / original_count * 100
broad_retention = len(df_broad) / original_count * 100

print("Retention:")
print(f"Strict: {strict_retention:.2f}%")
print(f"Broad: {broad_retention:.2f}%")

# Create the output directory
Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

# Save cleaned datasets
df_strict.to_csv(
    "data/processed/gbif_strict.csv",
    index=False
)

df_broad.to_csv(
    "data/processed/gbif_broad.csv",
    index=False
)

print("\nCleaned datasets saved successfully.")

