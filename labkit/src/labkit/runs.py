"""Save a run so that every number in a report can be traced to what produced it."""

import hashlib
import json
import subprocess
from pathlib import Path
from types import ModuleType

import pandas as pd

from labkit.splits import read_split
from labkit.stats import auroc_within_folds, with_folds

PREDICTIONS = ["unit", "seed", "fold", "label", "score"]


def digest(content) -> str:
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def _git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], capture_output=True, text=True, check=True).stdout.strip()


def current_commit(package: ModuleType) -> str:
    """The commit that the package's code is at, marked when files were changed since.

    An environment shared by two worktrees imports the code of one of them in both. The run
    would then record this worktree's commit for the other one's code, so that is refused.
    """
    worktree = Path(_git("rev-parse", "--show-toplevel")).resolve()
    code = Path(package.__file__).resolve().parent
    if not code.is_relative_to(worktree):
        raise RuntimeError(f"{package.__name__} is from {code}, not {worktree}. Install it here first")
    return _git("describe", "--always", "--dirty", "--abbrev=12", "--exclude=*")


def save_run(
    folder: Path, run: str, config: dict, predictions: pd.DataFrame, split_file: Path, unit: str, commit: str
) -> dict:
    """Write the config, the predictions and the metrics, and return the metrics."""
    read_split(split_file, unit)
    predictions = with_folds(predictions)[PREDICTIONS].sort_values(["seed", "unit"])
    by_seed = {
        str(seed): auroc_within_folds(group["label"], group["score"], group["fold"])
        for seed, group in predictions.groupby("seed")
    }
    units = sorted(predictions["unit"].astype(str).unique())
    metrics = {
        "run": run,
        "split": Path(split_file).stem,
        "metric": "auroc",
        "unit": unit,
        "value": sum(by_seed.values()) / len(by_seed),
        "by_seed": by_seed,
        "n_units": len(units),
        "units_sha256": digest(units),
        "split_sha256": hashlib.sha256(Path(split_file).read_bytes()).hexdigest(),
        "commit": commit,
        "config_sha256": digest(config),
    }
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "config.json").write_text(json.dumps(config, indent=2) + "\n")
    (folder / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    predictions.to_csv(folder / "predictions.csv", index=False)
    return metrics


def load_predictions(folder: Path) -> pd.DataFrame:
    return pd.read_csv(Path(folder) / "predictions.csv")


def load_metrics(folder: Path) -> dict:
    return json.loads((Path(folder) / "metrics.json").read_text())
