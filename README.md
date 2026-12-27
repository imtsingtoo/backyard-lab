# The Backyard Lab

A research team of agents that plans, runs and attacks experiments. You are the PI: you pick the
question, approve the plan, and say what a result means.

| Agent | Role | Hands in |
| --- | --- | --- |
| **Isabella** | Lab manager. Turns your question into a short plan of variations, and the results into one page you can decide on. | plan, decision page |
| **Baljeet** | Statistician. Fixes the metric, splits, seeds and decision rule before anyone sees a result, says what your sample can show, and compares the runs. | evaluation, comparison notebook |
| **Ferb** | Research engineer. Builds shared, tested code, so that a new variation is a new config file and not a new copy of the code. | design, code with tests |
| **Phineas** | Experimenter. Runs one approved variation exactly as planned. Several copies work side by side. | run, run notebook |
| **Candace** | Skeptic. Tries to bust the plan before it runs and the result after, and tests her objections. | premortem, objections |
| **[Leon](https://github.com/imtsingtoo/agent-leon)** | Librarian. Recalls what you and the literature already know, and files what a round taught. | lessons, notes |
| **Perry** | A script, not an agent. Stops agents from opening private data or a locked test set, editing your checkout, and approving in your name. | |

```mermaid
flowchart TD
  You([Your question]) --> Recall[Leon recalls] --> Plan[Isabella plans]
  Plan --> Stats[Baljeet fixes the rules] & Design[Ferb designs the code] & Doubt[Candace looks for traps]
  Stats & Design & Doubt --> Revise[Isabella revises] --> Gate{You approve}
  Gate --> Build[Ferb builds and tests] --> Base[Phineas runs the baseline] --> Good{Baseline holds?}
  Good -- no --> Stop[The round stops, you hear why]
  Good -- yes --> Runs[Phineas runs each variation] --> Compare[Baljeet compares] --> Attack[Candace attacks]
  Attack --> Brief[Isabella writes one page] --> Decide{You decide}
  Decide --> File[(Leon files it)] --> You
```

## Install

```bash
claude plugin marketplace add imtsingtoo/backyard-lab
claude plugin install backyard-lab@tsing-labs
pip install "labkit @ git+https://github.com/imtsingtoo/backyard-lab#subdirectory=labkit"
```

If you use Leon, set **Leon vault** in `/plugin configure backyard-lab@tsing-labs` to the folder that
contains his `_brain`. Without a vault, he works from the literature and the lab's own notes.

## Use

Open your project's folder and run:

1. `/backyard-lab:rehearse <your question>` for a fire drill. The team plans your real question, then
   reports on made-up results with planted mistakes, so you see how it works before it costs anything.
2. `/backyard-lab:question <your question>` to set up the lab and get a reviewed plan to approve.
3. `/backyard-lab:round R1` to run it. Run it again to resume.

You hear from the team at three points: the plan, a question that changes the plan, and the decision.

**Not hands off:** agents decide how code is written and tested. The question, the metric, the
splits, the budget, opening the test set and what a result means are yours. The [full
table](plugins/backyard-lab/skills/how-we-work/SKILL.md) says who decides what.

**Your checkout stays yours:** each round runs in its own git worktree, on a branch such as `lab/R1`, while you
work on your own analyses in the same repository. Perry refuses edits by the crew in your checkout, though he cannot see what a shell command
writes.

**Every round can be repeated by hand:** `run.md` holds the exact commands for each variation.
[RUNNING.md](RUNNING.md) walks through it, from an empty folder to a merged result.

**Commit history:** each commit names the agent who did the work, as its author ("Agent Ferb (Engineer)") and at the
start of its title ("Ferb: Split by baker"). The email is yours, and you choose which one. Your own commits stay
under your name.

**Four outcomes, not two:** a rule fixed beforehand says void, kill, keep or cannot tell. Void comes
first, because a broken control looks just like a failed idea.

**Notebooks tell the story, modules do the work:** notebooks load results, show figures and explain.
Everything they import is in `src/`, with tests. [How we write
code](plugins/backyard-lab/skills/research-code/SKILL.md).

**Private data:** agents may not read a dataset until you say so. They write code against column names
and made-up data, you run it where the data lives, and only totals come back.

**Tools:** you approve [one list](plugins/backyard-lab/skills/toolbox/SKILL.md) at the start, so that no
experiment stops for an install. [What we know about them](open-source.md).

**Cost:** a full round uses at least eight agent runs. Use it for questions worth that, and plain Claude for
a quick look at your data.

## An example

[`examples/sourdough`](examples/sourdough) is a finished round on made-up data: does kitchen temperature
help predict which starters will double? Start with the [decision
page](examples/sourdough/.lab/rounds/R1/decision.md), then the
[notebook](examples/sourdough/notebooks/R1_comparison.ipynb).

![Two gains with their intervals, both right of zero](examples/sourdough/.lab/rounds/R1/gains.png)

## What each project keeps

| File in `.lab/` | Contents |
| --- | --- |
| `brief.md` | the project, the unit, the data and who may read it, where runs happen, the gain that matters |
| `guard.json` | folders that agents may not open |
| `tools.md` | the approved tools and their versions |
| `ledger.json` | plans, your approvals in your words, results copied from files, objections, decisions |
| `notebook.md` | one line for each event: who, what, which file |
| `lessons.md` | what Leon already knew and what this project taught |
| `rounds/R1/` | plan, evaluation, design, premortem, how it was run, objections, decision |

`scripts/lab.py` manages the ledger. It refuses to start a run without a recorded approval, to accept a
result with another metric, split, sample or set of seeds than the plan's, to open the test set twice, or to
close a round while a blocking objection is unanswered. It records approvals but cannot prove who gave them,
so the quotes are there for you to check.

[`labkit`](labkit) is a small Python package for what every experiment needs: saving a run so that it
can be traced, splits that cannot leak, paired comparisons and two figures.

## How the team learns

We rehearsed the team on a real research question with made-up results and three planted mistakes: units
shared between folds, a shuffled control that was never shuffled, and a number from the wrong run. All
three were found and reached the decision page. The rehearsal still showed about twenty gaps in the rules. Three that
changed the most:

| What went wrong | What we changed |
| --- | --- |
| A broken control made the decision rule say "kill" | "Void" is an outcome of its own and is tested first |
| The list of units matched in every run, but the split file leaked | `labkit` reads the split file itself and refuses one that leaks |
| The plan changed while someone was reviewing it | A file under review is frozen, and only its owner edits it |

This was one rehearsal, by the people who wrote the rules. It shows that the team can catch such mistakes, not
how often it does.

## Where the ideas come from

| Idea | Source |
| --- | --- |
| Sort settings into studied, retuned and fixed; aim at understanding first | [Deep Learning Tuning Playbook](https://developers.google.com/machine-learning/guides/deep-learning-tuning-playbook/scientific) |
| The leakage list | [Kapoor and Narayanan, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856) |
| Notebooks that run from top to bottom | [Ten simple rules for Jupyter](https://arxiv.org/abs/1810.08055) |
| Small, modular, tested research code | [Good enough practices in scientific computing](https://pmc.ncbi.nlm.nih.gov/articles/PMC5480810/) |
| Review code in small pieces | [Code review for scientists](https://pmc.ncbi.nlm.nih.gov/articles/PMC11376551/) |
| One message for each figure | [Ten simple rules for better figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295/) |
| A written guide to how the lab works | [The Turing Way](https://book.the-turing-way.org/collaboration/team-manual) |
| Numbers are loaded, not typed, because agents often quote the right number from the wrong run | [Misattributed numbers, 2026](https://arxiv.org/abs/2610.38691) |
| An agent whose job is to break the result | [Sound agentic science, 2026](https://arxiv.org/abs/2604.22080) |

## Adding a team

Create `plugins/<team>/` with a `.claude-plugin/plugin.json`, then list it in
`.claude-plugin/marketplace.json`.

## Where the names come from

The lab is named after the backyard in the television series [*Phineas and
Ferb*](https://en.wikipedia.org/wiki/Phineas_and_Ferb), where two brothers build something impossible every day.
This project is not connected to Disney.

| Agent | Why it fits |
| --- | --- |
| **Isabella** | She leads the troop that gets things organised, and asks "Whatcha doin'?" |
| **Baljeet** | He wants the maths to be right, and to be graded. |
| **Ferb** | He says little and builds everything. |
| **Phineas** | "I know what we're gonna do today." |
| **Candace** | She has spent every summer trying to bust them. |
| **Perry** | He guards the place, and nobody notices. |
| **Leon** | He was here first. [His own repository](https://github.com/imtsingtoo/agent-leon) explains the name. |

[Renaissance Fair](https://github.com/imtsingtoo/renaissance-fair) is the sister team, for building apps.

## License

[MIT](LICENSE).
