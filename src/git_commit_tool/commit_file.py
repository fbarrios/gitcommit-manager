"""Commit file metadata and display helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class CommitFile:
    """Metadata for a .gitcommit* file.

    Attributes:
        path: Absolute path to the file.
        name: Basename of the file.
        timestamp: Parsed timestamp from the filename, if available.
        mtime: File modification time.
        preview_line: First non-empty line from the file.
    """

    path: Path
    name: str
    timestamp: datetime | None
    mtime: datetime
    preview_line: str

    @property
    def display_time(self) -> datetime:
        """Return the timestamp used for ordering and display.

        Returns:
            Timestamp from the filename when present, otherwise file mtime.
        """

        return self.timestamp or self.mtime

    def display_row(self) -> str:
        """Return the list panel row text.

        Returns:
            A formatted row with date/time and preview line.
        """

        return f"{self.display_time:%Y-%m-%d %H:%M} - {self.preview_line}"
