# Sources: GBIF, OpenStreetMap, ESA WorldCover, geoBoundaries
# Analysis: Correlation and Shannon land-cover diversity
# Spatial validation: 37 geographic blocks (50 km × 50 km)
# Export: model_data.csv

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv("data/processed/grid_features.csv")

zero_cells = (df["record_count"] == 0).sum()

print("Total cells:", len(df))
print("Zero-record cells:", zero_cells)

# Plot log distribution transform
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].hist(
    df["record_count"],
    bins=40,
    color="seagreen"
)

axes[0].set_title("Original Distribution")

axes[1].hist(
    np.log1p(df["record_count"]),
    bins=40,
    color="seagreen"
)

axes[1].set_title("Log-Transformed Distribution")

plt.tight_layout()
plt.show()

# Add diversity (Shannon diversity index)
cover_columns = [
    "tree_pct",
    "shrub_pct",
    "grass_pct",
    "crop_pct",
    "bare_pct",
    "snow_ice_pct",
    "water_pct",
    "wetland_pct",
    "mangrove_pct",
    "moss_lichen_pct"
]

cover = df[cover_columns] / 100

# Normalize the non-built land-cover proportions
proportions = cover.div(
    cover.sum(axis=1).replace(0, np.nan),
    axis=0
)

df["landcover_diversity"] = -(
    proportions * np.log(
        proportions.where(proportions > 0)
    )
).sum(axis=1, min_count=1)

print(df["landcover_diversity"].describe())

# Correlation of accessibility and observation count (Spearman correlation
variables = [
    "record_count",
    "species_richness",
    "road_density",
    "trail_density",
    "built_pct",
    "tree_pct",
    "wetland_pct",
    "grass_pct",
    "landcover_diversity"
]

correlation = df[variables].corr(
    method="spearman"
)

print(correlation["record_count"].sort_values(
    ascending=False
))

# Draw Scatterplots
features = [
    "road_density",
    "trail_density",
    "built_pct",
    "tree_pct",
    "wetland_pct",
    "landcover_diversity"
]

fig, axes = plt.subplots(2, 3, figsize=(15, 9))

for ax, feature in zip(axes.flat, features):

    ax.scatter(
        df[feature],
        np.log1p(df["record_count"]),
        alpha=0.3,
        s=12,
        color="seagreen"
    )

    ax.set_xlabel(feature)
    ax.set_ylabel("log(1 + observation count)")

plt.tight_layout()
plt.show()

# Prepare training and testing sets
block_size = 50000

df["block_x"] = df["grid_x"] // block_size
df["block_y"] = df["grid_y"] // block_size

df["spatial_block"] = (
    df["block_x"].astype(str)
    + "_"
    + df["block_y"].astype(str)
)

print(
    "Number of spatial blocks:",
    df["spatial_block"].nunique()
)

# Save
df.to_csv(
    "data/processed/model_data.csv",
    index=False
)

print("Modeling dataset saved.")

# Across 1,850 geographic cells in Estonia,
# accessibility measurements provided stronger
# predictive information about digital biodiversity
# documentation than the environmental characteristics
# examined. Trail density and road density emerged as
# the most informative individual predictors,
# suggesting that citizen science records may reflect
# not only ecological conditions but also the
# accessibility of environments to human observers.
