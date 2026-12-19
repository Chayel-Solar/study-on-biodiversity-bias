# Descriptive comparison of original field observations and national grid data.
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA = Path("data/processed")
RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)

sites = pd.read_csv(DATA / "field_sites_grid.csv")
photos = pd.read_csv(DATA / "field_observations_grid.csv")

# 1. Compare individual sites. Counts are linked photos, not abundance.
site_columns = [
    "site", "linked_records", "mapped_trail_distance_m",
    "mapped_road_distance_m", "people_passing", "national_cell_id"
]
print("FIELD SITE COMPARISON")
print(sites[site_columns].to_string(index=False))

# 2. Compare unique national cells containing field sessions.
# Group by cell ID to avoid double-counting historical records for two sites.
cell_features = [
    "national_record_count", "national_trail_density", "national_road_density",
    "national_tree_pct", "national_wetland_pct"
]
site_cells = sites.dropna(subset=["national_cell_id"]).groupby("national_cell_id").agg(
    field_sites=("site", lambda x: ", ".join(x)),
    field_sessions=("session_id", "nunique"),
    site_linked_records=("linked_records", "sum"),
    **{c: (c, "first") for c in cell_features}
).reset_index()
print("\nUNIQUE SESSION CELLS (historical counts listed once)")
print(site_cells.to_string(index=False))

# 3. Count photographs by their own GPS location, not the session coordinate.
photo_cells = photos.dropna(subset=["national_cell_id"]).groupby("national_cell_id").agg(
    actual_field_records=("observation_id", "size"),
    distinct_taxon_labels=("scientific_name", "nunique"),
    **{c: (c, "first") for c in cell_features}
).reset_index()
print("\nCELLS CONTAINING ACTUAL PHOTOGRAPHS")
print(photo_cells.to_string(index=False))
print("\nUnique photo cells:", len(photo_cells))
print("Matched photos:", photo_cells["actual_field_records"].sum())

site_cells.to_csv(RESULTS / "field_session_cells.csv", index=False)
photo_cells.to_csv(RESULTS / "field_photo_cells.csv", index=False)

# 4. Visualize original site measurements.
# The three panels preserve their separate units and avoid a dual-axis plot.
plot = sites.sort_values("mapped_trail_distance_m", ascending=True)
colors = ["#2e8b57", "#527b67", "#a2ad63"]
fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
columns = ["linked_records", "mapped_trail_distance_m", "mapped_road_distance_m"]
titles = ["Linked biodiversity records", "Nearest mapped trail (m)", "Nearest mapped road (m)"]
for ax, column, title in zip(axes, columns, titles):
    bars = ax.barh(plot["site"], plot[column], color=colors)
    labels = [f"{v:,.0f}" if column == "linked_records" else f"{v:,.1f}" for v in plot[column]]
    ax.bar_label(bars, labels=labels, padding=4, fontsize=9)
    ax.set_title(title, fontsize=11)
    ax.set_xlim(0, max(1, plot[column].max() * 1.28))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)
axes[0].invert_yaxis()
fig.suptitle("Field observations and accessibility in Estonia", fontsize=15)
fig.text(0.5, 0.02, "Site-linked records, December 2026; not standardized survey counts.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.07, 1, 0.88))
fig.savefig(RESULTS / "field_accessibility.png", dpi=300, bbox_inches="tight")
print("\nSaved analysis tables and field_accessibility.png")
plt.show()
