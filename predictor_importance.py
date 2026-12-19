# Source: Integrated geographic modeling dataset
# Method: Held-out permutation feature importance
# Evaluation metric: RMSE
# Permutations: 10 repetitions per feature per fold
# Exports: permutation_importance.csv, importance_by_fold.csv

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.model_selection import GroupKFold

df = pd.read_csv("data/processed/model_data.csv")

common = ["area_km2"]

environmental = [
    "tree_pct",
    "shrub_pct",
    "grass_pct",
    "crop_pct",
    "wetland_pct",
    "water_pct",
    "landcover_diversity"
]

accessibility = [
    "road_density",
    "trail_density",
    "built_pct"
]

feature_sets = {
    "Accessibility": common + accessibility,
    "Combined": common + environmental + accessibility
}

y = df["record_count"]
groups = df["spatial_block"]

cv = GroupKFold(n_splits=5)

splits = list(
    cv.split(df, y, groups=groups)
)

importance_results = []

for name, features in feature_sets.items():

    print("\nAnalyzing:", name)

    X = df[features]

    for fold, (train_idx, test_idx) in enumerate(splits, 1):

        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        y_train = y.iloc[train_idx]
        y_test = y.iloc[test_idx]

        model = RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=5,
            max_features=0.7,
            random_state=42,
            n_jobs=-1
        )

        model.fit(X_train, y_train)

        # Calculate importance using held-out data
        importance = permutation_importance(
            model,
            X_test,
            y_test,
            n_repeats=10,
            scoring="neg_root_mean_squared_error",
            random_state=42,
            n_jobs=1
        )

        for feature, value in zip(
            features,
            importance.importances_mean
        ):

            importance_results.append({
                "Model": name,
                "Fold": fold,
                "Feature": feature,
                "Importance": value
            })

        print("Completed fold:", fold)

importance_df = pd.DataFrame(
    importance_results
)

summary = importance_df.groupby(
    ["Model", "Feature"]
)["Importance"].agg(
    ["mean", "std"]
).reset_index()

summary = summary.sort_values(
    ["Model", "mean"],
    ascending=[True, False]
)

print("\nPERMUTATION IMPORTANCE")
print(summary.round(3))

# Plot
fig, axes = plt.subplots(
    1, 2,
    figsize=(15, 7)
)

for ax, name in zip(
    axes,
    feature_sets.keys()
):

    subset = summary[
        summary["Model"] == name
    ].sort_values("mean")

    ax.barh(
        subset["Feature"],
        subset["mean"],
        xerr=subset["std"],
        capsize=3,
        color="seagreen"
    )

    ax.axvline(
        0,
        color="black",
        linewidth=0.8
    )

    ax.set_title(name)
    ax.set_xlabel(
        "Increase in RMSE after permutation"
    )

plt.suptitle("Held-Out Permutation Feature Importance")

plt.tight_layout()

plt.savefig(
    "results/feature_importance.png",
    dpi=300
)

plt.show()

# Save
summary.to_csv(
    "results/permutation_importance.csv",
    index=False
)

importance_df.to_csv(
    "results/importance_by_fold.csv",
    index=False
)


