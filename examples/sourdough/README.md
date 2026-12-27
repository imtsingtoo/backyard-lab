# Sourdough

**Made-up data.** A finished round, to show what the team leaves behind.

| Read | To see |
| --- | --- |
| [`.lab/rounds/R1/plan.md`](.lab/rounds/R1/plan.md) | what the PI approved |
| [`configs/`](configs) | that each variation is a few changed lines |
| [`tests/`](tests/test_sourdough.py) | how the control is proven to be a control |
| [`notebooks/R1_comparison.ipynb`](notebooks/R1_comparison.ipynb) | the comparison |
| [`.lab/rounds/R1/objections.md`](.lab/rounds/R1/objections.md) | what the skeptic found |
| [`.lab/rounds/R1/decision.md`](.lab/rounds/R1/decision.md) | what the PI decided on |

To run it from this folder:

```bash
pip install -e ../../labkit -e .
python -m sourdough.prepare
python -m sourdough.run configs/R1.V0.json
```

It writes no `design.md`, premortem or run notebooks, to stay short. A real round has them.
