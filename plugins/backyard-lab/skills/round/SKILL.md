---
name: round
description: Run an approved round of experiments and bring the PI one page to decide on. Use after a plan was approved, or to resume a round.
argument-hint: "[round id]"
---

# Round

You are the lead. State lives in `.lab/`, so a round can stop at any point and be resumed.

    LAB = python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lab.py"

Run `LAB check` and `LAB status`. If the round is not approved, stop: that is
`/backyard-lab:question`. Never approve, unlock or decide for the PI.

1. **Worktree.** `LAB worktree R1` prints the round's folder. Give every agent that path, and the path of the
   PI's `.lab/`. Make the environment there, never in one that another worktree uses. Data that git ignores
   is not copied: link it, or use its full path.
2. **Build.** `backyard-lab:ferb` builds there what the design needs, and writes `run.md`. A fresh
   `general-purpose` agent reviews the code with the `backyard-lab:research-code` skill. No run starts before
   the smoke test passes, the review is clean and the code is committed.
3. **Baseline first.** One `backyard-lab:phineas` runs it. If it misses its gate in `evaluation.md`, stop
   and tell the PI: the round has no floor to stand on.
4. **Variations.** One Phineas for each, side by side, in the same worktree. They change none of the code and
   each writes only to its own run folder and notebook, so they cannot disturb each other. Nobody commits until the last run
   has finished, so that all of them carry the same commit. The ledger refuses a result that does not match
   the plan. That is a finding, not an obstacle.

   | When | Command |
   | --- | --- |
   | before a run | `LAB start <run>` |
   | it finished | `LAB record <run> --metrics <file>` |
   | it broke | `LAB fail <run> --reason "..."` |
   | it was recorded and turned out to be broken | `LAB void <run> --reason "..."` |
   | a gate stopped it before it began | `LAB skip <run> --reason "..."` |

5. **If jobs run elsewhere**, give the PI one message with every command to run, from `run.md`, and which files to
   bring back. Then stop until they are there.
6. **Compare.** `backyard-lab:baljeet` (After), from the files.
7. **Attack.** `backyard-lab:candace` (After). Enter each objection with `LAB object`. Send each to
   whoever can answer it, once, and record the evidence with `LAB answer`. Candace says whether an
   answer settles a blocking one. What is left goes to the PI.
8. **Brief.** `backyard-lab:isabella` (Brief).
9. **Decide.** Show the PI `decision.md` and its figure. If they want the final check on the
   test set first, that is `LAB unlock R1 --quote "..."`, one run of the chosen variation, and no change after
   it. Then record their words with `LAB decide R1 keep|kill|follow-up --quote "..."`.
10. **Remember.** `backyard-lab:leon` files the round. Add the agents' lessons to `.lab/lessons.md`.
11. **Clean up.** Everything in the worktree is committed by its author. `LAB close R1` moves the runs to the PI's
    checkout and removes the worktree. Tell the PI the branch, `lab/R1`, and leave the merge to them.

After each step add one line to `.lab/notebook.md`: date, agent, what happened, file.

`QUESTION FOR THE PI` stops the run that asked and nothing else. Collect such questions and ask them
together, each with a recommendation.
