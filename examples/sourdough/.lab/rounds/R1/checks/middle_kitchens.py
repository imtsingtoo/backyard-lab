"""Does the gain survive without the coldest and hottest tenth of the kitchens? Run from the project root."""

import pandas as pd

from labkit.runs import load_predictions
from labkit.stats import paired_difference

temperature = pd.read_csv("data/starters.csv").groupby("starter")["temperature"].mean()
middle = temperature[temperature.between(temperature.quantile(0.1), temperature.quantile(0.9))].index
runs = {name: load_predictions(f"runs/R1.{name}").query("unit in @middle") for name in ("V0", "V1", "V2")}

print(f"{len(middle)} starters")
for name in ("V0", "V2"):
    print(paired_difference(runs[name], runs["V1"], f"V1 - {name}"))
