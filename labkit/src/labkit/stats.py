"""Compare variations on the same units, and ask beforehand what the sample can detect."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata


@dataclass(frozen=True)
class Difference:
    """A variation minus the baseline, with a 95% interval over units."""

    name: str
    value: float
    low: float
    high: float


def auroc(labels, scores) -> float:
    """The chance that a positive unit ranks above a negative one, with ties counted as half."""
    positive = np.asarray(labels) == 1
    positives, negatives = int(positive.sum()), int((~positive).sum())
    if not positives or not negatives:
        raise ValueError("AUROC needs at least one positive and one negative unit")
    ranks = rankdata(scores)[positive].sum()
    return float((ranks - positives * (positives + 1) / 2) / (positives * negatives))


def with_folds(predictions: pd.DataFrame) -> pd.DataFrame:
    """Predictions without a fold column all come from one model for each seed."""
    return predictions if "fold" in predictions else predictions.assign(fold=0)


def auroc_within_folds(labels, scores, folds) -> float:
    """The mean AUROC over folds. Each fold is another model, so their scores share no scale."""
    folds = np.asarray(folds)
    return float(np.mean([auroc(labels[folds == fold], scores[folds == fold]) for fold in np.unique(folds)]))


def _score_table(predictions: pd.DataFrame) -> pd.DataFrame:
    return predictions.pivot(index="unit", columns="seed", values="score").sort_index()


def _units(predictions: pd.DataFrame) -> pd.DataFrame:
    units = with_folds(predictions)[["unit", "label", "fold"]].drop_duplicates()
    if units["unit"].duplicated().any():
        raise ValueError("a unit has two labels or two folds")
    return units.set_index("unit").sort_index()


def paired_difference(
    baseline: pd.DataFrame, variation: pd.DataFrame, name: str, resamples: int = 2000, seed: int = 0
) -> Difference:
    """Bootstrap whole units, giving both variations the same resample, averaged over seeds.

    Resampling keeps the number of positives and negatives in every fold.

    The interval covers who happened to be in the sample. It does not cover a new split or a
    new cohort, and seeds are averaged, so show their spread separately.
    """
    first, second = _score_table(baseline), _score_table(variation)
    if not first.index.equals(second.index) or not first.columns.equals(second.columns):
        raise ValueError("both variations need the same units and seeds")
    if first.isna().any(axis=None) or second.isna().any(axis=None):
        raise ValueError("every unit needs a score from every seed")
    units = _units(baseline)
    if not units.equals(_units(variation)):
        raise ValueError("labels or folds differ between the two variations")
    labels, folds = units["label"].to_numpy(), units["fold"].to_numpy()

    def gain(rows):
        def score(table, column):
            return auroc_within_folds(labels[rows], table[column].to_numpy()[rows], folds[rows])

        return np.mean([score(second, seed) - score(first, seed) for seed in first.columns])

    generator = np.random.default_rng(seed)
    strata = [rows for rows in units.reset_index().groupby(["fold", "label"]).indices.values()]
    gains = [
        gain(np.concatenate([generator.choice(group, size=len(group)) for group in strata]))
        for _ in range(resamples)
    ]
    low, high = np.quantile(gains, [0.025, 0.975])
    return Difference(name, float(gain(np.arange(len(labels)))), float(low), float(high))


def smallest_detectable_gain(
    positives: int,
    negatives: int,
    baseline_auroc: float,
    correlation: float,
    power: float = 0.8,
    simulations: int = 2000,
    seed: int = 0,
) -> float:
    """The AUROC gain a paired comparison would find, at a two-sided 5% level.

    Assumes normally distributed scores. `correlation` says how alike the two variations rank
    the units: 0.5 is modest, 0.9 is typical of small changes to one model. Try several.
    """
    generator = np.random.default_rng(seed)
    shift = np.sqrt(2) * norm.ppf(baseline_auroc)
    covariance = [[1, correlation], [correlation, 1]]

    def simulated_aurocs():
        negative = generator.multivariate_normal([0, 0], covariance, negatives)
        positive = generator.multivariate_normal([shift, shift], covariance, positives)
        ranks = rankdata(np.vstack([positive, negative]), axis=0)[:positives].sum(axis=0)
        return (ranks - positives * (positives + 1) / 2) / (positives * negatives)

    differences = np.array([np.subtract(*simulated_aurocs()) for _ in range(simulations)])
    return float((norm.ppf(0.975) + norm.ppf(power)) * differences.std())
