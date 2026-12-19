import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm, PowerNorm, Normalize
from pathlib import Path

# Load geographic dataset
grid = gpd.read_file("data/processed/grid_features.gpkg")

# Create figure
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

# 1. Geographic grid
grid.plot(
    ax=axes[0, 0],
    color="lightgray",
    edgecolor="gray",
    linewidth=0.3
)

axes[0, 0].set_title("5 km Geographic Grid")

# 2. Biodiversity observations
grid.plot(
    ax=axes[0, 1],
    column="record_count",
    cmap="YlGn",
    norm=SymLogNorm(
        linthresh=1,
        vmin=0,
        vmax=grid["record_count"].max()
    ),
    legend=True
)

axes[0, 1].set_title("Digital Biodiversity Records")

# Shared accessibility color scale
density_scale = PowerNorm(
    gamma=0.5,
    vmin=0,
    vmax=max(
        grid["road_density"].max(),
        grid["trail_density"].max()
    )
)

# 3. Road density
grid.plot(
    ax=axes[0, 2],
    column="road_density",
    cmap="Blues",
    norm=density_scale,
    legend=True
)

axes[0, 2].set_title("Road Density (km/km²)")

# 4. Trail density
grid.plot(
    ax=axes[1, 0],
    column="trail_density",
    cmap="Blues",
    norm=density_scale,
    legend=True
)

axes[1, 0].set_title("Trail Density (km/km²)")

# Shared land-cover color scale
cover_scale = Normalize(vmin=0, vmax=100)

# 5. Tree coverage
grid.plot(
    ax=axes[1, 1],
    column="tree_pct",
    cmap="Greens",
    norm=cover_scale,
    legend=True
)

axes[1, 1].set_title("Tree Cover (%)")

# 6. Wetland coverage
grid.plot(
    ax=axes[1, 2],
    column="wetland_pct",
    cmap="Greens",
    norm=cover_scale,
    legend=True
)

axes[1, 2].set_title("Herbaceous Wetland Cover (%)")

# Remove unnecessary axes
for ax in axes.flat:
    ax.set_axis_off()

# Overall figure title
fig.suptitle(
    "The Unseen Forest: Biodiversity and Accessibility in Estonia",
    fontsize=20,
    fontweight="bold"
)

plt.tight_layout(rect=[0, 0.04, 1, 0.95])

fig.text(
    0.5, 0.02,
    "Sources: GBIF/iNaturalist, OpenStreetMap, ESA WorldCover 2021",
    ha="center",
    fontsize=10
)

# Save figure
Path("results").mkdir(exist_ok=True)

plt.savefig(
    "results/full_map.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# Across Estonia, documented biodiversity appears to be concentrated
# in areas with greater road and trail density. In contrast, many areas
# with extensive tree and wetland coverage contain relatively few digital
# observations. Over half (52.8%) of the 1,850 geographic cells contained
# no qualifying biodiversity records.

# These patterns suggest that digital biodiversity databases may reflect
# not only where organisms live, but also where humans can easily access,
# observe and document them. A lack of digital records does not necessarily
# indicate a lack of biodiversity; it may instead reveal a gap in our
# knowledge of the natural world.