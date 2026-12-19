# OpenStreetMap — Estonia Transportation Network
# Data provider: Geofabrik
# Contributors: OpenStreetMap contributors
# Dataset: gis_osm_roads_free_1.shp
# Features: Road density and trail density (km/km²)
# Exports: grid_accessibility.gpkg, grid_accessibility.csv

import geopandas as gpd
import matplotlib.pyplot as plt

grid = gpd.read_file(
    "data/processed/grid.gpkg"
)

roads = gpd.read_file(
    "data/raw/osm/gis_osm_roads_free_1.shp"
)

roads = roads.to_crs(epsg=3301)
grid = grid.to_crs(epsg=3301)

print(roads.head())
print(roads.shape)
print(roads.columns.tolist())

print(roads["fclass"].value_counts())

# Split roads and trails
road_classes = [
    "motorway",
    "trunk",
    "primary",
    "secondary",
    "tertiary",
    "residential",
    "unclassified",
    "service",
    "living_street",
    "motorway_link",
    "trunk_link",
    "primary_link",
    "secondary_link",
    "tertiary_link"
]

trail_classes = [
    "footway",
    "path",
    "cycleway",
    "bridleway",
    "pedestrian",
    "steps",
    "track",
    "track_grade1",
    "track_grade2",
    "track_grade3",
    "track_grade4",
    "track_grade5"
]

road_network = roads[
    roads["fclass"].isin(road_classes)
].copy()

trail_network = roads[
    roads["fclass"].isin(trail_classes)
].copy()

# Clip segments
road_segments = gpd.overlay(
    road_network[["geometry"]],
    grid[["cell_id", "geometry"]],
    how="intersection",
    keep_geom_type=True
)

# Segment lengths
road_segments["length_km"] = (
    road_segments.geometry.length / 1000
)

# Group roads by cell
road_lengths = road_segments.groupby(
    "cell_id"
)["length_km"].sum()

grid["road_km"] = (
    grid["cell_id"].map(road_lengths).fillna(0)
)

grid["road_density"] = (
    grid["road_km"] / grid["area_km2"]
)

# Trail density
trail_segments = gpd.overlay(
    trail_network[["geometry"]],
    grid[["cell_id", "geometry"]],
    how="intersection",
    keep_geom_type=True
)

trail_segments["length_km"] = (
    trail_segments.geometry.length / 1000
)

trail_lengths = trail_segments.groupby(
    "cell_id"
)["length_km"].sum()

grid["trail_km"] = (
    grid["cell_id"].map(trail_lengths).fillna(0)
)

grid["trail_density"] = (
    grid["trail_km"] / grid["area_km2"]
)

# Graph mapped accessability and reporting
fig, axes = plt.subplots(1, 3, figsize=(18, 7))

variables = [
    "record_count",
    "road_density",
    "trail_density"
]

titles = [
    "Digital Biodiversity Records",
    "Road Density",
    "Trail Density"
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

# Save data
grid.to_file(
    "data/processed/grid_accessibility.gpkg",
    driver="GPKG"
)

grid.drop(columns="geometry").to_csv(
    "data/processed/grid_accessibility.csv",
    index=False
)

print(grid[[
    "record_count",
    "species_richness",
    "road_density",
    "trail_density"
]].describe())

# Digital biodiversity, road density, trail density percentages