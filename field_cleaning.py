from pathlib import Path
import pandas as pd

raw = Path("data/raw/field")
out = Path("data/processed")
out.mkdir(parents=True, exist_ok=True)

# Load data
sessions = pd.read_csv(raw / "sessions3.csv")
observations = pd.read_csv(raw / "observations16.csv")

# Remove manual temperature
sessions = sessions.drop(columns=["temperature_c"], errors="ignore")

# Preserve original session timing
sessions = sessions.rename(columns={
    "start_time": "recorded_start_time",
    "duration_min": "recorded_duration_min"
})

# Remove unlinked observations
linked = observations.merge(
    sessions[["session_id", "site"]],
    on="session_id",
    how="inner",
    validate="many_to_one"
)

# Convert observation timestamps to Estonia local time
linked["observed_at"] = pd.to_datetime(
    linked["observed_at"], utc=True
).dt.tz_convert("Europe/Tallinn")

# Summarize all linked biodiversity records
counts = linked.groupby("session_id").agg(
    linked_records=("observation_id", "size"),
    distinct_taxon_labels=("scientific_name", "nunique"),
    first_observation=("observed_at", "min"),
    last_observation=("observed_at", "max")
).reset_index()

# Merge with field session measurements
summary = sessions.merge(counts, on="session_id", how="left")

# Calculate first-to-last observation window
summary["photo_window_min"] = (
    (summary["last_observation"] - summary["first_observation"])
    .dt.total_seconds() / 60
).round(2)

# Audit modeled weather timing
weather_hour = pd.to_datetime(
    summary["weather_hour_utc"], utc=True, errors="coerce"
)

summary["weather_hour_matches_photo_window"] = weather_hour.between(
    summary["first_observation"].dt.tz_convert("UTC").dt.floor("h"),
    summary["last_observation"].dt.tz_convert("UTC").dt.floor("h")
)

# Display results
print("Field sessions:", len(sessions))
print("Retained observations:", len(linked))
print("Removed observations:", len(observations) - len(linked))

print(summary[[
    "site",
    "linked_records",
    "photo_window_min",
    "mapped_trail_distance_m",
    "mapped_road_distance_m",
    "people_passing",
    "modeled_temperature_c"
]].to_string(index=False))

# Export processed datasets
summary.to_csv(out / "field_site_summary.csv", index=False)
linked.to_csv(out / "field_observations_checked.csv", index=False)

print("\nField datasets saved successfully.")
