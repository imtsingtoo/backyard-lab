---
name: reporting
description: What each agent hands in, and how to write a short report with the right figures in a Jupyter notebook or on one page. Includes templates. Use when writing any plan, run report, comparison or brief.
---

# Reporting

## What each agent hands in

| Agent | File | Length | The reader can then |
| --- | --- | --- | --- |
| Leon | `.lab/lessons.md` | 15 items | avoid what is known not to work |
| Isabella | `rounds/R1/plan.md` and `plan.json` | 700 words | approve, change or drop the round |
| Baljeet | `rounds/R1/evaluation.md` | 600 words | know what the sample can and cannot show |
| Ferb | `rounds/R1/design.md`, then code with tests | 900 words | start a variation from a config file |
| Ferb, checked by Phineas | `rounds/R1/run.md` | 1 page | repeat every variation by copying commands |
| Candace | `rounds/R1/premortem.md`, then `objections.md` | 900 words each | see how this could be wrong |
| Phineas | `notebooks/R1.V1.ipynb` and `runs/R1.V1/metrics.json` | 5 sections | repeat the run |
| Baljeet | `notebooks/R1_comparison.ipynb` | 5 sections | see which variation won, and by how much |
| Isabella | `rounds/R1/decision.md` | 500 words | decide |

The lead adds one line for each event to `.lab/notebook.md`: date, who, what, file. Never a score: a typed number goes wrong, and the
next experimenter should not see it.

## Writing

- The title is the finding, not the topic: "Temperature adds little beyond flour", not "Results of R1.V1".
- First line: the answer, with its number and interval. A reader who stops there is not misled.
- One figure for each claim. Cut any figure that no sentence refers to.
- Short sentences and plain words. Explain a term from another field once, in the same sentence.
- Say what you do not know in the same size of type as what you do.
- Tables compare, figures show shape, text explains why. Do not say the same thing twice.

## Figures

1. Choose by question:

   | Question | Figure |
   | --- | --- |
   | Did it help, and by how much? | gains with intervals: `labkit.figures.gains` |
   | Is it luck? | one dot for each seed: `labkit.figures.seed_spread` |
   | Did it train properly? | training and validation loss on one axis |
   | Can the probabilities be believed? | calibration curve with counts |
   | Where does it fail? | error by subgroup, with the size of each group |
   | How does it work? | a diagram with at most seven boxes |

2. The title says what to see. The caption says what a dot and a line are, the number of units, and
   what the interval covers.
3. Show the points or the interval, not a bar with a mean. Show zero or chance as a line.
4. One axis for each measure, never two scales in one figure. Same colour for the same thing in every figure.
   Never colour alone: label it too.
5. Look at the finished image, at the size it will be read.

## Run report (Phineas)

    # <run id>: <what happened, in one sentence>
    1. What changed    the one change, a link to the config, what I expected
    2. Did it run properly    curves, overfit check, shuffled labels, seeds finished
    3. Result    the metric for each seed, loaded from metrics.json. No comparison
    4. What went wrong or looked odd    the worst errors, every deviation from the plan
    5. How to repeat it    command, commit, environment, time and hardware

## How it was run (Ferb writes it, each Phineas follows it and corrects it)

    # How <round> was run
    1. Set up     commands for the environment and the data, from an empty folder
    2. Run        a table: run, what differs in its config, the exact command. Then how to run all of them
    3. Compare    the command that makes the comparison
    4. Where and when    commit, machine, time, order, and every difference from the plan

Only commands that somebody really ran. If a round was only rehearsed, say at the top that nothing was run.

## Comparison (Baljeet)

    # <answer to the question, with its interval>
    1. Can these runs be compared?    units, seeds, split, commit
    2. Did it help?    figure of gains, table of every planned run
    3. Is it luck?    figure of seeds
    4. What the rule says    void, kill, keep or cannot tell, and which effects are still possible
    5. Exploratory    anything that was not in the plan

A finished example of the comparison is in the repository, in `examples/sourdough/notebooks/`.
