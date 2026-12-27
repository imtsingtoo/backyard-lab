# Keep: kitchen temperature helps predict which starters double

**Made-up data.**

## Answer

**Yes.** Adding temperature raises AUROC by **0.115** (95% interval 0.069 to 0.160), and shuffled temperatures do
not help.

![Two gains with their intervals, both right of zero](gains.png)

*Dot: mean gain over 3 seeds. Line: 95% interval over 400 starters. Source: `notebooks/R1_comparison.ipynb`.*

## Every planned run

| Run | AUROC |
| --- | --- |
| R1.V0 protein and hydration | 0.588 |
| R1.V1 + temperature | **0.703** |
| R1.V2 + shuffled temperature | 0.599 |

Chance is 0.5.

## What Candace found

**Weakens:** without the coolest and warmest tenth of the kitchens, the gain is only 0.050, below the 0.08 that
pays for the thermometers. This was not in the plan. More starters from ordinary kitchens would settle it.

## Recommendation: keep

The rule says keep. A gain near zero in a second bakery would change my mind.

- **Keep, wrongly:** the price of the thermometers.
- **Kill, wrongly:** the bakery keeps guessing which starters to use.

## Decision

**PI:** keep. "Keep it, and start with the two warmest shelves." Also in the ledger.
