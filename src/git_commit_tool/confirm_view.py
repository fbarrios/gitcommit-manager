"""Confirmation modal for commit and delete actions."""

from __future__ import annotations

from textual import events
from textual.app import ComposeResult
from textual.containers import Container
from textual.screen import ModalScreen
from textual.widgets import Static


class ConfirmScreen(ModalScreen[bool]):
    """Modal screen to confirm commit or delete actions."""

    DEFAULT_CSS = """
    ConfirmScreen {
        align: center middle;
    }

    #confirm_dialog {
        width: 60%;
        max-width: 80;
        min-width: 30;
        height: auto;
        padding: 1 2;
        border: ascii white;
    }

    #confirm_text {
        content-align: center middle;
    }
    """

    def __init__(self, title: str, prompt: str) -> None:
        """Initialize the confirmation screen.

        Args:
            title: Title shown in the dialog border.
            prompt: Prompt text shown in the dialog body.
        """

        super().__init__()
        self._title = title
        self._prompt = prompt

    def compose(self) -> ComposeResult:
        """Compose the dialog content."""

        dialog = Container(Static(self._prompt, id="confirm_text"), id="confirm_dialog")
        dialog.styles.border = ("ascii", "white")
        dialog.border_title = self._title
        yield dialog

    def on_key(self, event: events.Key) -> None:
        """Handle confirmation input keys.

        Args:
            event: Key event from Textual.
        """

        key = event.key.lower()
        if key in {"y", "enter"}:
            event.stop()
            self.dismiss(True)
        elif key in {"n", "escape"}:
            event.stop()
            self.dismiss(False)
        elif key == "q":
            event.stop()
            self.app.exit()


class MessageScreen(ModalScreen[None]):
    """Modal screen to display a message."""

    DEFAULT_CSS = """
    MessageScreen {
        align: center middle;
    }

    #message_dialog {
        width: 70%;
        max-width: 90;
        min-width: 40;
        height: auto;
        padding: 1 2;
        border: ascii white;
    }

    #message_text {
        content-align: left top;
    }

    #message_hint {
        margin-top: 1;
        content-align: center middle;
    }
    """

    def __init__(self, title: str, message: str) -> None:
        """Initialize the message screen.

        Args:
            title: Title shown in the dialog border.
            message: Message text shown in the dialog body.
        """

        super().__init__()
        self._title = title
        self._message = message

    def compose(self) -> ComposeResult:
        """Compose the dialog content."""

        dialog = Container(
            Static(self._message, id="message_text"),
            Static("Press any key to close", id="message_hint"),
            id="message_dialog",
        )
        dialog.styles.border = ("ascii", "white")
        dialog.border_title = self._title
        yield dialog

    def on_key(self, event: events.Key) -> None:
        """Handle message dismissal input keys.

        Args:
            event: Key event from Textual.
        """

        if event.key.lower() == "q":
            event.stop()
            self.app.exit()
        else:
            event.stop()
            self.dismiss(None)
