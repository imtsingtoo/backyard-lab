"""Write the made-up data and the split, once: python -m sourdough.prepare"""

from pathlib import Path

import numpy as np
from labkit.splits import assign_folds

from sourdough.data import make_starters


def main() -> None:
    rows = make_starters(starters=400, days=4, generator=np.random.default_rng(3))
    rows["fold"] = assign_folds(rows, "starter", "doubles", folds=5, seed=0)
    for folder in ("data", "splits"):
        Path(folder).mkdir(exist_ok=True)
    rows.drop(columns="fold").round(2).to_csv("data/starters.csv", index=False)
    rows[["starter", "fold"]].drop_duplicates().to_csv("splits/cv5-starter-v1.csv", index=False)


if __name__ == "__main__":
    main()
