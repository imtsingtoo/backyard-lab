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
        self.folder = Path(folder.name)
        (self.folder / ".lab").mkdir()
        self.write("guard.json", {"locked": ["data/test"], "private": ["/restricted/cohort"]})

    def write(self, name, content):
        (self.folder / ".lab" / name).write_text(json.dumps(content))

    def verdict(self, cwd=None, agent=None, **tool_input):
        event = {"cwd": str(cwd or self.folder), "tool_input": tool_input}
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


if __name__ == "__main__":
    unittest.main()
