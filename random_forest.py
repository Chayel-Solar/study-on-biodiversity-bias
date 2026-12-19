# Source: Integrated geographic modeling dataset
# Spatial samples: 1,850 geographic cells
# Target: Documented biodiversity observation count
# Model: Random Forest Regression
# Validation: Five-fold spatial cross-validation
# Exports: model_metrics.csv, fold_metrics.csv, predictions.csv

# pip install scikit-learn

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold

df = pd.read_csv("data/processed/model_data.csv")

# Independent variables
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
    "Mean Baseline": common,

    "Median Baseline": common,

    "Environmental": common + environmental,

    "Accessibility": common + accessibility,

    "Combined": common + environmental + accessibility
}

# Dependent/ target variable
y = df["record_count"]

# Cross-validation
groups = df["spatial_block"]

cv = GroupKFold(n_splits=5)

splits = list(
    cv.split(df, y, groups=groups)
)


# MODEL
forest = RandomForestRegressor(
    n_estimators=300,
    min_samples_leaf=5,
    max_features=0.7,
    random_state=42,
    n_jobs=-1
)

# Eval metrics (low MAE and RMSE and high R2 are better)
def evaluate(actual, predicted):

    mae = mean_absolute_error(
        actual, predicted
    )

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    r2 = r2_score(actual, predicted)

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }

# Training loop
results = []
fold_results = []

predictions = df[
    ["cell_id", "spatial_block", "record_count"]
].copy()

for name, features in feature_sets.items():

    print("\nTraining:", name)

    X = df[features]

    if name == "Mean Baseline":
        estimator = DummyRegressor(strategy="mean")

    elif name == "Median Baseline":
        estimator = DummyRegressor(strategy="median")

    else:
        estimator = forest

    all_predictions = np.full(len(df), np.nan)

    for fold, (train_idx, test_idx) in enumerate(splits, 1):

        # Separate training and testing
        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        y_train = y.iloc[train_idx]
        y_test = y.iloc[test_idx]

        # Create individual fold models
        model = clone(estimator)

        # Train model
        model.fit(X_train, y_train)

        # Predict unseen geographic cells
        y_pred = model.predict(X_test)

        # Keep out-of-fold predictions
        all_predictions[test_idx] = y_pred

        fold_metrics = evaluate(y_test, y_pred)

        fold_results.append({
            "Model": name,
            "Fold": fold,
            **fold_metrics
        })

        print(
            f"Fold {fold}: "
            f"MAE = {fold_metrics['MAE']:.2f}"
        )

    # Evaluate predictions across all held-out cells
    metrics = evaluate(y, all_predictions)

    results.append({
        "Model": name,
        **metrics
    })

    predictions[name] = all_predictions

results_df = pd.DataFrame(results)

print("\nFINAL MODEL COMPARISON")
print(results_df.round(3))

# Save
Path("results").mkdir(exist_ok=True)

results_df.to_csv(
    "results/model_metrics.csv",
    index=False
)

pd.DataFrame(fold_results).to_csv(
    "results/fold_metrics.csv",
    index=False
)

predictions.to_csv(
    "results/predictions.csv",
    index=False
)

print("\nModel results saved successfully.")
