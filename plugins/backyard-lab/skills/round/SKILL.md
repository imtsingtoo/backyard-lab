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

1. **Build.** `backyard-lab:ferb` builds what the design needs. A fresh `general-purpose` agent reviews
   the code with the `backyard-lab:research-code` skill. No run starts before the smoke test passes
   and the review is clean.
2. **Baseline first.** One `backyard-lab:phineas` runs it. If it misses its gate in `evaluation.md`, stop
   and tell the PI: the round has no floor to stand on.
3. **Variations.** One Phineas for each, side by side. They share one copy of the code
   and change none of it, so they cannot disturb each other. The ledger refuses a result that does not
   match the plan. That is a finding, not an obstacle.

   | When | Command |
   | --- | --- |
   | before a run | `LAB start <run>` |
   | it finished | `LAB record <run> --metrics <file>` |
   | it broke | `LAB fail <run> --reason "..."` |
   | it was recorded and turned out to be broken | `LAB void <run> --reason "..."` |
   | a gate stopped it before it began | `LAB skip <run> --reason "..."` |

4. **If jobs run elsewhere**, give the PI one message with every command to run and which files to
   bring back. Then stop until they are there.
5. **Compare.** `backyard-lab:baljeet` (After), from the files.
6. **Attack.** `backyard-lab:candace` (After). Enter each objection with `LAB object`. Send each to
   whoever can answer it, once, and record the evidence with `LAB answer`. Candace says whether an
   answer settles a blocking one. What is left goes to the PI.
7. **Brief.** `backyard-lab:isabella` (Brief).
8. **Decide.** Show the PI `decision.md` and its figure. Record their words with
   `LAB decide R1 keep|kill|follow-up --quote "..."`. If they want the final check on the test set, that
   is `LAB unlock R1 --quote "..."`, one run of the chosen variation, and no change after it.
9. **Remember.** `backyard-lab:leon` files the round. Add the agents' lessons to `.lab/lessons.md`.

After each step add one line to `.lab/notebook.md`: date, agent, what happened, file.

`QUESTION FOR THE PI` stops the run that asked and nothing else. Collect such questions and ask them
together, each with a recommendation.
