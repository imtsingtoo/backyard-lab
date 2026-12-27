"""Split by the unit that must not leak, such as a person, never by row."""

from collections.abc import Iterable
from itertools import combinations
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


def assert_disjoint(**splits: Iterable) -> None:
    """Raise if any unit appears in more than one of the named splits."""
    for (first, ones), (second, others) in combinations(splits.items(), 2):
        shared = set(ones) & set(others)
        if shared:
            raise ValueError(f"{len(shared)} units are in both {first} and {second}")


def assign_folds(rows: pd.DataFrame, unit: str, label: str, folds: int, seed: int) -> pd.Series:
    """Give every row a fold, keeping each unit whole and the labels balanced."""
    splitter = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    fold = pd.Series(-1, index=rows.index, name="fold")
    for number, (_, held_out) in enumerate(splitter.split(rows, rows[label], rows[unit])):
        fold.iloc[held_out] = number
    return fold


def read_split(path: Path, unit: str) -> pd.DataFrame:
    """Read a split file, one line for each row with its fold, and refuse one that leaks.

    Predictions hold one fold for each unit, so a leak shows here and nowhere later.
    """
    rows = pd.read_csv(path)
    leaking = int((rows.groupby(unit)["fold"].nunique() > 1).sum())
    if leaking:
        raise ValueError(f"{leaking} {unit}s are in more than one fold of {path}")
    return rows
