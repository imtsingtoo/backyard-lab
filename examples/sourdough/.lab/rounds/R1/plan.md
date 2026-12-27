# R1: does kitchen temperature tell us which starters will double?

**Recommendation: run it.** It takes under a minute, and the sample is large enough.

## Question

Does kitchen temperature help predict which starters double in four hours, beyond protein and hydration?

## Why now

The bakery is about to choose what to measure each morning. Temperature needs a thermometer at every shelf.

## Variations

| Run | Change | Wrong if |
| --- | --- | --- |
| **R1.V0** protein and hydration | baseline | no better than chance |
| **R1.V1** + temperature | V0 + one input | no better than V0 or V2 |
| **R1.V2** + shuffled temperature | V1, each starter gets another one's temperature | matches V1: one more column helps, not temperature |

**Fixed:** starters, folds, seeds 1 to 3, model and its settings.

## How we will decide

On two paired gains in AUROC, V1 over V0 and V1 over V2, in this order:

1. **Void** if a starter is in two folds, or the shuffled temperature equals the real one.
2. **Kill** if either interval lies below 0.08.
3. **Keep** if both intervals lie above 0 and every seed agrees.
4. **Cannot tell** otherwise.

With 171 of 400 starters doubling, the sample shows gains of about 0.05 (0.04 to 0.08, depending on how alike
two models are). That is enough for 0.08.

## Budget

3 runs, under a minute on a laptop.

## What could fool us

- Four days of one starter are not four starters. Everything is split and counted by starter.
- A gain over V0 alone could come from having one more column. That is what V2 is for.
