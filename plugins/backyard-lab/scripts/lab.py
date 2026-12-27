#!/usr/bin/env python3
"""The Backyard Lab's ledger: what the PI approved, what every run returned and what was decided."""

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from places import checkouts, git, in_main_checkout, lab_home

LEDGER = ".lab/ledger.json"
PLAN_FIELDS = (
    "question",
    "metric",
    "better",
    "unit",
    "split",
    "smallest_effect",
    "decision_rule",
    "seeds",
    "budget",
    "variations",
)
VARIATION_FIELDS = ("name", "change", "hypothesis", "config")
FINISHED = ("done", "failed", "skipped", "void")
CHOICES = ("keep", "kill", "follow-up")
SEVERITIES = ("blocks", "weakens", "minor")
TEST = "test"


class LedgerError(Exception):
    pass


def new_ledger(project):
    return {"project": project, "rounds": []}


def digest(content):
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def find(items, item_id):
    for item in items:
        if item["id"] == item_id:
            return item
    raise LedgerError(f"no {item_id}")


def round_of(ledger, item_id):
    return find(ledger["rounds"], item_id.partition(".")[0])


def check_plan(plan):
    missing = [field for field in PLAN_FIELDS if not plan.get(field)]
    if missing:
        raise LedgerError(f"the plan lacks {', '.join(missing)}")
    if plan["split"] == TEST:
        raise LedgerError("compare variations on validation data; the test set stays locked")
    if plan["better"] not in ("higher", "lower"):
        raise LedgerError("better must be higher or lower")
    for number, variation in enumerate(plan["variations"]):
        name = variation.get("name", f"V{number}")
        absent = [field for field in VARIATION_FIELDS if not variation.get(field)]
        if absent:
            raise LedgerError(f"{name} lacks {', '.join(absent)}")
        earlier = [f"V{other}" for other in range(number)]
        if number and variation.get("compared_with") not in earlier:
            raise LedgerError(f"{name}: compared_with must name one of {', '.join(earlier)}")


def fill(round_, plan):
    """Put a plan in a round. New or changed plans always need a new approval."""
    check_plan(plan)
    round_.update(
        plan=plan,
        status="proposed",
        approval=None,
        runs=[
            {"id": f"{round_['id']}.V{number}", "status": "planned", "result": None, "reason": None}
            for number in range(len(plan["variations"]))
        ],
        objections=round_.get("objections", []),
        unlock=None,
        test_result=None,
        decision=None,
    )


def propose(ledger, plan):
    round_ = {"id": f"R{len(ledger['rounds']) + 1}"}
    fill(round_, plan)
    ledger["rounds"].append(round_)
    return round_["id"]


def revise(ledger, round_id, plan):
    round_ = find(ledger["rounds"], round_id)
    if any(run["status"] != "planned" for run in round_["runs"]):
        raise LedgerError(f"{round_id} has results; propose a new round so that they stay on record")
    fill(round_, plan)


def approve(ledger, round_id, quote, on):
    round_ = require_status(ledger, round_id, "proposed")
    unsettled = round_["plan"].get("open_questions")
    if unsettled:
        raise LedgerError(f"the PI still has to settle: {'; '.join(unsettled)}")
    round_["approval"] = {"quote": spoken(quote), "on": on, "plan": digest(round_["plan"])}
    round_["status"] = "approved"


def spoken(quote):
    if not quote.strip():
        raise LedgerError("quote the PI's own words")
    return quote


def require_status(ledger, item_id, *allowed):
    round_ = round_of(ledger, item_id)
    if round_["status"] not in allowed:
        raise LedgerError(f"{round_['id']} is {round_['status']}, expected {' or '.join(allowed)}")
    if round_["approval"] and round_["approval"]["plan"] != digest(round_["plan"]):
        raise LedgerError(f"{round_['id']} changed after approval; use revise")
    return round_


def start(ledger, run_id):
    round_ = require_status(ledger, run_id, "approved")
    run = find(round_["runs"], run_id)
    if run["status"] != "planned":
        raise LedgerError(f"{run_id} is already {run['status']}")
    run["status"] = "running"


def fail(ledger, run_id, reason):
    round_ = require_status(ledger, run_id, "approved")
    find(round_["runs"], run_id).update(status="failed", reason=reason)


def skip(ledger, run_id, reason):
    """A run that a gate stopped before it began. Unlike a failed run, nothing went wrong."""
    round_ = require_status(ledger, run_id, "approved")
    run = find(round_["runs"], run_id)
    if run["status"] != "planned":
        raise LedgerError(f"{run_id} is {run['status']}; only a planned run can be skipped")
    run.update(status="skipped", reason=reason)


def void(ledger, run_id, reason):
    """A recorded result that turned out to be broken. It stays on record, marked as unusable."""
    round_ = require_status(ledger, run_id, "approved")
    run = find(round_["runs"], run_id)
    if run["status"] != "done":
        raise LedgerError(f"{run_id} is {run['status']}; only a recorded result can be void")
    run.update(status="void", reason=reason)


def record(ledger, run_id, metrics, source):
    """Copy a result from the file that the run wrote. Numbers are never typed in."""
    round_ = require_status(ledger, run_id, "approved")
    run = find(round_["runs"], run_id)
    if metrics.get("split") == TEST:
        record_test(round_, run_id, metrics, source)
        return
    if run["status"] != "running":
        raise LedgerError(f"{run_id} is {run['status']}, expected running")
    require_match(round_, run_id, metrics, round_["plan"]["split"])
    require_same_units(round_, run_id, metrics)
    run.update(status="done", result={**metrics, "source": source})


def record_test(round_, run_id, metrics, source):
    if not round_["unlock"]:
        raise LedgerError("the test set is locked; the PI has not unlocked it")
    if round_["test_result"]:
        raise LedgerError("the test set was already used in this round")
    require_match(round_, run_id, metrics, TEST)
    round_["test_result"] = {**metrics, "source": source}


def require_match(round_, run_id, metrics, split):
    plan = round_["plan"]
    expected = {"run": run_id, "split": split, "metric": plan["metric"], "unit": plan["unit"]}
    for field, value in expected.items():
        if metrics.get(field) != value:
            raise LedgerError(f"{field} is {metrics.get(field)!r}, the plan says {value!r}")
    seeds = {str(seed) for seed in plan["seeds"]}
    if set(metrics.get("by_seed", {})) != seeds:
        raise LedgerError(f"seeds do not match the plan's {', '.join(sorted(seeds))}")
    for field in ("value", "n_units", "units_sha256", "split_sha256", "commit", "config_sha256"):
        if metrics.get(field) is None:
            raise LedgerError(f"the metrics file lacks {field}")
    if metrics["commit"].endswith("-dirty"):
        raise LedgerError(f"{run_id} ran on code that was not committed, so nobody can repeat it")


def require_same_units(round_, run_id, metrics):
    for other in round_["runs"]:
        if not other["result"]:
            continue
        if other["result"]["units_sha256"] != metrics["units_sha256"]:
            raise LedgerError(
                f"{run_id} was scored on different {round_['plan']['unit']}s than {other['id']}"
            )
        if other["result"]["split_sha256"] != metrics["split_sha256"]:
            raise LedgerError(f"{run_id} used another split file than {other['id']}")


def object_to(ledger, round_id, severity, text):
    round_ = require_status(ledger, round_id, "proposed", "approved")
    objection_id = f"{round_id}.O{len(round_['objections']) + 1}"
    round_["objections"].append({"id": objection_id, "severity": severity, "text": text, "answer": None})
    return objection_id


def answer(ledger, objection_id, evidence):
    if not evidence.strip():
        raise LedgerError("an answer needs evidence")
    find(round_of(ledger, objection_id)["objections"], objection_id)["answer"] = evidence


def unlock(ledger, round_id, quote, on):
    round_ = require_status(ledger, round_id, "approved")
    require_finished(round_)
    round_["unlock"] = {"quote": spoken(quote), "on": on}


def require_finished(round_):
    unfinished = [run["id"] for run in round_["runs"] if run["status"] not in FINISHED]
    if unfinished:
        raise LedgerError(f"every planned run is reported, also the bad ones: {', '.join(unfinished)}")


def open_blockers(round_):
    return [
        each["id"] for each in round_["objections"] if each["severity"] == "blocks" and not each["answer"]
    ]


def decide(ledger, round_id, choice, quote, on, over_objections=False):
    round_ = require_status(ledger, round_id, "approved")
    require_finished(round_)
    blockers = open_blockers(round_)
    if blockers and not over_objections:
        raise LedgerError(f"still open: {', '.join(blockers)}; tell the PI, or use --over-objections")
    round_["decision"] = {"choice": choice, "quote": spoken(quote), "on": on, "over": blockers}
    round_["status"] = "decided"


def problems(ledger):
    found = []
    for round_ in ledger["rounds"]:
        name, approval = round_["id"], round_["approval"]
        if round_["status"] != "proposed" and not approval:
            found.append(f"{name}: {round_['status']} without the PI's approval")
        if approval and approval["plan"] != digest(round_["plan"]):
            found.append(f"{name}: plan changed after approval")
        if round_["test_result"] and not round_["unlock"]:
            found.append(f"{name}: test set used without the PI's unlock")
    return found


def describe(round_):
    lines = [f"{round_['id']} {round_['status']}: {round_['plan']['question']}"]
    for run, variation in zip(round_["runs"], round_["plan"]["variations"], strict=True):
        outcome = run["reason"] or (f"{run['result']['value']:.3f}" if run["result"] else "")
        lines.append(f"  {run['id']} {run['status']:<8} {variation['name']}  {outcome}".rstrip())
    for each in round_["objections"]:
        state = "answered" if each["answer"] else "open"
        lines.append(f"  {each['id']} {each['severity']}, {state}: {each['text']}")
    if round_["decision"]:
        lines.append(f'  PI: {round_["decision"]["choice"]}. "{round_["decision"]["quote"]}"')
    return "\n".join(lines)


def worktree_of(round_id, folder):
    """The round's worktree, beside the PI's checkout and not in it, and the same subfolder there."""
    main, _ = checkouts(folder)
    if not main:
        raise LedgerError("worktrees need a git repository with at least one commit")
    tree = main.parent / f"{main.name}-worktrees" / round_id
    return main, tree, tree / in_main_checkout(folder).relative_to(main)


def open_worktree(ledger, round_id, folder):
    require_status(ledger, round_id, "approved")
    main, tree, project = worktree_of(round_id, folder)
    if tree.exists():
        return str(project)
    branch = f"lab/{round_id}"
    known = git(main, "rev-parse", "--verify", f"refs/heads/{branch}")
    added = git(main, "worktree", "add", str(tree), *([branch] if known else ["-b", branch]))
    if added is None:
        raise LedgerError(f"git could not add {tree}")
    if git(main, "status", "--porcelain", "--untracked-files=no"):
        print("note: your checkout has uncommitted changes. They are not in the worktree", file=sys.stderr)
    return str(project)


def close_worktree(ledger, round_id, folder):
    """Keep the runs, then remove the worktree. The branch stays, for the PI to merge or not."""
    require_status(ledger, round_id, "decided")
    main, tree, project = worktree_of(round_id, folder)
    if not tree.exists():
        raise LedgerError(f"{round_id} has no worktree")
    unsaved = git(tree, "status", "--porcelain")
    if unsaved:
        raise LedgerError(f"{tree} has work that is not committed:\n{unsaved}")
    home = main / project.relative_to(tree)
    ignored = [
        each
        for each in sorted((project / "runs").glob(f"{round_id}.*"))
        if git(tree, "check-ignore", str(each)) is not None
    ]
    taken = [each.name for each in ignored if (home / "runs" / each.name).exists()]
    if taken:
        raise LedgerError(f"runs/ in your checkout already has {', '.join(taken)}")
    (home / "runs").mkdir(exist_ok=True)
    for each in ignored:
        shutil.move(each, home / "runs" / each.name)
    if git(main, "worktree", "remove", str(tree)) is None:
        raise LedgerError(f"the runs are saved, but git could not remove {tree}")
    return f"{len(ignored)} runs moved to {home / 'runs'}. To take the code: git merge lab/{round_id}"


@contextmanager
def only_one_writer(path, patience=10):
    """Two rounds may run at once, and both write to one ledger."""
    lock = path.with_suffix(".lock")
    deadline = time.monotonic() + patience
    while True:
        try:
            lock.touch(exist_ok=False)
            break
        except FileExistsError:
            if time.monotonic() > deadline:
                raise LedgerError(f"someone else is writing. If not, delete {lock}") from None
            time.sleep(0.05)
    try:
        yield
    finally:
        lock.unlink()


def load(path):
    if not path.exists():
        raise LedgerError(f"{path} not found; run init in the project's root folder")
    return json.loads(path.read_text(encoding="utf-8"))


def save(ledger, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def parse_arguments(arguments):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "check"):
        commands.add_parser(name)
    commands.add_parser("init").add_argument("project")
    commands.add_parser("propose").add_argument("plan")
    for name in ("start", "worktree", "close"):
        commands.add_parser(name).add_argument("id")

    def command(name, *options):
        added = commands.add_parser(name)
        added.add_argument("id")
        for option in options:
            added.add_argument(option, required=True)
        return added

    commands.add_parser("revise").add_argument("id")
    commands.choices["revise"].add_argument("plan")
    command("approve", "--quote")
    command("fail", "--reason")
    command("skip", "--reason")
    command("void", "--reason")
    command("record", "--metrics")
    command("answer", "--evidence")
    command("unlock", "--quote")
    command("object", "--text").add_argument("--severity", choices=SEVERITIES, required=True)
    deciding = commands.add_parser("decide")
    deciding.add_argument("id")
    deciding.add_argument("choice", choices=CHOICES)
    deciding.add_argument("--quote", required=True)
    deciding.add_argument("--over-objections", action="store_true")
    return parser.parse_args(arguments)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def change(ledger, options):
    today = date.today().isoformat()
    match options.command:
        case "propose":
            return propose(ledger, read(options.plan))
        case "revise":
            revise(ledger, options.id, read(options.plan))
        case "approve":
            approve(ledger, options.id, options.quote, today)
        case "start":
            start(ledger, options.id)
        case "fail":
            fail(ledger, options.id, options.reason)
        case "skip":
            skip(ledger, options.id, options.reason)
        case "void":
            void(ledger, options.id, options.reason)
        case "record":
            record(ledger, options.id, read(options.metrics), options.metrics)
        case "object":
            object_to(ledger, options.id, options.severity, options.text)
        case "answer":
            answer(ledger, options.id, options.evidence)
        case "unlock":
            unlock(ledger, options.id, options.quote, today)
        case "decide":
            decide(ledger, options.id, options.choice, options.quote, today, options.over_objections)
    return describe(round_of(ledger, options.id))


def run(options, path):
    if options.command == "init":
        if path.exists():
            raise LedgerError(f"{path} already exists")
        save(new_ledger(options.project), path)
        return f"created {path}"
    ledger = load(path)
    if options.command == "status":
        return "\n\n".join(map(describe, ledger["rounds"])) or "no rounds yet"
    if options.command == "check":
        found = problems(ledger)
        if found:
            raise LedgerError("\n".join(found))
        return "ledger is consistent"
    if options.command == "worktree":
        return open_worktree(ledger, options.id, Path.cwd())
    if options.command == "close":
        return close_worktree(ledger, options.id, Path.cwd())
    with only_one_writer(path):
        ledger = load(path)
        message = change(ledger, options)
        save(ledger, path)
    return message


def main():
    try:
        folder = lab_home(Path.cwd()) or in_main_checkout(Path.cwd())
        print(run(parse_arguments(sys.argv[1:]), folder / LEDGER))
    except LedgerError as error:
        sys.exit(f"lab: {error}")


if __name__ == "__main__":
    main()
