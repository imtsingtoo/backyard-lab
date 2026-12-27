---
name: toolbox
description: The tools each role needs, to be approved and installed once so that no experiment stops for an install. Use when setting up a lab, before the first round, or when an agent asks for a tool that is not on the list.
---

# Toolbox

Everything is agreed once and written to `.lab/tools.md` with its version. An agent that needs
something else asks through the lead, with what it is for and what it would replace.

## Every lab

| Tool | For | Who |
| --- | --- | --- |
| `uv` | environments and a lock file | Ferb, Phineas |
| `git` 2.31 or later | a worktree for each round | lead, Ferb |
| `labkit` | runs, splits, paired statistics, figures | Baljeet, Phineas |
| `numpy` `pandas` `scipy` `scikit-learn` `matplotlib` | the basis | all |
| `jupyterlab` `ipykernel` | notebooks | PI, Phineas, Baljeet |
| `nbconvert` | run a notebook from top to bottom, make the HTML copy | Phineas, Baljeet |
| `jupytext` | a notebook as a script, so that changes can be read | Ferb, Candace |
| `nbstripout` | no outputs in git | Ferb |
| `ruff` `pytest` `pre-commit` | format, check, test, before each commit | Ferb |

## Add when the project needs it

| Tool | When |
| --- | --- |
| `statsmodels` | the question needs a regression or a mixed model |
| `papermill` | one notebook has to run for many settings |
| `pandera` | tables arrive from outside and have to be checked |
| `mlflow`, run locally | more runs than fit in the ledger's table |
| `dvc` | data versions change and are too large for git |
| `torch` `captum` | neural networks, and explaining one |
| `h5py` | large arrays that do not fit in memory |

## Not without the PI's yes

Anything that sends data out by default, such as a hosted experiment tracker, a hosted notebook or
an online converter. For private data the answer is no.

`mlflow` and `dvc` report anonymous usage unless told not to. Set `MLFLOW_DISABLE_TELEMETRY=true` and run
`dvc config core.analytics false` when setting them up.

## Access

| | Can read | Can write | Network |
| --- | --- | --- | --- |
| Isabella | `.lab/`, reports | `.lab/rounds/` | no need |
| Baljeet | `.lab/`, run files | evaluation, comparison notebook | no need |
| Ferb | code | `src/`, `configs/`, `tests/`, design | package index |
| Phineas | code, allowed data | `runs/`, his notebook | where the job runs |
| Candace | everything the lab may read | her own two files, `checks/` in the round | papers |
| Leon | the vault, `.lab/` | the vault, `.lab/lessons.md` | papers |

## Setting up

1. Make the environment from a lock file: `uv init`, `uv add ...`, `uv sync`.
2. If the work runs on a cluster, make it there too and write down the module names, the queue and the
   time limits in `.lab/brief.md`.
3. Run the smoke test in both places. The lab is ready when it passes.
