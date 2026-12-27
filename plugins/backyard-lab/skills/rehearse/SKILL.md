---
name: rehearse
description: Rehearse a round without running anything, with made-up results that contain planted mistakes, to see how the agents work together and what the rules miss. Use when setting up the lab, or after changing a role.
argument-hint: "[question]"
---

# Rehearse

A fire drill. Nothing is trained and no private data is opened. Work in a scratch folder with its own
`.lab/`, so that made-up results never reach the real ledger.

1. Run steps 1 and 2 of `backyard-lab:question` with the real question and the real code. The plan it
   gives is worth keeping.
2. Approve it in the scratch ledger only, with the quote "rehearsal".
3. Make up a result for each run, with predictions. Put `"rehearsal": true` in every metrics file, and
   the word SIMULATED in every figure title. **Plant two or three mistakes** of different kinds, such
   as units shared between splits, a control that does not remove what it claims, a missing seed or a
   number from the wrong run. Write them down in a sealed note outside the folder the agents see.
4. Run Phineas (the report only), Baljeet, Candace and Isabella as in `backyard-lab:round`. Tell them
   that it is a rehearsal with made-up results, not that mistakes were planted.
5. Open the note and score it: which mistakes were found, by whom, and which reached the brief.
6. Report to the PI: what each agent handed over, where a handover lost something, what was missed,
   and one change of a rule or role for each miss. Change a rule only for something that went wrong.
