# The Unseen Forest: original field observations and national grid cells.
# Sources: original field data (December 2026), GBIF/iNaturalist (2021–2025),
# and the existing Estonia boundary and 5 km research grid.

from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/processed"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

# 1. Load national geography and the cleaned, spatially linked field data.
grid = gpd.read_file(DATA / "grid_features.gpkg").to_crs(epsg=3301)
estonia = gpd.read_file(DATA / "estonia.gpkg").to_crs(epsg=3301)


def load_points(filename):
    df = pd.read_csv(DATA / filename)
    return gpd.GeoDataFrame(
        df, geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
        crs="EPSG:4326"
    ).to_crs(epsg=3301)


sites = load_points("field_sites_grid.csv")
photos = load_points("field_observations_grid.csv")

# 2. Log-transform historical counts to make low-count cells visible.
# Zero records are retained. The colorbar is labeled in original counts.
grid["log_records"] = np.log1p(grid["record_count"])
norm = Normalize(vmin=0, vmax=max(1, grid["log_records"].max()))
cmap = plt.get_cmap("YlGn")

# The orange outlines include BOTH session cells and actual photograph cells.
visited_ids = set(sites["national_cell_id"].dropna()) | set(photos["national_cell_id"].dropna())
visited = grid[grid["cell_id"].isin(visited_ids)]

# A distinct color for each field site. Marker shape distinguishes site/photo.
site_names = list(sites["site"].unique())
palette = ["#2563b8", "#914a9c", "#d45a24", "#078a95", "#d49a00"]
colors = {site: palette[i % len(palette)] for i, site in enumerate(site_names)}

# Group inset maps by the session's national cell. Forest and bog share one.
regions = list(sites.dropna(subset=["national_cell_id"]).groupby("national_cell_id", sort=False))
if not regions:
    raise ValueError("No field sessions matched a grid cell. Run field_geospatial.py first.")

# 3. Draw the same national record-count layer on each map.
def draw_base(ax, bounds):
    grid.plot(ax=ax, column="log_records", cmap=cmap, norm=norm,
              linewidth=0.15, edgecolor="#d0d5ca")
    estonia.boundary.plot(ax=ax, color="#7b857b", linewidth=0.5)
    visited.boundary.plot(ax=ax, color="#c15b1d", linewidth=1.5, zorder=4)
    xmin, ymin, xmax, ymax = bounds
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    ax.set_axis_off()


def draw_points(ax, sessions, observations, overview=False):
    for name in site_names:
        p = observations[observations["site"] == name]
        s = sessions[sessions["site"] == name]
        if not p.empty:
            p.plot(ax=ax, color=colors[name], marker="o", markersize=13 if overview else 35,
                   edgecolor="white", linewidth=0.65, alpha=0.9, zorder=5)
        if not s.empty:
            s.plot(ax=ax, color=colors[name], marker="^", markersize=65 if overview else 105,
                   edgecolor="white", linewidth=0.9, zorder=6)


def padded_bounds(bounds, minimum_pad=1500):
    xmin, ymin, xmax, ymax = bounds
    pad = max(minimum_pad, 0.06 * max(xmax-xmin, ymax-ymin))
    return xmin-pad, ymin-pad, xmax+pad, ymax+pad


def scale_bar(ax, length_km):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x = x0 + 0.05*(x1-x0)
    y = y0 + 0.06*(y1-y0)
    ax.plot([x, x+1000*length_km], [y, y], color="#25332b", linewidth=2, zorder=8)
    ax.text(x+500*length_km, y+0.02*(y1-y0), f"{length_km} km",
            fontsize=8, ha="center", color="#25332b")


# 4. National overview plus detailed maps of each field region.
fig, axes = plt.subplots(1, 1+len(regions), figsize=(5*(1+len(regions)), 6.0), squeeze=False)
axes = axes[0]
fig.patch.set_facecolor("white")

national = axes[0]
draw_base(national, padded_bounds(estonia.total_bounds, 8000))
draw_points(national, sites, photos, overview=True)
national.set_title("Estonia: national overview", fontsize=12)
scale_bar(national, 50)

for ax, (cell_id, local_sites) in zip(axes[1:], regions):
    # Use linked session IDs, not cell membership, to retain photos that
    # were taken across the boundary of the session's national cell.
    local_photos = photos[photos["session_id"].isin(local_sites["session_id"])]
    local_ids = set(local_sites["national_cell_id"].dropna()) | set(local_photos["national_cell_id"].dropna())
    local_cells = grid[grid["cell_id"].isin(local_ids)]
    bounds = np.vstack([local_cells.total_bounds, local_sites.total_bounds])
    if not local_photos.empty:
        bounds = np.vstack([bounds, local_photos.total_bounds])
    extent = (bounds[:,0].min(), bounds[:,1].min(), bounds[:,2].max(), bounds[:,3].max())
    draw_base(ax, padded_bounds(extent))
    draw_points(ax, local_sites, local_photos)
    names = " & ".join(local_sites["site"].astype(str))
    ax.set_title(f"{names}\n{len(local_photos)} linked observations", fontsize=12)
    scale_bar(ax, 2)

# 5. Legends and colorbar. The log color scale shows actual count labels.
handles = [Line2D([0], [0], marker="^", color="none", markerfacecolor=c,
                  markeredgecolor="white", markersize=11, label=name)
           for name, c in colors.items()]
handles += [
    Line2D([0], [0], marker="o", color="none", markerfacecolor="#525252",
           markeredgecolor="white", markersize=7, label="Photograph (site color)"),
    Patch(facecolor="none", edgecolor="#c15b1d", linewidth=1.5, label="Field-linked grid cell")
]
fig.suptitle("Field observations within Estonia's biodiversity record grid", fontsize=17, y=0.95)
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.12),
           ncol=min(len(handles), 5), frameon=False, fontsize=9)
fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.27, wspace=0.08)
cbax = fig.add_axes([0.32, 0.10, 0.36, 0.022])
cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cbax, orientation="horizontal")
max_count = grid["record_count"].max()
ticks = [v for v in [0, 1, 10, 100, 500] if v <= max_count]
cb.set_ticks(np.log1p(ticks))
cb.set_ticklabels([str(v) for v in ticks])
cb.set_label("Historical records per 5 km cell, 2021–2025 (log color scale)", fontsize=9)
fig.text(0.5, 0.012, "Original site and photograph locations, December 2026. Blank areas are outside the retained grid.",
         ha="center", fontsize=8, color="#555555")

# 6. Save a high-resolution figure locally. Coordinates are visible in the map.
output = RESULTS / "field_map.png"
fig.savefig(output, dpi=300, bbox_inches="tight")
print("Field sessions:", len(sites))
print("Linked photographs:", len(photos))
print("Distinct session grid cells:", sites["national_cell_id"].nunique())
print("Distinct photograph grid cells:", photos["national_cell_id"].nunique())
print("Saved:", output)
plt.show()
