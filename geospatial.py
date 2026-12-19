# Source: geoBoundaries — Estonia ADM0 National Boundary
# Source: Cleaned GBIF biodiversity observations
# Geographic CRS: WGS84 (EPSG:4326)
# Projected CRS: L-EST97 (EPSG:3301)
# Exports: observations.gpkg, estonia.gpkg

# pip install geopandas shapely pyogrio pyproj requests

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import requests
from pathlib import Path

# Load only the strict data
df = pd.read_csv("data/processed/gbif_strict.csv")

# Make points
geometry = gpd.points_from_xy(
    df["decimalLongitude"],
    df["decimalLatitude"]
)

# Make GeoDF
gdf = gpd.GeoDataFrame(
    df,
    geometry=geometry,
    crs="EPSG:4326"
)

print(gdf.geometry.head())
print(gdf.crs)

boundary_path = Path("data/raw/estonia.geojson")

# Keeps API access times down to 1
if not boundary_path.exists():

    api_url = (
        "https://www.geoboundaries.org/"
        "api/current/gbOpen/EST/ADM0/"
    )

    response = requests.get(api_url, timeout=60)
    response.raise_for_status()

    metadata = response.json()

    download_url = metadata["gjDownloadURL"]

    boundary = requests.get(download_url, timeout=120)
    boundary.raise_for_status()

    boundary_path.write_bytes(boundary.content)

    Path("data/raw/boundary_metadata.json").write_text(
        response.text
    )

estonia = gpd.read_file(boundary_path)

print(estonia.head())

# Convert datasets to Estonia's coordinate system
gdf = gdf.to_crs(epsg=3301)
estonia = estonia.to_crs(epsg=3301)

# Specify geometry
country_geometry = estonia.geometry.union_all()

inside = gdf.intersects(country_geometry)

print("Inside Estonia:", inside.sum())
print("Outside boundary:", (~inside).sum())

gdf_inside = gdf[inside].copy()
fig, ax = plt.subplots(figsize=(12, 8))

# Map plot
estonia.plot(
    ax=ax,
    color="#F8C8DC",
    edgecolor="pink"
)

# Plot observations
gdf_inside.plot(
    ax=ax,
    color="seagreen",
    markersize=2,
    alpha=0.4
)

plt.title("Biodiversity in Estonia, 2021–2025")

ax.set_axis_off()

plt.tight_layout()
plt.show()

# Save observations and map
gdf_inside.to_file(
    "data/processed/observations.gpkg",
    driver="GPKG"
)

estonia.to_file(
    "data/processed/estonia.gpkg",
    driver="GPKG"
)