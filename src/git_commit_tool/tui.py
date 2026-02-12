"""Textual UI implementation for git-commit-tool."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Callable

from rich.console import Group, RenderableType
from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Static

from git_commit_tool.app_state import AppState, FocusArea
from git_commit_tool.confirm_view import ConfirmScreen, MessageScreen
from git_commit_tool.controller import (
    build_detail_lines,
    clear_message,
    commit_selected,
    delete_selected,
    move_selection,
    scroll_detail,
    scroll_status,
    switch_focus,
)


class PanelWidget(Static):
    """Panel widget with ASCII borders and focus styling."""

    def __init__(self, title: str, panel_id: str) -> None:
        """Initialize the panel widget.

        Args:
            title: Panel title string.
            panel_id: Textual widget id.
        """

        super().__init__(id=panel_id)
        self._title = title
        self.can_focus = True
        self.styles.border = ("ascii", "white")
        self.styles.padding = (0, 1)
        self.border_title = title

    def set_lines(self, lines: Sequence[RenderableType]) -> None:
        """Update the panel content.

        Args:
            lines: Lines to render.
        """

        self.update(Group(*lines))

    def set_focused(self, focused: bool) -> None:
        """Apply focus styling to the panel.

        Args:
            focused: Whether the panel is focused.
        """

        if focused:
            self.border_title = f"[FOCUS] {self._title}"
            self.styles.border = ("double", "cyan")
            self.styles.border_style = "bold bright_cyan"
        else:
            self.border_title = self._title
            self.styles.border = ("ascii", "white")
            self.styles.border_style = "white"


class FooterWidget(Static):
    """Footer widget that shows key help and version."""

    def update_text(self, text: str) -> None:
        """Update the footer content.

        Args:
            text: Text to render.
        """

        self.update(text)


class GitCommitToolApp(App[None]):
    """Textual application for managing .gitcommit files."""

    DEFAULT_CSS = """
    #root {
        height: 100%;
        width: 100%;
    }

    #main {
        height: 1fr;
        width: 100%;
    }

    #left {
        height: 1fr;
    }

    #list_panel {
        height: 1fr;
    }

    #status_panel {
        height: 1fr;
    }

    #detail_panel {
        height: 1fr;
    }

    #footer {
        height: 1;
        padding: 0 1;
    }
    """

    def __init__(self, state: AppState) -> None:
        """Initialize the application.

        Args:
            state: Initial application state.
        """

        super().__init__()
        self.state = state
        self.list_panel = PanelWidget("Commits", "list_panel")
        self.status_panel = PanelWidget("Status", "status_panel")
        self.detail_panel = PanelWidget("Detail", "detail_panel")
        self.footer = FooterWidget(id="footer")
        self._left_container: Vertical | None = None
        self._focus_before_confirm: FocusArea | None = None

    def compose(self) -> ComposeResult:
        """Compose the UI layout."""

        with Container(id="root"):
            with Horizontal(id="main"):
                with Vertical(id="left"):
                    yield self.list_panel
                    yield self.status_panel
                yield self.detail_panel
            yield self.footer

    def on_mount(self) -> None:
        """Finalize layout after mounting."""

        self._left_container = self.query_one("#left", Vertical)
        self._apply_focus()
        self.set_focus(self.list_panel)
        self.call_after_refresh(self._sync_layout)

    def _sync_layout(self) -> None:
        """Refresh layout-dependent state after the first render."""

        self._update_left_width()
        self._refresh_panels()

    def on_resize(self, event: events.Resize) -> None:
        """Handle terminal resize events.

        Args:
            event: Resize event from Textual.
        """

        self._update_left_width()
        self._refresh_panels()

    def on_key(self, event: events.Key) -> None:
        """Handle key events for navigation and actions.

        Args:
            event: Key event from Textual.
        """

        key = event.key
        if key == "escape" and not isinstance(self.screen, ModalScreen):
            self.exit()
            return
        if key in {"q", "ctrl+c"}:
            self.exit()
            return
        if key == "tab":
            clear_message(self.state)
            switch_focus(self.state)
            self._apply_focus()
            self._refresh_panels()
            return
        if key in {"up", "down"}:
            clear_message(self.state)
            delta = -1 if key == "up" else 1
            if self.state.focus == FocusArea.LIST:
                move_selection(self.state, delta, self._list_height())
            elif self.state.focus == FocusArea.STATUS:
                scroll_status(self.state, delta, self._status_height())
            elif self.state.focus == FocusArea.DETAIL:
                scroll_detail(self.state, delta, self._detail_height())
            self._refresh_panels()
            return
        if key == "enter" and self.state.focus == FocusArea.LIST:
            if not self._has_list_selection():
                return
            self._confirm_action(
                "Commit", "Commit selected file? (y/n)", self._on_commit_result
            )
            return
        if key == "backspace" and self.state.focus == FocusArea.LIST:
            if not self._has_list_selection():
                return
            self._confirm_action(
                "Delete", "Delete selected file? (y/n)", self._on_delete_result
            )
            return

    def _confirm_action(
        self,
        title: str,
        prompt: str,
        handler: Callable[[bool], None],
    ) -> None:
        self._focus_before_confirm = self.state.focus
        self.state.focus = FocusArea.CONFIRM
        self._apply_focus()
        self.push_screen(ConfirmScreen(title, prompt), handler)

    def _on_commit_result(self, confirmed: bool) -> None:
        self.state.focus = self._focus_before_confirm or FocusArea.LIST
        error_message = None
        if confirmed:
            error_message = commit_selected(self.state)
        self._apply_focus()
        self._refresh_panels()
        if error_message:
            self.push_screen(MessageScreen("Commit failed", error_message))

    def _on_delete_result(self, confirmed: bool) -> None:
        self.state.focus = self._focus_before_confirm or FocusArea.LIST
        if confirmed:
            delete_selected(self.state)
        self._apply_focus()
        self._refresh_panels()

    def _apply_focus(self) -> None:
        if self.state.focus == FocusArea.LIST:
            self.set_focus(self.list_panel)
        elif self.state.focus == FocusArea.STATUS:
            self.set_focus(self.status_panel)
        elif self.state.focus == FocusArea.DETAIL:
            self.set_focus(self.detail_panel)
        self._update_focus_styles()

    def _update_left_width(self) -> None:
        if not self._left_container:
            return
        width = max(30, self.size.width // 3)
        self._left_container.styles.width = width

    def _refresh_panels(self) -> None:
        self._clamp_scrolls()
        self.list_panel.set_lines(self._render_list_lines())
        self.status_panel.set_lines(self._render_status_lines())
        self.detail_panel.set_lines(self._render_detail_lines())
        self.footer.update_text(self._render_footer())

    def _update_focus_styles(self) -> None:
        self.list_panel.set_focused(self.state.focus == FocusArea.LIST)
        self.status_panel.set_focused(self.state.focus == FocusArea.STATUS)
        self.detail_panel.set_focused(self.state.focus == FocusArea.DETAIL)

    def _list_height(self) -> int:
        return max(1, self.list_panel.content_size.height)

    def _status_height(self) -> int:
        return max(1, self.status_panel.content_size.height)

    def _detail_height(self) -> int:
        return max(1, self.detail_panel.content_size.height)

    def _clamp_scrolls(self) -> None:
        list_height = self._list_height()
        if not self.state.files or self.state.selected_index is None:
            self.state.list_scroll = 0
        else:
            max_scroll = max(0, len(self.state.files) - list_height)
            self.state.list_scroll = max(0, min(self.state.list_scroll, max_scroll))
            if self.state.selected_index < self.state.list_scroll:
                self.state.list_scroll = self.state.selected_index
            elif self.state.selected_index >= self.state.list_scroll + list_height:
                self.state.list_scroll = (
                    self.state.selected_index - list_height + 1
                )
        status_height = self._status_height()
        if self.state.status_lines:
            max_status = max(0, len(self.state.status_lines) - status_height)
            self.state.status_scroll = max(
                0, min(self.state.status_scroll, max_status)
            )
        detail_height = self._detail_height()
        detail_lines = build_detail_lines(self.state)
        max_detail = max(0, len(detail_lines) - detail_height)
        self.state.detail_scroll = max(0, min(self.state.detail_scroll, max_detail))

    def _render_list_lines(self) -> list[str]:
        if not self.state.files:
            return ["(no .gitcommit files)"]
        width = max(1, self.list_panel.content_size.width)
        start = self.state.list_scroll
        end = start + self._list_height()
        lines: list[str] = []
        for index in range(start, min(end, len(self.state.files))):
            item = self.state.files[index]
            prefix = ">" if index == self.state.selected_index else " "
            line = f"{prefix} {item.display_row()}"
            lines.append(self._truncate(line, width))
        return lines

    def _render_status_lines(self) -> list[RenderableType]:
        if not self.state.status_lines:
            return ["(no status)"]
        width = max(1, self.status_panel.content_size.width)
        start = self.state.status_scroll
        end = start + self._status_height()
        lines: list[RenderableType] = []
        for line in self.state.status_lines[start:end]:
            styled = Text.from_ansi(line)
            styled.truncate(width, overflow="ellipsis")
            lines.append(styled)
        return lines or ["(no status)"]

    def _render_detail_lines(self) -> list[str]:
        lines = build_detail_lines(self.state)
        width = max(1, self.detail_panel.content_size.width)
        start = self.state.detail_scroll
        end = start + self._detail_height()
        return [self._truncate(line, width) for line in lines[start:end]]

    def _render_footer(self) -> str:
        width = max(1, self.footer.content_size.width)
        help_text = self._help_text()
        if self.state.message:
            left_text = f"{self.state.message}  {help_text}"
        else:
            left_text = help_text
        return self._format_footer(left_text, self.state.version, width)

    def _help_text(self) -> str:
        if self.state.focus == FocusArea.LIST:
            if not self._has_list_selection():
                return "Tab focus  q/Esc quit"
            return (
                "Up/Down move  Enter commit  Backspace delete  Tab focus  q/Esc quit"
            )
        if self.state.focus == FocusArea.STATUS:
            return "Up/Down scroll  Tab focus  q/Esc quit"
        if self.state.focus == FocusArea.DETAIL:
            return "Up/Down scroll  Tab focus  q/Esc quit"
        return "Tab focus  q/Esc quit"

    def _has_list_selection(self) -> bool:
        return bool(self.state.files) and self.state.selected_index is not None

    @staticmethod
    def _format_footer(left_text: str, right_text: str, width: int) -> str:
        if width <= 0:
            return left_text
        total_len = len(left_text) + len(right_text)
        if total_len + 1 > width:
            available = max(1, width - len(right_text) - 1)
            left_text = GitCommitToolApp._truncate(left_text, available)
        spacing = max(1, width - len(left_text) - len(right_text))
        return f"{left_text}{' ' * spacing}{right_text}"

    @staticmethod
    def _truncate(line: str, width: int) -> str:
        if width <= 0:
            return ""
        if len(line) <= width:
            return line
        if width <= 3:
            return line[:width]
        return f"{line[: width - 3]}..."
