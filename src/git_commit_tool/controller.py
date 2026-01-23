"""Controller functions for handling state transitions and service calls."""

from __future__ import annotations

import logging
from pathlib import Path

from git_commit_tool.app_state import AppState, FocusArea
from git_commit_tool.commit_file import CommitFile
from git_commit_tool.discovery import list_commit_files, sanitize_ascii
from git_commit_tool.services import file_ops, git_commit, git_status
from git_commit_tool.services.git_status import GitStatusError

logger = logging.getLogger(__name__)


def initialize_state(repo_root: Path, version: str) -> AppState:
    """Initialize application state for the UI.

    Args:
        repo_root: Repository root path.
        version: Version string for footer display.

    Returns:
        Initialized AppState object.
    """

    message = ""
    try:
        status_lines = [
            sanitize_ascii(line) for line in git_status.load(repo_root)
        ]
    except GitStatusError as exc:
        message = sanitize_ascii(str(exc))
        status_lines = [f"(error) {message}"]
    files = list_commit_files(repo_root)
    selected_index = 0 if files else None
    detail_lines = _load_detail_lines(files[selected_index].path) if files else []
    return AppState(
        repo_root=repo_root,
        files=files,
        selected_index=selected_index,
        focus=FocusArea.LIST,
        status_lines=status_lines,
        status_scroll=0,
        detail_scroll=0,
        list_scroll=0,
        detail_lines=detail_lines,
        message=message,
        version=version,
    )


def switch_focus(state: AppState) -> None:
    """Cycle focus between list, status, and detail panels.

    Args:
        state: Application state to update.
    """

    if state.focus == FocusArea.LIST:
        state.focus = FocusArea.STATUS
    elif state.focus == FocusArea.STATUS:
        state.focus = FocusArea.DETAIL
    else:
        state.focus = FocusArea.LIST


def move_selection(state: AppState, delta: int, visible_rows: int) -> None:
    """Move the list selection by delta and refresh detail lines.

    Args:
        state: Application state to update.
        delta: Offset to apply to the selected index.
        visible_rows: Number of visible rows in the list panel.
    """

    if not state.files or state.selected_index is None:
        return
    new_index = max(0, min(state.selected_index + delta, len(state.files) - 1))
    if new_index == state.selected_index:
        return
    state.selected_index = new_index
    state.detail_scroll = 0
    state.detail_lines = _load_detail_lines(state.files[new_index].path)
    _ensure_list_scroll(state, visible_rows)


def scroll_status(state: AppState, delta: int, visible_rows: int) -> None:
    """Scroll the status panel output.

    Args:
        state: Application state to update.
        delta: Scroll offset delta.
        visible_rows: Number of visible rows in the status panel.
    """

    if not state.status_lines:
        return
    max_scroll = max(0, len(state.status_lines) - visible_rows)
    state.status_scroll = max(0, min(state.status_scroll + delta, max_scroll))


def scroll_detail(state: AppState, delta: int, visible_rows: int) -> None:
    """Scroll the detail panel output.

    Args:
        state: Application state to update.
        delta: Scroll offset delta.
        visible_rows: Number of visible rows in the detail panel.
    """

    lines = build_detail_lines(state)
    if not lines:
        return
    max_scroll = max(0, len(lines) - visible_rows)
    state.detail_scroll = max(0, min(state.detail_scroll + delta, max_scroll))


def refresh_files(state: AppState) -> None:
    """Reload commit files and update selection.

    Args:
        state: Application state to update.
    """

    previous_name = _selected_name(state)
    previous_index = state.selected_index
    state.files = list_commit_files(state.repo_root)
    state.selected_index = _resolve_selection(
        state.files,
        previous_name,
        previous_index,
    )
    state.list_scroll = 0
    state.detail_scroll = 0
    if state.selected_index is None:
        state.detail_lines = []
    else:
        state.detail_lines = _load_detail_lines(
            state.files[state.selected_index].path
        )


def refresh_status(state: AppState) -> None:
    """Reload git status output.

    Args:
        state: Application state to update.
    """

    try:
        state.status_lines = [
            sanitize_ascii(line) for line in git_status.load(state.repo_root)
        ]
    except GitStatusError as exc:
        message = sanitize_ascii(str(exc))
        logger.error("git status error: %s", message)
        state.status_lines = [f"(error) {message}"]
        state.message = message
        state.status_scroll = 0


def commit_selected(state: AppState) -> str | None:
    """Commit the selected .gitcommit file, deleting it on success.

    Args:
        state: Application state to update.

    Returns:
        Error message when the commit fails; otherwise None.
    """

    selected = _selected_file(state)
    if selected is None:
        state.message = "no selection"
        return None
    ok, message = git_commit.run(state.repo_root, selected)
    if not ok:
        error_message = sanitize_ascii(message)
        state.message = error_message
        if message == "file not found":
            refresh_files(state)
            refresh_status(state)
        return error_message
    delete_ok, delete_message = file_ops.delete(selected.path)
    if not delete_ok:
        state.message = sanitize_ascii(
            f"commit ok, delete failed: {delete_message}"
        )
    else:
        state.message = "commit ok"
    refresh_files(state)
    refresh_status(state)
    return None


def delete_selected(state: AppState) -> None:
    """Delete the selected .gitcommit file.

    Args:
        state: Application state to update.
    """

    selected = _selected_file(state)
    if selected is None:
        state.message = "no selection"
        return
    ok, message = file_ops.delete(selected.path)
    if not ok:
        state.message = sanitize_ascii(message)
        return
    state.message = "deleted"
    refresh_files(state)
    refresh_status(state)


def build_detail_lines(state: AppState) -> list[str]:
    """Build detail panel lines for display.

    Args:
        state: Application state to read.

    Returns:
        List of lines including the filename and file content.
    """

    selected = _selected_file(state)
    if selected is None:
        return ["(no selection)"]
    header = sanitize_ascii(selected.name)
    if not state.detail_lines:
        return [header, "", "(empty)"]
    return [header, ""] + state.detail_lines


def clear_message(state: AppState) -> None:
    """Clear the transient footer message.

    Args:
        state: Application state to update.
    """

    state.message = ""


def _selected_file(state: AppState) -> CommitFile | None:
    if state.selected_index is None:
        return None
    if state.selected_index < 0 or state.selected_index >= len(state.files):
        return None
    return state.files[state.selected_index]


def _selected_name(state: AppState) -> str | None:
    selected = _selected_file(state)
    return selected.name if selected else None


def _resolve_selection(
    files: list[CommitFile],
    previous_name: str | None,
    previous_index: int | None,
) -> int | None:
    if not files:
        return None
    if previous_name:
        for index, item in enumerate(files):
            if item.name == previous_name:
                return index
    if previous_index is None:
        return 0
    return max(0, min(previous_index, len(files) - 1))


def _ensure_list_scroll(state: AppState, visible_rows: int) -> None:
    if state.selected_index is None:
        state.list_scroll = 0
        return
    if visible_rows <= 0:
        return
    top = state.list_scroll
    bottom = top + visible_rows - 1
    if state.selected_index < top:
        state.list_scroll = state.selected_index
    elif state.selected_index > bottom:
        state.list_scroll = state.selected_index - visible_rows + 1


def _load_detail_lines(path: Path) -> list[str]:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            lines = [sanitize_ascii(line.rstrip("\r\n")) for line in handle]
    except OSError as exc:
        logger.error("Failed to read %s: %s", path, exc)
        return ["(unreadable)"]
    if not lines:
        return []
    return lines
