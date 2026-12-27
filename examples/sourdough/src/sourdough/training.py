"""Train on some folds, score the rest, and average the days of each starter."""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from sourdough.features import model_inputs


def cross_validate(rows: pd.DataFrame, config: dict) -> pd.DataFrame:
    return pd.concat([_one_seed(rows, config, seed) for seed in config["seeds"]], ignore_index=True)


def _one_seed(rows: pd.DataFrame, config: dict, seed: int) -> pd.DataFrame:
    inputs = model_inputs(rows, config, np.random.default_rng(seed))
    scores = pd.Series(np.nan, index=rows.index)
    for fold in sorted(rows["fold"].unique()):
        held_out = rows["fold"] == fold
        model = RandomForestClassifier(config["trees"], min_samples_leaf=config["leaf"], random_state=seed)
        model.fit(inputs[~held_out], rows.loc[~held_out, "doubles"])
        scores[held_out] = model.predict_proba(inputs[held_out])[:, 1]
    by_starter = rows.assign(score=scores).groupby("starter", as_index=False)
    predictions = by_starter.agg(fold=("fold", "first"), label=("doubles", "first"), score=("score", "mean"))
    return predictions.rename(columns={"starter": "unit"}).assign(seed=seed)
