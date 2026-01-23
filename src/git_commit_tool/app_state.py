"""Application state definitions for the git-commit-tool TUI."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from git_commit_tool.commit_file import CommitFile


class FocusArea(Enum):
    """Focusable panel areas within the TUI."""

    LIST = "list"
    STATUS = "status"
    DETAIL = "detail"
    CONFIRM = "confirm"


@dataclass
class AppState:
    """Mutable UI state for the git-commit-tool application.

    Attributes:
        repo_root: Repository root path.
        files: Discovered .gitcommit files.
        selected_index: Selected list index or None when empty.
        focus: Which panel currently has focus.
        status_lines: Lines from git status.
        status_scroll: Scroll offset for the status panel.
        detail_scroll: Scroll offset for the detail panel.
        list_scroll: Scroll offset for the list panel.
        detail_lines: Cached detail lines for the selected file.
        message: Transient status message shown in the footer.
        version: Version string displayed in the footer.
    """

    repo_root: Path
    files: list[CommitFile] = field(default_factory=list)
    selected_index: int | None = None
    focus: FocusArea = FocusArea.LIST
    status_lines: list[str] = field(default_factory=list)
    status_scroll: int = 0
    detail_scroll: int = 0
    list_scroll: int = 0
    detail_lines: list[str] = field(default_factory=list)
    message: str = ""
    version: str = ""
