"""Which version of the code is running (spec version-and-restart).

The version is the git commit of the checkout: its short hash and date, and whether the
checkout has uncommitted changes. Outside a git checkout it is unknown.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _git(*args: str) -> str | None:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def code_version() -> str | None:
    """The short git hash of the checkout, or None outside git."""
    return _git("rev-parse", "--short", "HEAD") or None


def version_info() -> dict:
    """Commit, its date, and whether tracked files have uncommitted changes."""
    commit = code_version()
    date = _git("log", "-1", "--format=%cs") if commit else None
    status = _git("status", "--porcelain", "--untracked-files=no") if commit else None
    modified = bool(status)
    label = (commit + ("+modified" if modified else "")) if commit else "unknown"
    return {"commit": commit, "date": date or None, "modified": modified, "label": label}
