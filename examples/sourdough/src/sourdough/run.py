"""Run one variation, or several in turn: python -m sourdough.run configs/R1.V0.json configs/R1.V1.json"""

import argparse
import json
from pathlib import Path

import pandas as pd

import sourdough
from labkit.runs import current_commit, save_run
from labkit.splits import read_split
from sourdough.training import cross_validate


def run_variation(config_file: Path, commit: str) -> dict:
    config = json.loads(config_file.read_text())
    split_file = Path(config["split"])
    rows = pd.read_csv(config["data"]).merge(read_split(split_file, "starter"), on="starter")
    run = config_file.stem
    predictions = cross_validate(rows, config)
    return save_run(Path("runs") / run, run, config, predictions, split_file, "starter", commit)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configs", type=Path, nargs="+")
    configs = parser.parse_args().configs
    commit = current_commit(sourdough)
    for config_file in configs:
        metrics = run_variation(config_file, commit)
        print(f"{metrics['run']}: AUROC {metrics['value']:.3f} on {metrics['n_units']} starters")


if __name__ == "__main__":
    main()
