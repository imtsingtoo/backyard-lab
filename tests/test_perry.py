import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PERRY = Path(__file__).resolve().parent.parent / "plugins/backyard-lab/scripts/perry.py"


class PerryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve() / "bakery"
        (self.folder / ".lab").mkdir(parents=True)
        self.write("guard.json", {"locked": ["data/test"], "private": ["/restricted/cohort"]})

    def write(self, name, content):
        (self.folder / ".lab" / name).write_text(json.dumps(content))

    def verdict(self, cwd=None, agent=None, tool="Bash", crew=None, **tool_input):
        event = {"cwd": str(cwd or self.folder), "tool_name": tool, "tool_input": tool_input}
        if crew:
            event["agent_type"] = f"backyard-lab:{crew}"
        if agent:
            event["agent_id"] = agent
        return subprocess.run(
            [sys.executable, PERRY], input=json.dumps(event), text=True, capture_output=True
        ).returncode

    def test_locked_and_private_data_stay_shut(self):
        self.assertEqual(self.verdict(file_path=f"{self.folder}/data/test/labels.csv"), 2)
        self.assertEqual(self.verdict(command="head data/test/labels.csv"), 2)
        self.assertEqual(self.verdict(command="ls /restricted/cohort/"), 2)

    def test_ordinary_work_goes_through(self):
        self.assertEqual(self.verdict(command="python -m pytest tests"), 0)
        self.assertEqual(self.verdict(file_path="data/test_utils.py"), 0)

    def test_the_pi_opens_the_test_set_but_never_private_data(self):
        self.write("ledger.json", {"rounds": [{"unlock": {"quote": "open"}, "decision": None}]})
        self.assertEqual(self.verdict(command="cat data/test/labels.csv"), 0)
        self.assertEqual(self.verdict(command="cat /restricted/cohort/x"), 2)

    def test_the_test_set_shuts_again_after_the_decision(self):
        self.write("ledger.json", {"rounds": [{"unlock": {"quote": "o"}, "decision": {"choice": "keep"}}]})
        self.assertEqual(self.verdict(command="cat data/test/labels.csv"), 2)

    def test_agents_cannot_sit_in_the_pis_chair(self):
        command = 'python3 "/plugin/scripts/lab.py" approve R1 --quote "go"'
        self.assertEqual(self.verdict(agent="a1", command=command), 2)
        self.assertEqual(self.verdict(command=command), 0)

    def test_folders_without_a_lab_are_left_alone(self):
        with tempfile.TemporaryDirectory() as elsewhere:
            self.assertEqual(self.verdict(cwd=elsewhere, command="cat data/test/x"), 0)

    def add_worktree(self):
        (self.folder / "src").mkdir()
        (self.folder / "src/model.py").write_text("")
        tree = self.folder.parent / "bakery-worktrees/R1"
        identity = ["-c", "user.name=Baker", "-c", "user.email=baker@example.com"]
        for command in (
            ["init", "-q"],
            ["add", "."],
            ["commit", "-qm", "Start"],
            ["worktree", "add", "-q", str(tree)],
        ):
            subprocess.run(["git", *identity, *command], cwd=self.folder, check=True, capture_output=True)
        return tree

    def test_the_guard_also_holds_in_a_worktree(self):
        tree = self.add_worktree()
        self.write("guard.json", {"private": ["/restricted/new"]})
        self.assertEqual(self.verdict(cwd=tree, command="cat /restricted/new/x"), 2)

    def test_the_crew_writes_code_in_a_worktree_and_records_in_the_lab(self):
        tree = self.add_worktree()
        edit = {"cwd": tree, "crew": "ferb", "tool": "Edit"}
        self.assertEqual(self.verdict(**edit, file_path=f"{tree}/src/model.py"), 0)
        self.assertEqual(self.verdict(**edit, file_path="src/new/part.py"), 0)
        self.assertEqual(self.verdict(**edit, file_path=f"{self.folder}/.lab/rounds/R1/design.md"), 0)
        self.assertEqual(self.verdict(**edit, file_path=f"{self.folder}/src/model.py"), 2)
        self.assertEqual(self.verdict(**edit, file_path=f"{tree}/.lab/rounds/R1/design.md"), 2)

    def test_the_pi_and_other_agents_write_where_they_like(self):
        self.add_worktree()
        self.assertEqual(self.verdict(tool="Edit", file_path=f"{self.folder}/src/model.py"), 0)


if __name__ == "__main__":
    unittest.main()
