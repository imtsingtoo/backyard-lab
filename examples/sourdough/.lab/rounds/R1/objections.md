# R1 objections

**I could not break the result, but it is smaller for ordinary kitchens.**

## 1. Half of the gain comes from very cool and very warm kitchens (weakens)

- **Saw:** without the coolest and warmest tenth, 320 starters are left, and the gain over the baseline falls
  from +0.115 to +0.050 [+0.005, +0.097]. Ran `checks/middle_kitchens.py`; this was not in the plan.
- **Smaller form that survives:** temperature helps, mostly by flagging unusual kitchens.
- **Would settle it:** more starters from ordinary kitchens, about two weeks of measuring.

## Tried, and did not break it

| Check | Result |
| --- | --- |
| A starter in two folds | none, read from the split file |
| The control still holds the real temperature | no: `tests/` compares the two inputs |
| The headline number comes from the right run | yes: recomputed from `runs/R1.V1/predictions.csv` |
| Leakage list, 1 and 8 | no separate test set and no second bakery, so this is development evidence only |
| Leakage list, 2 to 7 | nothing is fitted outside the training folds; no dates, sites or families in the data |
