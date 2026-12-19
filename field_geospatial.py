# Link original Estonia field data to the existing national 5 km grid.
from pathlib import Path
import geopandas as gpd
import pandas as pd

DATA = Path("data/processed")

# 1. Load both original field tables and the historical national grid.
sites = pd.read_csv(DATA / "field_site_summary.csv")
observations = pd.read_csv(DATA / "field_observations_checked.csv")
grid = gpd.read_file(DATA / "grid_features.gpkg").to_crs(epsg=3301)

# 2. Select national features. Prefix them to distinguish the historical
# national counts from the original observations collected in December 2026.
features = [
    "cell_id", "record_count", "species_richness", "road_density",
    "trail_density", "tree_pct", "wetland_pct", "built_pct", "area_km2"
]
assert grid["cell_id"].is_unique, "Duplicate national grid cell IDs"
grid = grid[features + ["geometry"]].rename(
    columns={name: "national_" + name for name in features}
)

# 3. Turn longitude/latitude pairs into points and match the grid polygons.
def match_grid(df):
    points = gpd.GeoDataFrame(
        df, geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
        crs="EPSG:4326"
    ).to_crs(grid.crs)
    matched = gpd.sjoin(points, grid, how="left", predicate="within")
    if len(matched) != len(df):
        raise ValueError("A point matched multiple cells. Check grid geometry.")
    return matched.drop(columns="index_right")

site_matches = match_grid(sites)
photo_matches = match_grid(observations)

# 4. Check whether each photograph falls in its linked session's grid cell.
# Retain unmatched points, rather than inventing a nearest-cell assignment.
photo_matches = photo_matches.merge(
    site_matches[["session_id", "national_cell_id"]].rename(
        columns={"national_cell_id": "session_cell_id"}
    ), on="session_id", how="left", validate="many_to_one"
)
matched_both = photo_matches["national_cell_id"].notna() & photo_matches["session_cell_id"].notna()
photo_matches["same_cell_as_session"] = pd.Series(pd.NA, index=photo_matches.index, dtype="boolean")
photo_matches.loc[matched_both, "same_cell_as_session"] = (
    photo_matches.loc[matched_both, "national_cell_id"] ==
    photo_matches.loc[matched_both, "session_cell_id"]
)

# 5. Display the linked site-level features and audit the spatial matches.
print("FIELD SITES AND HISTORICAL NATIONAL DATA")
print(site_matches[[
    "site", "linked_records", "national_cell_id", "national_record_count",
    "national_trail_density", "national_road_density", "national_tree_pct",
    "national_wetland_pct"
]].to_string(index=False))
print("\nSites matched:", site_matches["national_cell_id"].notna().sum(), "/", len(sites))
print("Photos matched:", photo_matches["national_cell_id"].notna().sum(), "/", len(observations))
print("Photos in a different cell than their session:", photo_matches["same_cell_as_session"].eq(False).sum())
print("Unique matched site cells:", site_matches["national_cell_id"].nunique())

# 6. Save private outputs. Coordinates remain in CSVs for local research.
site_matches.drop(columns="geometry").to_csv(DATA / "field_sites_grid.csv", index=False)
photo_matches.drop(columns="geometry").to_csv(DATA / "field_observations_grid.csv", index=False)
print("\nGeospatial datasets saved successfully.")
