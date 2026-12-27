#!/usr/bin/env python3
"""Perry, the guard: a hook that keeps agents out of private data, the PI's checkout and the PI's chair.

A guard rail, not a wall. It reads the paths and commands an agent names, so a script that opens
a locked file by itself gets past it. Protect data that must not leak with file permissions too.
"""

import json
import re
import sys
from pathlib import Path

from places import checkouts, lab_home

PATH_FIELDS = ("file_path", "notebook_path", "path", "pattern", "glob", "command")
CREW = "backyard-lab:"
WRITING_TOOLS = ("Write", "Edit", "NotebookEdit")
PI_COMMANDS = re.compile(r"lab\.py\"?'?\s+(approve|unlock|decide)\b")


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


def misplaced_write(event, home):
    """The crew writes its records in the shared .lab, and everything else in the round's worktree."""
    if not event.get("agent_type", "").startswith(CREW) or event.get("tool_name") not in WRITING_TOOLS:
        return None
    named = event["tool_input"].get("file_path") or event["tool_input"].get("notebook_path")
    target = (Path(event["cwd"]) / named).resolve()
    if target.is_relative_to(home / ".lab"):
        return None
    if ".lab" in target.parts:
        return f"a worktree's .lab is an old copy. Write to {home / '.lab'}."
    folder = next(each for each in target.parents if each.is_dir())
    main, here = checkouts(folder)
    if main and main == here and target.is_relative_to(home):
        return "this is the PI's checkout. Work in the round's worktree: lab.py worktree <round>."
    return None


def main():
    event = json.load(sys.stdin)
    home = lab_home(event["cwd"])
    if not home:
        return 0
    guard = read_json(home / ".lab/guard.json", {})
    ledger = read_json(home / ".lab/ledger.json", {"rounds": []})
    reason = objection(event, guard, ledger) or misplaced_write(event, home)
    if reason:
        print(f"Perry: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
