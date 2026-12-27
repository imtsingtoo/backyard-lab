"""Run one variation: python -m sourdough.run configs/R1.V1.json"""

import argparse
import json
from pathlib import Path

import pandas as pd

from labkit.runs import current_commit, save_run
from labkit.splits import read_split
from sourdough.training import cross_validate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    config_file = parser.parse_args().config
    config = json.loads(config_file.read_text())
    split_file = Path(config["split"])

    rows = pd.read_csv(config["data"]).merge(read_split(split_file, "starter"), on="starter")
    run = config_file.stem
    metrics = save_run(
        Path("runs") / run, run, config, cross_validate(rows, config), split_file, "starter", current_commit()
    )
    print(f"{run}: {metrics['metric']} {metrics['value']:.3f} on {metrics['n_units']} starters")


if __name__ == "__main__":
    main()
