"""Repository guard and root resolution helpers."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


class GitRepoError(RuntimeError):
    """Error raised for git repository operations."""


def check_work_tree() -> bool:
    """Check whether the current directory is inside a git work tree.

    Returns:
        True when inside a git work tree, otherwise False.
    """

    result = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        logger.error("git rev-parse failed: %s", result.stderr.strip())
        return False
    return result.stdout.strip().lower() == "true"


def get_root() -> Path:
    """Return the repository root path.

    Raises:
        GitRepoError: When the git root cannot be resolved.

    Returns:
        Path to the git repository root.
    """

    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "Unable to resolve git root."
        raise GitRepoError(message)
    return Path(result.stdout.strip())
