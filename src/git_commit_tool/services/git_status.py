"""git status service for the TUI."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


class GitStatusError(RuntimeError):
    """Error raised when git status fails."""


def load(repo_root: Path) -> list[str]:
    """Load git status lines from the repository.

    Args:
        repo_root: Path to the repository root.

    Raises:
        GitStatusError: When git status fails.

    Returns:
        List of git status output lines.
    """

    result = subprocess.run(
        ["git", "-c", "color.status=always", "status", "--short"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "git status failed"
        logger.error("git status error: %s", message)
        raise GitStatusError(message)
    output = result.stdout.rstrip("\r\n")
    if not output:
        return ["(clean)"]
    return output.splitlines()
