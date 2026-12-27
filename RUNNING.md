# Running experiments

Every experiment, which the lab calls a round, gets its own git worktree: a second folder of the same
repository, on its own branch. You keep working in your checkout, on your own analyses, while the crew
works in its folder.

```mermaid
flowchart LR
  subgraph yours [bakery: your checkout]
    You[your code and notebooks]
    Lab[(.lab: plans, ledger, guard)]
  end
  subgraph one [bakery-worktrees/R1, branch lab/R1]
    V0[R1.V0] & V1[R1.V1] & V2[R1.V2]
  end
  subgraph two [bakery-worktrees/R2, branch lab/R2]
    W[R2.V0, R2.V1]
  end
  Lab --- one & two
  one & two -- you merge what you keep --> You
```

| | Where | Why |
| --- | --- | --- |
| **A round** | its own worktree, branch and environment | two experiments, or an experiment and you, cannot break each other |
| **The variations of a round** | the same worktree, one config each | they have to run on the same commit to be compared |
| **Plans, ledger, guard** | the one `.lab/` in your checkout | every worktree sees the same approvals and results |
| **Your own experiments** | your checkout, or a worktree and branch of your own | the crew only uses branches that start with `lab/` |

## With the crew

1. `/backyard-lab:question <your question>`, then approve the plan.
2. `/backyard-lab:round R1`. It makes the worktree, runs everything below, and writes the exact commands to
   `.lab/rounds/R1/run.md`, so that you can repeat any run by hand.
3. To run two rounds at once, open a second terminal in your checkout and run `/backyard-lab:round R2`.

## By hand

This is what the crew does, on the made-up [sourdough example](examples/sourdough). It needs `git` and
[`uv`](https://docs.astral.sh/uv/), and takes about five minutes.

### 1. Set up a project

```bash
git clone https://github.com/imtsingtoo/backyard-lab
cp -r backyard-lab/examples/sourdough bakery
export KIT="$PWD/backyard-lab"
lab() { python3 "$KIT/plugins/backyard-lab/scripts/lab.py" "$@"; }

cd bakery
rm -r runs .lab/ledger.json                 # the finished results, so that you make your own
printf 'runs/\n.venv/\n__pycache__/\n*.egg-info/\n*.html\n' > .gitignore
git init -b main && git add . && git commit -m "Start the bakery"
```

### 2. Approve a plan

```bash
lab init sourdough
lab propose .lab/rounds/R1/plan.json
lab approve R1 --quote "Go"                 # your words: nothing starts without them
```

### 3. Open the round's worktree

```bash
cd "$(lab worktree R1)"                     # ../bakery-worktrees/R1, on branch lab/R1
uv venv && source .venv/bin/activate
uv pip install -e "$KIT/labkit" -e ".[dev]"
pytest                                      # the smoke test, on made-up data
```

**Each worktree needs its own environment.** With a shared one, `import sourdough` loads the code of whichever
folder was installed last, and the run reports the wrong commit. `labkit` refuses to save such a run.

### 4. Run one variation

```bash
lab start R1.V0
python -m sourdough.run configs/R1.V0.json
lab record R1.V0 --metrics runs/R1.V0/metrics.json
```

A variation is a config file and nothing else. `diff configs/R1.V0.json configs/R1.V1.json` shows the whole experiment.

### 5. Run the others

One after the other:

```bash
lab start R1.V1; lab start R1.V2
python -m sourdough.run configs/R1.V1.json configs/R1.V2.json
```

Or side by side, which is safe because each one writes only to its own `runs/<run>/`:

```bash
for run in R1.V1 R1.V2; do python -m sourdough.run configs/$run.json & done; wait
```

Then record them:

```bash
for run in R1.V1 R1.V2; do lab record $run --metrics runs/$run/metrics.json; done
lab status
```

### 6. Compare them

```bash
jupyter nbconvert --execute --inplace notebooks/R1_comparison.ipynb
jupyter nbconvert --to html notebooks/R1_comparison.ipynb
```

Open the HTML file, or `jupyter lab` to work in the notebook. You should see 0.588, 0.703 and 0.599.

### 7. Decide and clean up

```bash
git add notebooks/R1_comparison.ipynb && git commit -m "Compare the variations of R1"
lab decide R1 keep --quote "Keep it"
deactivate; cd ../../bakery
lab close R1                                # saves runs/, removes the worktree
git merge lab/R1                            # only if you want its code and notebook
```

`lab close` refuses while something in the worktree is not committed, and never overwrites a run. Other files that
git ignores, such as the HTML copy, go with the worktree. The branch
stays until you delete it.

## In your own project

- **Data** that git ignores is not copied into a worktree. Give its full path in the config, or link it:
  `ln -s /path/to/data data`. List the path, and the link if you use one, in `.lab/guard.json` if agents must not open it.
- **On a cluster**, make the worktree and its environment there too. Submit from inside the worktree, one job for each
  variation, and bring back `runs/<run>/metrics.json`.
- **Commit before you run.** The ledger refuses a result from code that was not committed.
- **See every worktree** with `git worktree list`.
