# How R1 was run

Run these from the project's folder in the round's worktree. [RUNNING.md](../../../../../RUNNING.md) explains each step.

## Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -e ../../labkit -e ".[dev]"
python -m sourdough.prepare     # once: made data/ and splits/. Repeating it gives the same files
pytest
```

## Run

| Run | What differs from V0 | Command |
| --- | --- | --- |
| R1.V0 | nothing | `python -m sourdough.run configs/R1.V0.json` |
| R1.V1 | `features` has `temperature` | `python -m sourdough.run configs/R1.V1.json` |
| R1.V2 | the same, and `shuffle` is `temperature` | `python -m sourdough.run configs/R1.V2.json` |

All three side by side:

```bash
for run in R1.V0 R1.V1 R1.V2; do python -m sourdough.run configs/$run.json & done; wait
```

Each writes `config.json`, `metrics.json` and `predictions.csv` to `runs/<run>/`, and trains 15 models: 5 folds for
each of seeds 1, 2 and 3.

## Compare

```bash
jupyter nbconvert --execute --inplace notebooks/R1_comparison.ipynb
```

## Where and when

| | |
| --- | --- |
| Commit | `71aa5ca3b4e1`, in every `metrics.json` |
| Machine | a Linux container, no GPU, a few seconds for each run |
| Order | side by side |
| Different from the plan | nothing |
| Repeated | yes: a fresh worktree and environment gave the same predictions, to the last digit |

These runs were made in the main checkout, before the lab had its rule about worktrees. The repeat used one.
