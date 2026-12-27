---
name: research-code
description: How to write research code that is modular, tested and reusable, and how to keep notebooks thin. Use when writing, moving or reviewing code for an experiment.
---

# Research code

The repository's own conventions win over this file where they differ.

## Layout

    src/<package>/      everything that is imported: data, features, model, training
    configs/            one file for each variation. The difference between two files is the experiment
    notebooks/          the story: loads results, shows figures, explains. No training, no logic
    tests/              unit tests, and a smoke test of the whole pipeline on made-up data
    runs/               written by code, never by hand, and not in git
    .lab/               plans, ledger, notebook

Install the package with `pip install -e .`. Never change `sys.path`: two files with the same name
then decide by luck which one is used. Install it once in every worktree, each with its own environment: a
shared one loads the code of whichever worktree was installed last.

## Modular, but not too early

- One module, one job. `data` knows files, `model` knows tensors, `training` knows neither a path nor
  a person.
- Keep decisions apart from effects. A function gets its inputs and returns its output. Files,
  clocks and random numbers come in from outside: pass a generator, not a global seed.
- A choice that an experiment varies is a config value with a name, never an edit, a comment or a
  copied file.
- Write it plainly the first time, notice it the second, and make it a shared function the third. If
  another project needs it, move it to `labkit` with its tests.
- A throwaway look at the data may be messy. Before its number goes into a report, the code
  behind it moves to `src/` and gets a test.

## Notebooks

1. Restart and run all works, from top to bottom, before anyone else sees it.
2. One idea for each cell. A cell with more than about 15 lines, or a `def` that is used twice,
   belongs in `src/`.
3. The first code cell holds the imports and the run ids. Nothing further down is typed in.
4. Text above each figure says what to look for. Text below says what it shows.
5. Clear outputs before committing, with `nbstripout`. Send readers the HTML copy.
   If a notebook touches private data, its outputs are private too.
6. Pair it with a script through `jupytext`, so that changes can be reviewed.

## Tests worth having

- **Smoke**: the pipeline runs on made-up data in under a minute.
- **Splits**: no unit on both sides.
- **Shapes and order**: scores stay with the right unit after shuffling and batching.
- **The control**: changing the config really changes what the model sees. Remove the feature and
  assert that the input is different.
- **Known answers**: the metric on five rows worked out by hand.

## Style

Names say what a thing is for. Type hints on public functions. `ruff` formats and checks. Comments
only for what the code cannot say: why, a paper, a workaround. No commented-out code: git remembers.

## Review

About [200 lines at a time](https://pmc.ncbi.nlm.nih.gov/articles/PMC11376551/), running it first. Ask
in this order: does it do what the plan says, could it make a wrong number look right, would a test
notice, can the next person change it. Taste comes last and is optional.

## Commits

The author is the agent who did the work, and the subject starts with its name, so that the history shows who
did what. The email is the owner's, so that GitHub counts it as theirs:

    git commit --author="Agent Ferb (Engineer) <$EMAIL>" -m "Ferb: Split by baker"

| Agent | Author |
| --- | --- |
| Isabella | Agent Isabella (Lab manager) |
| Baljeet | Agent Baljeet (Statistician) |
| Ferb | Agent Ferb (Engineer) |
| Phineas | Agent Phineas (Experimenter) |
| Candace | Agent Candace (Skeptic) |
| Leon | Agent Leon (Librarian) |

- `$EMAIL` is the address in `.lab/brief.md`. Ask the PI once which one to use, because the one that git is set to
  may belong to a workplace or university. Never change git's settings.
- What the PI wrote is committed by the PI, under their own name. Never put an agent's name on it, or theirs on an
  agent's work.
- Each agent commits its own work, only in the round's worktree, before the next agent builds on it.

One agent's work for each commit. No co-author or "generated with" lines. Merge without squashing.
