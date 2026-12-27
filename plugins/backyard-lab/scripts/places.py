"""Where the lab keeps things: one .lab folder in the PI's checkout, one git worktree for each round."""

import subprocess
from pathlib import Path


def git(folder, *arguments):
    """What git prints, or None if it refuses or there is no repository."""
    try:
        done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def checkouts(folder):
    """The main checkout and the one that holds this folder. They are the same outside a worktree."""
    here = git(folder, "rev-parse", "--show-toplevel")
    listed = git(folder, "worktree", "list", "--porcelain")
    if not here or not listed:
        return None, None
    return Path(listed.splitlines()[0].removeprefix("worktree ")).resolve(), Path(here).resolve()


def in_main_checkout(folder):
    """The same folder in the PI's checkout, so that every worktree shares one ledger and one guard."""
    folder = Path(folder).resolve()
    main, here = checkouts(folder)
    return main / folder.relative_to(here) if main else folder


def lab_home(folder):
    """The folder whose .lab the lab uses, or None."""
    folder = in_main_checkout(folder)
    return next((each for each in (folder, *folder.parents) if (each / ".lab").is_dir()), None)
