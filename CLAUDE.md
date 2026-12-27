# Working on this repository

- One folder per agent team under `plugins/`. Agents hold a role and its judgment;
  skills hold reusable knowledge and workflows.
- **This repository is public. Never commit a real project's plans, data, results, names or `.lab/`
  folder, also not in an example, a test or a commit message.** Examples are about baking.
- Keep agent files under about 80 lines. Add a rule only after a real failure or a failed
  rehearsal, and remove rules the models no longer need.
- After changing a role, run `/backyard-lab:rehearse` in a scratch folder outside this repository.
- Test: `python3 -m unittest discover -s tests`, then `pytest labkit/tests` and
  `pytest examples/sourdough/tests` with both packages installed.
- Style: `ruff format .` and `ruff check .`
- Validate: `claude plugin validate .` and `claude plugin validate plugins/backyard-lab`
- `scripts/` uses the Python standard library only (3.10 or later).
- Raise `version` in `plugin.json` with every change, or installed copies will not update.
- `labkit` changes need a test. A change that alters a number is a new version.
- Commit under the owner's git identity, with no co-author or "generated with" lines.
- Name agents after characters from *Phineas and Ferb* who fit the role, and add them to "Where the
  names come from" in the README.
