#!/usr/bin/env python3
"""Perry, the guard: a hook that keeps agents out of locked and private data, and out of the PI's chair.

A guard rail, not a wall. It reads the paths and commands an agent names, so a script that opens
a locked file by itself gets past it. Protect data that must not leak with file permissions too.
"""

import json
import re
import sys
from pathlib import Path

PATH_FIELDS = ("file_path", "notebook_path", "path", "pattern", "glob", "command")
PI_COMMANDS = re.compile(r"lab\.py\"?'?\s+(approve|unlock|decide)\b")


def lab_folder(folder):
    folder = Path(folder)
    return next((each for each in (folder, *folder.parents) if (each / ".lab").is_dir()), None)


def read_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def is_unlocked(ledger):
    return any(each["unlock"] and not each["decision"] for each in ledger["rounds"])


def names_path(text, path):
    """Match whole path parts, so that data/test does not match data/test_utils."""
    return re.search(rf"(?<![\w.-]){re.escape(path.rstrip('/'))}(?![\w.-])", text)


def objection(event, guard, ledger):
    tool_input = event.get("tool_input") or {}
    text = "\n".join(str(tool_input[field]) for field in PATH_FIELDS if field in tool_input)
    if event.get("agent_id") and PI_COMMANDS.search(text):
        return "Only the PI approves, unlocks or decides. Return your recommendation to the lead."
    for path in guard.get("private", []):
        if names_path(text, path):
            return f"{path} is private data. Write code that runs where it lives and returns totals only."
    for path in guard.get("locked", []):
        if names_path(text, path) and not is_unlocked(ledger):
            return f"{path} is the locked test set. It opens once, when the PI says so."
    return None


def main():
    event = json.load(sys.stdin)
    folder = lab_folder(event["cwd"])
    if not folder:
        return 0
    guard = read_json(folder / ".lab/guard.json", {})
    ledger = read_json(folder / ".lab/ledger.json", {"rounds": []})
    reason = objection(event, guard, ledger)
    if reason:
        print(f"Perry: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
