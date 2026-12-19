# Sources: geoBoundaries and GBIF / iNaturalist
# Spatial resolution: 5 km × 5 km
# Minimum retained cell area: 5 km²
# Total geographic cells: 1,850
# Exports: grid.gpkg, grid.csv

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import math

from shapely.geometry import box

# Load data
estonia = gpd.read_file("data/processed/estonia.gpkg")

observations = gpd.read_file(
    "data/processed/observations.gpkg"
)

# Grid size (in m)
cell_size = 5000

# Get Estonia bounds
min_x, min_y, max_x, max_y = estonia.total_bounds

print("Minimum X:", min_x)
print("Maximum X:", max_x)
print("Minimum Y:", min_y)
print("Maximum Y:", max_y)

# Create grid
cells = []

start_x = math.floor(min_x / cell_size) * cell_size
end_x = math.ceil(max_x / cell_size) * cell_size

start_y = math.floor(min_y / cell_size) * cell_size
end_y = math.ceil(max_y / cell_size) * cell_size

for x in range(start_x, end_x, cell_size):
    for y in range(start_y, end_y, cell_size):

        polygon = box(
            x,
            y,
            x + cell_size,
            y + cell_size
        )

        cells.append({
            "cell_id": f"{x}_{y}",
            "grid_x": x,
            "grid_y": y,
            "geometry": polygon
        })

grid = gpd.GeoDataFrame(
    cells,
    crs=estonia.crs
)

print("Total grid cells:", len(grid))

grid = gpd.clip(grid, estonia)

# Cell area (km^2)
grid["area_km2"] = grid.geometry.area / 1_000_000

# Remove small fragments
grid = grid[grid["area_km2"] >= 5].copy()

grid = grid.reset_index(drop=True)

print("Retained Estonian grid cells:", len(grid))

# Draw grids
fig, ax = plt.subplots(figsize=(12, 8))

grid.plot(
    ax=ax,
    facecolor="#e2ece4",
    edgecolor="gray",
    linewidth=0.3
)

estonia.boundary.plot(
    ax=ax,
    color="black",
    linewidth=0.8
)

ax.set_axis_off()
plt.title("Estonia: 5 km Geographic Grid")
plt.show()


# Join observations and grids
joined = gpd.sjoin(
    observations,
    grid[["cell_id", "geometry"]],
    how="inner",
    predicate="intersects"
)

# Don't double count observations
joined = joined.sort_values("cell_id")
joined = joined.drop_duplicates(subset="gbifID")

# Digital observation counts
counts = joined.groupby("cell_id").size()

grid["record_count"] = (
    grid["cell_id"].map(counts).fillna(0).astype(int)
)

# Fill empty geographic cells
richness = joined.groupby("cell_id")["speciesKey"].nunique()

grid["species_richness"] = (
    grid["cell_id"].map(richness).fillna(0).astype(int)
)


# Create biodiversity figure (grids, observatios, map)
fig, ax = plt.subplots(figsize=(12, 8))

grid.plot(
    column="record_count",
    cmap="YlGn",
    legend=True,
    edgecolor="gray",
    linewidth=0.1,
    ax=ax
)

plt.title("Digital Biodiversity Records per Geographic Cell")
ax.set_axis_off()

plt.tight_layout()
plt.show()


# Save plot
grid.to_file(
    "data/processed/grid.gpkg",
    driver="GPKG"
)

grid.drop(columns="geometry").to_csv(
    "data/processed/grid.csv",
    index=False
)

print("\nTotal records:", grid["record_count"].sum())

print("Zero-record cells:",
      (grid["record_count"] == 0).sum())

print("\nGrid saved successfully.")