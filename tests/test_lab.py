import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins/backyard-lab/scripts"))

import lab  # noqa: E402

PLAN = {
    "question": "Does kitchen temperature help predict the rise?",
    "metric": "auroc",
    "better": "higher",
    "unit": "baker",
    "split": "validation",
    "smallest_effect": 0.03,
    "decision_rule": "Keep if the whole interval is above zero",
    "seeds": [0, 1],
    "budget": "one minute on a laptop",
    "variations": [
        {"name": "flour", "change": "none", "hypothesis": "baseline", "config": "a.json"},
        {
            "name": "+temperature",
            "change": "one input",
            "hypothesis": "h",
            "config": "b.json",
            "compared_with": "V0",
        },
    ],
}


def metrics(run_id, **changes):
    return {
        "run": run_id,
        "split": "validation",
        "metric": "auroc",
        "unit": "baker",
        "value": 0.7,
        "by_seed": {"0": 0.69, "1": 0.71},
        "n_units": 100,
        "units_sha256": "same",
        "split_sha256": "same",
        "commit": "abc",
        "config_sha256": "def",
        **changes,
    }


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.ledger = lab.new_ledger("demo")
        lab.propose(self.ledger, copy.deepcopy(PLAN))

    @property
    def round(self):
        return self.ledger["rounds"][0]

    def approve(self):
        lab.approve(self.ledger, "R1", "go", "2026-01-01")

    def finish(self):
        for run_id in ("R1.V0", "R1.V1"):
            lab.start(self.ledger, run_id)
            lab.record(self.ledger, run_id, metrics(run_id), "m.json")

    def refuses(self, words, action, *arguments, **options):
        with self.assertRaisesRegex(lab.LedgerError, words):
            action(self.ledger, *arguments, **options)

    def test_nothing_runs_before_the_pi_approves(self):
        self.refuses("proposed", lab.start, "R1.V0")

    def test_approval_needs_words(self):
        self.refuses("own words", lab.approve, "R1", " ", "2026-01-01")

    def test_a_changed_plan_stops_the_round(self):
        self.approve()
        self.round["plan"]["metric"] = "accuracy"
        self.refuses("changed after approval", lab.start, "R1.V0")
        self.assertIn("changed after approval", lab.problems(self.ledger)[0])

    def test_revising_withdraws_approval(self):
        self.approve()
        lab.revise(self.ledger, "R1", copy.deepcopy(PLAN))
        self.assertIsNone(self.round["approval"])

    def test_results_cannot_be_revised_away(self):
        self.approve()
        self.finish()
        self.refuses("new round", lab.revise, "R1", copy.deepcopy(PLAN))

    def test_a_plan_needs_a_rule_validation_data_and_something_to_compare_with(self):
        unanchored = [PLAN["variations"][0], {**PLAN["variations"][1], "compared_with": "V1"}]
        for change in (
            {"decision_rule": ""},
            {"variations": []},
            {"split": "test"},
            {"variations": unanchored},
        ):
            with self.subTest(change):
                self.refuses(".", lab.propose, {**PLAN, **change})

    def test_a_round_can_be_the_baseline_alone(self):
        lab.propose(self.ledger, {**PLAN, "variations": PLAN["variations"][:1]})

    def test_open_questions_hold_the_approval(self):
        lab.propose(self.ledger, {**PLAN, "open_questions": ["smallest_effect is a guess"]})
        self.refuses("smallest_effect is a guess", lab.approve, "R2", "go", "2026-01-01")

    def test_objections_survive_a_revision(self):
        lab.object_to(self.ledger, "R1", "blocks", "no control")
        lab.revise(self.ledger, "R1", copy.deepcopy(PLAN))
        self.assertEqual(self.round["objections"][0]["text"], "no control")

    def test_a_gate_can_stop_runs_that_never_began(self):
        self.approve()
        lab.start(self.ledger, "R1.V0")
        self.refuses("only a planned run", lab.skip, "R1.V0", "gate")
        lab.record(self.ledger, "R1.V0", metrics("R1.V0"), "m.json")
        lab.skip(self.ledger, "R1.V1", "the baseline missed its gate")
        lab.decide(self.ledger, "R1", "follow-up", "fix the baseline", "2026-01-01")
        self.assertEqual(self.round["runs"][1]["status"], "skipped")

    def test_a_result_must_match_the_plan(self):
        self.approve()
        lab.start(self.ledger, "R1.V0")
        wrong = (
            {"metric": "accuracy"},
            {"unit": "loaf"},
            {"split": "training"},
            {"by_seed": {"0": 0.9}},
            {"run": "R1.V1"},
            {"commit": None},
            {"commit": "abc-dirty"},
        )
        for change in wrong:
            with self.subTest(change):
                result = {**metrics("R1.V0"), **change}
                self.refuses(".", lab.record, "R1.V0", result, "m.json")

    def test_variations_are_scored_on_the_same_units(self):
        self.approve()
        lab.start(self.ledger, "R1.V0")
        lab.record(self.ledger, "R1.V0", metrics("R1.V0"), "m.json")
        lab.start(self.ledger, "R1.V1")
        other = metrics("R1.V1", units_sha256="other")
        self.refuses("different bakers", lab.record, "R1.V1", other, "m.json")
        other = metrics("R1.V1", split_sha256="other")
        self.refuses("another split file", lab.record, "R1.V1", other, "m.json")

    def test_a_broken_result_stays_on_record_as_void(self):
        self.approve()
        self.refuses("only a recorded result", lab.void, "R1.V1", "never started")
        self.finish()
        lab.void(self.ledger, "R1.V1", "the control was never shuffled")
        self.assertEqual(self.round["runs"][1]["result"]["value"], 0.7)
        self.assertIn("never shuffled", lab.describe(self.round))

    def test_the_test_set_opens_once_and_only_for_the_pi(self):
        self.approve()
        final = metrics("R1.V1", split="test")
        self.refuses("locked", lab.record, "R1.V1", final, "t.json")
        self.refuses("every planned run", lab.unlock, "R1", "open it", "2026-01-01")
        self.finish()
        lab.unlock(self.ledger, "R1", "open it", "2026-01-01")
        lab.record(self.ledger, "R1.V1", final, "t.json")
        self.refuses("already used", lab.record, "R1.V1", final, "t.json")

    def test_every_planned_run_is_reported_before_a_decision(self):
        self.approve()
        lab.start(self.ledger, "R1.V0")
        lab.record(self.ledger, "R1.V0", metrics("R1.V0"), "m.json")
        self.refuses("R1.V1", lab.decide, "R1", "keep", "keep it", "2026-01-01")
        lab.fail(self.ledger, "R1.V1", "ran out of memory")
        lab.decide(self.ledger, "R1", "kill", "drop it", "2026-01-01")
        self.assertEqual(self.round["status"], "decided")

    def test_a_blocking_objection_holds_the_decision(self):
        self.approve()
        self.finish()
        lab.object_to(self.ledger, "R1", "blocks", "bakers in both splits")
        self.refuses("R1.O1", lab.decide, "R1", "keep", "keep it", "2026-01-01")
        self.refuses("evidence", lab.answer, "R1.O1", "")
        lab.answer(self.ledger, "R1.O1", "splits.ipynb: no overlap")
        lab.decide(self.ledger, "R1", "keep", "keep it", "2026-01-01")

    def test_the_pi_can_overrule_and_it_is_written_down(self):
        self.approve()
        self.finish()
        lab.object_to(self.ledger, "R1", "blocks", "small sample")
        lab.decide(self.ledger, "R1", "keep", "I accept it", "2026-01-01", over_objections=True)
        self.assertEqual(self.round["decision"]["over"], ["R1.O1"])


class CommandTest(unittest.TestCase):
    def test_a_round_goes_from_plan_to_decision(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            ledger = folder / ".lab/ledger.json"

            def lab_command(*arguments):
                return lab.run(lab.parse_arguments(arguments), ledger)

            (folder / "plan.json").write_text(json.dumps(PLAN))
            lab_command("init", "demo")
            self.assertEqual(lab_command("propose", str(folder / "plan.json")), "R1")
            lab_command("approve", "R1", "--quote", "go")
            for run_id in ("R1.V0", "R1.V1"):
                (folder / "m.json").write_text(json.dumps(metrics(run_id)))
                lab_command("start", run_id)
                lab_command("record", run_id, "--metrics", str(folder / "m.json"))
            lab_command("object", "R1", "--severity", "minor", "--text", "few bakers")
            self.assertIn("keep", lab_command("decide", "R1", "keep", "--quote", "nice"))
            self.assertEqual(lab_command("check"), "ledger is consistent")
            with self.assertRaises(lab.LedgerError):
                lab_command("init", "again")


class WorktreeTest(unittest.TestCase):
    """The PI keeps working in the main checkout while a round runs in a worktree."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.main = Path(folder.name).resolve() / "bakery"
        self.main.mkdir()
        (self.main / ".gitignore").write_text("runs/\n")
        (self.main / "model.py").write_text("old = True\n")
        (self.main / "plan.json").write_text(json.dumps(PLAN))
        self.git("init", "-q", "-b", "main")
        self.lab("init", "demo")
        self.git("add", ".")
        self.git("commit", "-qm", "Start")
        self.lab("propose", "plan.json")
        self.lab("approve", "R1", "--quote", "go")

    def git(self, *arguments, folder=None):
        identity = ["-c", "user.name=Baker", "-c", "user.email=baker@example.com"]
        command = ["git", *identity, *arguments]
        return subprocess.run(command, cwd=folder or self.main, check=True, capture_output=True, text=True)

    def lab(self, *arguments, folder=None, fails=False):
        done = subprocess.run(
            [sys.executable, lab.__file__, *arguments],
            cwd=folder or self.main,
            capture_output=True,
            text=True,
        )
        self.assertEqual(done.returncode != 0, fails, done.stderr)
        return done.stderr if fails else done.stdout.strip()

    def run_all(self, tree):
        for run_id in ("R1.V0", "R1.V1"):
            run = tree / "runs" / run_id
            run.mkdir(parents=True)
            (run / "metrics.json").write_text(json.dumps(metrics(run_id)))
            self.lab("start", run_id, folder=tree)
            self.lab("record", run_id, "--metrics", f"runs/{run_id}/metrics.json", folder=tree)

    def test_a_worktree_shares_the_ledger_and_leaves_the_checkout_alone(self):
        (self.main / "model.py").write_text("the PI is editing this\n")
        tree = Path(self.lab("worktree", "R1"))
        self.assertEqual(tree, self.main.parent / "bakery-worktrees/R1")
        self.assertEqual((tree / "model.py").read_text(), "old = True\n")
        self.run_all(tree)
        self.assertIn("R1.V1 done", self.lab("status"))
        self.assertEqual((self.main / "model.py").read_text(), "the PI is editing this\n")
        self.assertFalse((self.main / "runs").exists())
        self.assertEqual(self.lab("worktree", "R1", folder=tree), str(tree))

    def test_closing_keeps_the_runs_and_the_branch(self):
        tree = Path(self.lab("worktree", "R1"))
        self.run_all(tree)
        self.assertIn("expected decided", self.lab("close", "R1", fails=True))
        self.lab("decide", "R1", "keep", "--quote", "keep it")
        (tree / "notes.md").write_text("not committed")
        self.assertIn("not committed", self.lab("close", "R1", fails=True))
        self.git("add", ".", folder=tree)
        self.git("commit", "-qm", "Notes", folder=tree)
        self.lab("close", "R1")
        self.assertFalse(tree.exists())
        self.assertTrue((self.main / "runs/R1.V1/metrics.json").exists())
        self.assertIn("lab/R1", self.git("branch").stdout)

    def test_closing_never_overwrites_a_run(self):
        tree = Path(self.lab("worktree", "R1"))
        self.run_all(tree)
        self.lab("decide", "R1", "keep", "--quote", "keep it")
        (self.main / "runs/R1.V0").mkdir(parents=True)
        self.assertIn("already has R1.V0", self.lab("close", "R1", fails=True))
        self.assertTrue((tree / "runs/R1.V0/metrics.json").exists())

    def test_no_worktree_before_approval(self):
        self.lab("propose", "plan.json")
        self.assertIn("proposed", self.lab("worktree", "R2", fails=True))


if __name__ == "__main__":
    unittest.main()
