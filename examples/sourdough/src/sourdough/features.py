"""Turn a config into the inputs that the model sees."""

import numpy as np
import pandas as pd


def model_inputs(rows: pd.DataFrame, config: dict, generator: np.random.Generator) -> pd.DataFrame:
    inputs = rows[config["features"]].copy()
    if config["shuffle"]:
        inputs[config["shuffle"]] = _swap_between_starters(rows, config["shuffle"], generator)
    return inputs


def _swap_between_starters(rows: pd.DataFrame, column: str, generator: np.random.Generator) -> np.ndarray:
    """Give each starter the readings of another one, so that values stay real but say nothing."""
    readings = rows.groupby("starter")[column].apply(list)
    donors = readings.iloc[generator.permutation(len(readings))].set_axis(readings.index)
    day = rows.groupby("starter").cumcount()
    return np.array([donors[starter][number] for starter, number in zip(rows["starter"], day, strict=True)])
