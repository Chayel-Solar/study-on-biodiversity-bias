# Study on Biodiversity Bias

This project tests whether citizen science biodiversity records in Estonia reflect how easy places are to reach. It compares iNaturalist observation counts across 1,850 grid cells with land cover, road density, and trail density.

## Background

Citizen science platforms such as iNaturalist let volunteers upload photographs of living things. If volunteers record mostly where they can walk, the data may show access instead of biodiversity.

GBIF is the Global Biodiversity Information Facility, which shares open biodiversity data. The project uses a GBIF download of research grade iNaturalist records for Estonia from 2021 to 2025, which held 40,669 observations before cleaning.

Cleaning produces two sets. The strict set keeps 18,867 records with a coordinate uncertainty of 1,000 meters or less. The broad set keeps 34,797 records and also allows records with no stated uncertainty.

A grid cell is one square of a map laid over the country. The project divides Estonia into cells of 5 km by 5 km and keeps cells with an area of at least 5 km².

Each cell receives land cover shares from ESA WorldCover 2021, a Shannon diversity score for land cover, and road and trail density from OpenStreetMap. A random forest, which averages many decision trees, then predicts the record count for each cell.

Validation uses five-fold spatial cross-validation. Whole blocks of 50 km by 50 km are held out together, so each model is tested on areas it has not seen. Five models are compared, a mean baseline, a median baseline, an environmental model, an accessibility model, and a combined model.

The analysis found that accessibility measures carried more predictive information than the environmental measures. Trail density and road density were the most informative single predictors.

A second part of the project links original field observations from December 2026 to the same national grid.

## Install

1. Clone the repository with the command below. This downloads the scripts into a new folder.

   ```bash
   git clone https://github.com/Chayel-Solar/study-on-biodiversity-bias.git
   ```

2. Move into the project folder. All scripts use paths that start from this folder.

   ```bash
   cd study-on-biodiversity-bias
   ```

3. Create a virtual environment, which is an isolated space for the project libraries.

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment. Your terminal prompt should now begin with `(.venv)`.

   ```bash
   source .venv/bin/activate
   ```

5. Install the libraries the scripts import. The repository has no requirements file yet, so this list comes from the import statements.

   ```bash
   pip install pandas numpy matplotlib geopandas shapely pyogrio pyproj requests rasterio scikit-learn
   ```

6. Create the folders `data/raw/`, `data/processed/`, and `results/`. Git ignores the data and results folders, so they are not in the clone.

7. Save the GBIF download as `data/raw/gbif.csv`. The file is tab separated and was exported from GBIF download ID 0003634-261214114630708.

8. Download the Estonia road shapefile from Geofabrik and place `gis_osm_roads_free_1.shp` with its companion files in `data/raw/osm/`.

9. Download the ESA WorldCover 2021 version 200 tiles N57E021, N57E024, and N57E027 and place the `.tif` files in `data/raw/worldcover/`.

10. Place `sessions3.csv` and `observations16.csv` in `data/raw/field/`. This step is only needed for the field data scripts.

The Estonia boundary needs no manual step. The script `geospatial.py` downloads it from geoBoundaries and saves it as `data/raw/estonia.geojson`.

## Usage

Run every command from the project folder with the virtual environment active. The national analysis runs in this order.

```bash
python new_data.py
python geospatial.py
python geospatial_grid.py
python feature_manipulation.py
python world_cover.py
python analysis.py
python random_forest.py
python model_evaluation.py
python predictor_importance.py
python full_map.py
```

Each script reads the files written by the one before it, so keep the order. Several scripts also open Matplotlib windows, which you need to close before the script finishes.

- `read_data.py` is an optional first look at the raw GBIF file. It prints the table shape and plots observations by kingdom.
- `new_data.py` cleans the GBIF records and writes the strict and broad sets to `data/processed/`.
- `geospatial.py` turns the strict records into map points and clips them to the Estonia boundary.
- `geospatial_grid.py` builds the 5 km grid and counts records in each cell.
- `feature_manipulation.py` adds road density and trail density to each cell.
- `world_cover.py` adds land cover shares to each cell and writes `grid_features.gpkg` and `grid_features.csv`.
- `analysis.py` adds land cover diversity, computes Spearman correlations, assigns spatial blocks, and writes `model_data.csv`.
- `random_forest.py` trains the five models and writes `model_metrics.csv`, `fold_metrics.csv`, and `predictions.csv` to `results/`.
- `model_evaluation.py` compares errors for empty and non-empty cells and maps observed counts, predictions, and residuals.
- `predictor_importance.py` measures how much each predictor matters on held-out data using permutation importance.
- `full_map.py` draws a six-panel map of the grid and its features.

The field data scripts run after the national grid has been built.

```bash
python field_cleaning.py
python field_geospatial.py
python field_analysis.py
python field_map.py
```

These scripts clean the field sessions and photographs, match them to national grid cells, compare the field sites, and map the results. The comparison chart is saved as `results/field_accessibility.png`.

## Contributing

Questions and suggestions are welcome through GitHub issues. Please describe the problem or idea before sending a pull request.

## License

This repository does not include a license file yet. Until one is added, all rights remain with the author.
