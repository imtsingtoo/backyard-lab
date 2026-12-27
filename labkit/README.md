# labkit

The parts every experiment needs, written once and tested, so that a notebook only has to tell the story.

| Module | Use it for |
| --- | --- |
| `labkit.runs` | saving a run so that its numbers can be traced: config, commit, seeds and who was scored |
| `labkit.splits` | splitting by person, baker or any other unit, and proving that no unit is on both sides |
| `labkit.stats` | comparing two variations on the same units, and asking beforehand what the sample can detect |
| `labkit.figures` | the two figures of every report, in one style |

```bash
pip install "labkit @ git+https://github.com/imtsingtoo/backyard-lab#subdirectory=labkit"
```

Predictions are a table with one row for each unit and seed: `unit`, `seed`, `label` (0 or 1), `score`,
and `fold` after cross-validation. Each fold is scored on its own and then averaged, because every fold has its
own model and their scores share no scale.
If units are people, that table is private: keep it where the data lives. `metrics.json` holds totals only.
