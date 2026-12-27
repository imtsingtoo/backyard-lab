import json
from pathlib import Path

import numpy as np
import pytest

from labkit.splits import assign_folds
from sourdough.data import make_starters
from sourdough.features import model_inputs
from sourdough.training import cross_validate

CONFIGS = Path(__file__).parent.parent / "configs"


def config(name):
    return json.loads((CONFIGS / f"{name}.json").read_text())


@pytest.fixture
def rows():
    made_up = make_starters(starters=60, days=2, generator=np.random.default_rng(0))
    made_up["fold"] = assign_folds(made_up, "starter", "doubles", folds=3, seed=0)
    return made_up


@pytest.mark.parametrize("name", ["R1.V0", "R1.V1", "R1.V2"])
def test_every_variation_runs_from_start_to_end(rows, name):
    predictions = cross_validate(rows, {**config(name), "trees": 5, "seeds": [1]})
    assert len(predictions) == 60
    assert predictions["score"].between(0, 1).all()


def test_the_control_changes_the_temperature_and_nothing_else(rows):
    real = model_inputs(rows, config("R1.V1"), np.random.default_rng(1))
    shuffled = model_inputs(rows, config("R1.V2"), np.random.default_rng(1))
    assert (real["temperature"] != shuffled["temperature"]).mean() > 0.9
    assert sorted(real["temperature"]) == sorted(shuffled["temperature"])
    assert real.drop(columns="temperature").equals(shuffled.drop(columns="temperature"))


def test_the_baseline_never_sees_the_temperature(rows):
    assert "temperature" not in model_inputs(rows, config("R1.V0"), np.random.default_rng(1))
