"""CLI entry point for git-commit-tool."""

from __future__ import annotations

import logging
import sys

from git_commit_tool import __version__
from git_commit_tool.controller import initialize_state
from git_commit_tool.services import git_repo
from git_commit_tool.services.git_repo import GitRepoError
from git_commit_tool.tui import GitCommitToolApp

logger = logging.getLogger(__name__)


def run() -> None:
    """Run the git-commit-tool TUI application."""

    logging.basicConfig(level=logging.INFO)
    if not git_repo.check_work_tree():
        logger.error("Not inside a git work tree.")
        sys.exit(1)
    try:
        repo_root = git_repo.get_root()
    except GitRepoError as exc:
        logger.error("Unable to resolve git root: %s", exc)
        sys.exit(1)
    state = initialize_state(repo_root, f"v{__version__}")
    app = GitCommitToolApp(state)
    app.run()
