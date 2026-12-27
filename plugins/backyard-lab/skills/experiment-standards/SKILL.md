---
name: experiment-standards
description: How to plan, run and judge an experiment so that the result can be trusted. Covers fair comparisons, splits, leakage, seeds, sample size and decision rules. Use when planning, running, comparing or attacking an experiment.
---

# Experiment standards

## Before

- **One question for each round.** [Most rounds should aim at
  understanding](https://developers.google.com/machine-learning/guides/deep-learning-tuning-playbook/scientific),
  few at the best score. The baseline alone is a round too.
- **Sort every setting** into the one you study, those you must tune again for each variation to be
  fair (learning rate is usually one), and those you hold fixed. A fixed setting limits what
  you may conclude, so write it down.
- **Reproduce the baseline first.** A gain over a number nobody has reproduced means nothing.
- **Ask what the sample can show.** Compare the smallest detectable gain with the smallest gain
  worth having. If the first is larger, the round can explore but cannot decide.
- **Write the decision rule with four outcomes**: void, kill, keep, cannot tell. Void means that a check
  failed, so the numbers answer nothing. Test for it first.
- **Include the control that could sink the idea.** If the claim is that structure helps, scramble the
  structure and keep the rest. A model that does not get worse was not using it.
  Scrambling can also damage a model that would do well with no structure at all, so compare with a
  version that has none. List what the scrambling leaves in place.
- **Check that the idea reaches the model.** Look at the real input of one case. A bug that silently
  switches the idea off looks just like an idea that does not work.
- **Count the rare class first.** Its size, not the total, limits what can be shown.

## Splits

- Split by the unit that is independent: the person, not the visit or image.
- Three parts: training, validation for every choice, and a test set that opens once, when the PI
  says so. Cross-validation folds that you look at after each change are validation, whatever the
  code calls them.
- Score each fold on its own and average. Every fold has its own model, so scores from two folds do
  not share a scale and must not be ranked together. `labkit` does this when there is a `fold` column.
- Anything fitted, such as scaling, feature choice, calibration or a threshold, is fitted on
  training data only, or on a part kept for it.
- Save the split as a file, with its hash, and reuse it for every variation. Read it with
  `labkit.splits.read_split`, which refuses a file with one unit in two folds.

## Leakage list

From [Kapoor and Narayanan](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856), who found it in
published work across many fields.

| | Check |
| --- | --- |
| 1 | There is a separate test set, and nobody has used it for a choice |
| 2 | Scaling, imputing and resampling were fitted on training data only |
| 3 | Features were chosen without the held-out data |
| 4 | No duplicates across splits, also not copies under another name |
| 5 | No input stands in for the answer or would be unknown at the time of use |
| 6 | Training data does not come from after the test data, if time matters |
| 7 | No person, family, site or batch links the two sides without being accounted for |
| 8 | The test set looks like the people the claim is about |

Also check that a pretrained model was not trained on the test cases.

## Runs

- Same units, splits, seeds and tuning budget for every variation, the baseline included.
- At least three seeds, fixed beforehand. Report all of them, never the best one.
- Every planned run is in the table, also the failed and the bad ones.
- Two quick checks catch most broken setups: the model can overfit a handful of units, and with
  shuffled labels it falls to chance.

## After

- Compare in pairs: the same units and resamples for both variations.
- Give the difference and its interval. An interval that includes zero does not show there is no
  effect. It shows the effects that are still possible.
- Three things vary: the seed, the tuning and the split. Say which of them your interval covers.
- Count the comparisons. With five variations, one looks good by luck more easily.
- Report the metric's floor beside it: chance for AUROC, the share of positives for AUPRC.
- Anything not in the approved plan is exploratory and says so in its heading. It can suggest
  the next round, never settle this one.
