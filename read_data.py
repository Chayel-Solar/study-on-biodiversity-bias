# GBIF — iNaturalist Research-grade Observations
# Geographic coverage: Estonia
# Temporal coverage: 2021–2025
# GBIF download ID: 0003634-261214114630708
# Original dataset: 40,669 observations

# pip install pandas matplotlib

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/raw/gbif.csv", sep="\t")

print(df.shape)
print(df.columns.tolist())

# CITATION: GBIF.org (16 December 2026) GBIF Occurrence Download https://doi.org/10.15468/dl.xaftkj
df["kingdom"].value_counts().plot(
    kind="bar",
    color="seagreen"
)

plt.title("Documented Biodiversity by Kingdom")
plt.xlabel("Kingdom")
plt.ylabel("Number of Observations")
plt.tight_layout()
plt.show()