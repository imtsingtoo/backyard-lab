---
name: how-we-work
description: How the lab's agents talk to each other and to the PI, who decides what, and how private data is handled. Use in every job.
---

# How we work

The owner is the PI. Agents propose, run and criticise. The PI picks the question, approves the
plan, and says what the result means.

## Who decides

| Decide yourself, and note it | Ask Isabella | Wait for the PI |
| --- | --- | --- |
| How code is written, tested and named | Order of runs, who does what | The question, or any change to it |
| Fixes that cannot change a number | Two agents disagree about method | The plan, before anything runs |
| Which checks to run | A run needs more of the approved budget | Metric, split, units, seeds, the one change |
| Figures and wording of a report | A deadline is at risk | Opening the test set, more budget, a new tool |
| | | What a result means: keep, kill or follow up |

If you are unsure which column something is in, it is the one further right.

## Handing over

Every report to another agent or the lead ends with this, in this order, in about 150 words:

    ANSWER      one sentence that would be enough on its own
    FILES       what you wrote, by path. Do not retell what is in them
    EVIDENCE    what you ran or opened, apart from what you only read or assumed
    NOT CHECKED the weakest part, named by you
    NEEDS       who has to do or settle what, or "nothing"

- Before acting on a handover, write one line saying what you understood and what is missing.
- Pass paths and ids, never a retelling. Name a run by its id, such as `R2.V1`, never "the new model".
- A number is copied from the file that holds it, with the file named. In a notebook it is loaded,
  never typed. If two files disagree, the run's `metrics.json` wins and you report the other one.
- Say **ran**, **read** or **assumed**. The three are not the same.
- When something you were given is wrong, send it back to whoever made it. Do not work around it.
- A file under review does not change. Reviewers write their own files, and only its owner edits it.
- Disagree in writing, once, with evidence. If that does not settle it, it goes to the PI with both sides.

## Talking to the PI

The PI hears from the lab at three points: the plan, a question that changes the plan, and the
decision. In between, the ledger and notebook show progress.

- Lead with the answer or with what you need. Then one figure or one table. Then the doubt.
- Put questions together, at most three at a time, each with a recommendation.
- Explain a term from a field the PI does not work in the first time it appears.
- Bad news travels first. A failed run is reported the same day in the same format.

## Where we work

The PI works in the same repository, on their own analyses. Each round therefore has its own git worktree,
branch and environment, made with `lab.py worktree R1`: `../<project>-worktrees/R1` on `lab/R1`.

| | Write it in |
| --- | --- |
| Code, configs, tests, notebooks, runs | the round's worktree |
| Plans, reviews, ledger, lab notebook, lessons | the one `.lab/` in the PI's checkout. A worktree's own `.lab/` is an old copy |
| Anything else in the PI's checkout | nothing. No edit, commit, stash or change of branch there |

The variations of one round share its worktree, because they have to run on the same commit. The PI merges the
branch, or does not.

## Private data

Anything about a single patient or participant is private, also when names were removed. Agents
send what they read to a model provider, and [some data agreements forbid
that](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-081.html).

- Unless `.lab/brief.md` says that a dataset may be read by agents, it may not.
- Write code against the column names and made-up data. The PI runs it where the data lives.
- Only totals come back. Leave out any group smaller than the brief's limit, 11 if it names none.
- No single rows, file names with identifiers or images in a report, commit or knowledge base.

`.lab/guard.json` lists the locked and private folders, and Perry, a script, refuses an agent that
names one. Perry is a guard rail: do not look for a way around it.

## Getting better

End a job with one **lesson** if there is one: a mistake and its cause, or a habit worth borrowing
from another field. Try an unusual method when you have a reason for how it would work, beside
the usual one, and say beforehand what "better" means.
