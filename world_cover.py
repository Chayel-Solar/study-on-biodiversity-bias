# ESA WorldCover 2021 (v200)
# N57E021 — Western Estonia
# N57E024 — Central Estonia
# N57E027 — Eastern Estonia
# Original resolution: 10 meters
# Analysis sampling resolution: 100 meters
# Exports: grid_features.gpkg, grid_features.csv

# pip install rasterio numpy

import geopandas as gpd
import rasterio
import numpy as np
import matplotlib.pyplot as plt
import math

from pathlib import Path
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize

# Load accessability grid
grid = gpd.read_file(
    "data/processed/grid_accessibility.gpkg"
)

grid = grid.to_crs(epsg=3301)
grid = grid.reset_index(drop=True)

tiles = sorted(
    Path("data/raw/worldcover").glob("*.tif")
)

print("Number of tiles:", len(tiles))

if len(tiles) != 3:
    raise ValueError("Expected three WorldCover tiles.")

# Create common raster system
resolution = 100

min_x, min_y, max_x, max_y = grid.total_bounds

left = math.floor(min_x / resolution) * resolution
top = math.ceil(max_y / resolution) * resolution

width = math.ceil((max_x - left) / resolution)
height = math.ceil((top - min_y) / resolution)

transform = from_origin(
    left,
    top,
    resolution,
    resolution
)

mosaic = np.zeros(
    (height, width),
    dtype=np.uint8
)

# Combine using nearest-neighbor resampling
for tile in tiles:

    print("Processing:", tile.name)

    destination = np.zeros(
        (height, width),
        dtype=np.uint8
    )

    with rasterio.open(tile) as src:

        reproject(
            source=rasterio.band(src, 1),
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=transform,
            dst_crs="EPSG:3301",
            src_nodata=0,
            dst_nodata=0,
            resampling=Resampling.nearest
        )

    valid = destination != 0

    mosaic[valid] = destination[valid]

# Rasterize grid
grid["raster_id"] = np.arange(
    1,
    len(grid) + 1
)

cell_raster = rasterize(
    zip(grid.geometry, grid["raster_id"]),
    out_shape=mosaic.shape,
    transform=transform,
    fill=0,
    dtype="int32"
)

# Cover type percentages
classes = {
    10: "tree",
    20: "shrub",
    30: "grass",
    40: "crop",
    50: "built",
    60: "bare",
    70: "snow_ice",
    80: "water",
    90: "wetland",
    95: "mangrove",
    100: "moss_lichen"
}

valid = (
    (cell_raster > 0) &
    np.isin(mosaic, list(classes))
)

total_pixels = np.bincount(
    cell_raster[valid],
    minlength=len(grid) + 1
)[1:]

for code, name in classes.items():

    mask = valid & (mosaic == code)

    counts = np.bincount(
        cell_raster[mask],
        minlength=len(grid) + 1
    )[1:]

    proportions = np.divide(
        counts,
        total_pixels,
        out=np.full(len(grid), np.nan),
        where=total_pixels > 0
    )

    grid[f"{name}_pct"] = proportions * 100


# Check
expected_pixels = np.bincount(
    cell_raster[cell_raster > 0],
    minlength=len(grid) + 1
)[1:]

grid["landcover_sample_coverage"] = np.divide(
    total_pixels,
    expected_pixels,
    out=np.full(len(grid), np.nan),
    where=expected_pixels > 0
)

print(grid["landcover_sample_coverage"].describe())

print(
    "Cells with coverage below 95%:",
    (grid["landcover_sample_coverage"] < 0.95).sum()
)

# Draw characteristics grade
fig, axes = plt.subplots(1, 3, figsize=(18, 7))

variables = [
    "tree_pct",
    "wetland_pct",
    "built_pct"
]

titles = [
    "Tree Cover (%)",
    "Herbaceous Wetland Cover (%)",
    "Built-up Cover (%)"
]

for ax, variable, title in zip(axes, variables, titles):

    grid.plot(
        column=variable,
        cmap="YlGn",
        legend=True,
        ax=ax,
        linewidth=0
    )

    ax.set_title(title)
    ax.set_axis_off()

plt.tight_layout()
plt.show()

# Save
grid.to_file(
    "data/processed/grid_features.gpkg",
    driver="GPKG"
)

grid.drop(columns="geometry").to_csv(
    "data/processed/grid_features.csv",
    index=False
)

print("Environmental features saved successfully.")

# Tree cover percent, wetland cover percent, build-up percent