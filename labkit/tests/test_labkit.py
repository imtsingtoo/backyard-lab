import json
import subprocess

import matplotlib
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from labkit import figures, runs, splits, stats

matplotlib.use("Agg")


def predictions(strength, seeds=(0, 1), units=200, noise=1.0):
    label = np.arange(units) % 2
    shared = np.random.default_rng(7).normal(size=units)
    frames = []
    for seed in seeds:
        jitter = np.random.default_rng(seed).normal(scale=0.2, size=units)
        score = strength * label + noise * shared + jitter
        frames.append(pd.DataFrame({"unit": range(units), "seed": seed, "label": label, "score": score}))
    return pd.concat(frames, ignore_index=True)


def test_a_unit_on_both_sides_is_caught():
    splits.assert_disjoint(train=[1, 2], validation=[3])
    with pytest.raises(ValueError, match="1 units are in both train and test"):
        splits.assert_disjoint(train=[1, 2], validation=[3], test=[2])


def test_a_split_file_that_leaks_is_refused(tmp_path):
    pd.DataFrame({"baker": [1, 1, 2], "fold": [0, 1, 1]}).to_csv(tmp_path / "s.csv", index=False)
    with pytest.raises(ValueError, match="1 bakers are in more than one fold"):
        splits.read_split(tmp_path / "s.csv", "baker")


def test_folds_keep_units_whole():
    rows = pd.DataFrame({"unit": np.repeat(range(40), 3), "label": np.repeat(np.arange(40) % 2, 3)})
    rows["fold"] = splits.assign_folds(rows, "unit", "label", folds=4, seed=0)
    assert rows.groupby("unit")["fold"].nunique().eq(1).all()
    assert set(rows["fold"]) == {0, 1, 2, 3}


def test_auroc_agrees_with_scikit_learn_also_on_ties():
    generator = np.random.default_rng(0)
    labels, scores = generator.integers(0, 2, 300), generator.integers(0, 20, 300)
    assert stats.auroc(labels, scores) == pytest.approx(roc_auc_score(labels, scores))
    with pytest.raises(ValueError, match="at least one"):
        stats.auroc([1, 1], [0.1, 0.2])


def test_a_real_gain_is_found_and_no_gain_is_not():
    better = stats.paired_difference(predictions(0.5), predictions(1.5), "better", resamples=200)
    same = stats.paired_difference(predictions(0.5), predictions(0.5), "same", resamples=200)
    assert better.low > 0
    assert (same.low, same.value, same.high) == (0, 0, 0)


def test_only_matching_units_are_compared():
    with pytest.raises(ValueError, match="same units"):
        stats.paired_difference(predictions(1), predictions(1, units=100), "x", resamples=2)


def test_folds_on_different_scales_are_scored_apart():
    plain = predictions(1).assign(fold=lambda rows: rows["unit"] // 2 % 4)
    shifted = plain.assign(score=plain["score"] + 10 * plain["fold"])
    score = [
        stats.auroc_within_folds(*(each[c] for c in ("label", "score", "fold"))) for each in (plain, shifted)
    ]
    assert score[0] == score[1]
    assert stats.paired_difference(plain, shifted, "shift", resamples=20).value == 0


def test_a_larger_sample_detects_a_smaller_gain():
    small = stats.smallest_detectable_gain(20, 60, 0.7, 0.8, simulations=300)
    large = stats.smallest_detectable_gain(200, 600, 0.7, 0.8, simulations=300)
    assert 0 < large < small / 2


def test_a_saved_run_holds_totals_only(tmp_path):
    split = tmp_path / "validation.csv"
    pd.DataFrame({"baker": range(200), "fold": 0}).to_csv(split, index=False)
    metrics = runs.save_run(tmp_path, "R1.V0", {"lr": 1}, predictions(1), split, "baker", "abc")
    written = json.loads((tmp_path / "metrics.json").read_text())
    assert written == metrics
    assert set(metrics["by_seed"]) == {"0", "1"}
    assert (metrics["split"], metrics["n_units"]) == ("validation", 200)
    assert "score" not in json.dumps(written)
    assert len(runs.load_predictions(tmp_path)) == 400


def test_code_from_another_checkout_is_refused(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(RuntimeError, match="Install it here first"):
        runs.current_commit(runs)


def test_figures_draw_every_row():
    difference = stats.Difference("+temperature", 0.04, 0.01, 0.07)
    assert len(figures.gains([difference, difference], 0.03, "t").get_yticks()) == 2
    assert len(figures.seed_spread({"a": {"0": 0.7}, "b": {"0": 0.8}}, "t").get_yticks()) == 2
