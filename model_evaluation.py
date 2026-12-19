import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.colors import Normalize

metrics = pd.read_csv("results/model_metrics.csv")

predictions = pd.read_csv("results/predictions.csv")

grid = gpd.read_file(
    "data/processed/grid_features.gpkg"
)

models = [
    "Mean Baseline",
    "Median Baseline",
    "Environmental",
    "Accessibility",
    "Combined"
]

# Compare cells with 0 and >=1 records
zero = predictions["record_count"] == 0
positive = predictions["record_count"] > 0

results = []

for model in models:

    errors = abs(
        predictions["record_count"] -
        predictions[model]
    )

    results.append({
        "Model": model,
        "Zero Cell MAE": errors[zero].mean(),
        "Positive Cell MAE": errors[positive].mean()
    })

comparison = pd.DataFrame(results)

print("\nPerformance by observation group:")
print(comparison.round(3))

# Residuals
predictions["residual"] = (
    predictions["record_count"] -
    predictions["Accessibility"]
)

print(predictions["residual"].describe())

# Merge predictions and geographic cells
mapped = grid.merge(
    predictions[
        ["cell_id", "Accessibility", "residual"]
    ],
    on="cell_id",
    validate="one_to_one"
)

print("Mapped cells:", len(mapped))

# Draw observed, predicted, and residuals
mapped["log_observed"] = np.log1p(
    mapped["record_count"]
)

mapped["log_predicted"] = np.log1p(
    mapped["Accessibility"]
)

maximum = max(
    mapped["log_observed"].max(),
    mapped["log_predicted"].max()
)

norm = Normalize(vmin=0, vmax=maximum)

residual_max = mapped["residual"].abs().max()

residual_norm = Normalize(
    vmin=-residual_max,
    vmax=residual_max
)

fig, axes = plt.subplots(
    1, 3,
    figsize=(18, 7)
)

mapped.plot(
    column="log_observed",
    cmap="YlGn",
    norm=norm,
    legend=True,
    ax=axes[0]
)

mapped.plot(
    column="log_predicted",
    cmap="YlGn",
    norm=norm,
    legend=True,
    ax=axes[1]
)

mapped.plot(
    column="residual",
    cmap="RdBu_r",
    norm=residual_norm,
    legend=True,
    ax=axes[2]
)

titles = [
    "Observed (Log Scale)",
    "Predicted (Log Scale)",
    "Residuals"
]

for ax, title in zip(axes, titles):
    ax.set_title(title)
    ax.set_axis_off()

plt.tight_layout()

plt.savefig(
    "results/prediction_maps.png",
    dpi=300
)

plt.show()

# Trail density and road density emerged as the
# strongest predictors of digitally documented
# biodiversity in Estonia. To measure their
# importance, I used permutation importance,
# a technique that randomly shuffles individual
# variables to determine how much the Random Forest
# model relies on them. Shuffling trail density
# increased the model's prediction error (RMSE) by
# 3.40 observations, while shuffling road density
# increased it by 1.74. Environmental variables,
# such as tree and wetland coverage, had considerably
# less predictive importance. These findings suggest
# that where biodiversity is digitally documented may
# depend not only on environmental conditions but also
# on how easily people can access those environments.
# However, differences in model performance across
# geographic regions mean that these relationships
# should be interpreted as associations rather than
# evidence of causation.