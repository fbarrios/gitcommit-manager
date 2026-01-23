"""git commit service for the TUI."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

from git_commit_tool.commit_file import CommitFile

logger = logging.getLogger(__name__)


def run(repo_root: Path, commit_file: CommitFile) -> tuple[bool, str]:
    """Run git commit using a .gitcommit file.

    Args:
        repo_root: Path to the repository root.
        commit_file: Commit file metadata.

    Returns:
        Tuple of (ok, message). Message contains stderr/stdout on failure or
        success.
    """

    result = subprocess.run(
        ["git", "commit", "-F", str(commit_file.path)],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        if not message:
            message = "git commit failed"
        logger.error("git commit failed: %s", message)
        return False, message
    success_message = result.stdout.strip() or "git commit succeeded"
    return True, success_message
