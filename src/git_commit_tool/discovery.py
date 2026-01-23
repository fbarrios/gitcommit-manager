"""Discover and parse .gitcommit files in a repository root."""

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path

from git_commit_tool.commit_file import CommitFile

logger = logging.getLogger(__name__)

_TIMESTAMP_PATTERN = re.compile(r"^\.gitcommit")


def parse_timestamp(name: str) -> datetime | None:
    """Parse a timestamp from a .gitcommit filename.

    Args:
        name: The file basename.

    Returns:
        Parsed datetime if present and valid, otherwise None.
    """

    if not _TIMESTAMP_PATTERN.match(name):
        return None
    suffix = name[len(".gitcommit") :]
    match = re.search(r"(\\d{14})", suffix) or re.search(r"(\\d{12})", suffix)
    if not match:
        return None
    digits = match.group(1)
    time_format = "%Y%m%d%H%M%S" if len(digits) == 14 else "%Y%m%d%H%M"
    try:
        return datetime.strptime(digits, time_format)
    except ValueError:
        return None


def sanitize_ascii(value: str) -> str:
    """Replace non-ASCII characters with '?'.

    Args:
        value: Input text.

    Returns:
        ASCII-only text.
    """

    return "".join(ch if ord(ch) < 128 else "?" for ch in value)


def first_non_empty_line(path: Path) -> str:
    """Return the first non-empty line from a file.

    Args:
        path: Path to the file.

    Returns:
        First non-empty line without trailing whitespace. Returns "(empty)"
        if no content is found or "(unreadable)" on read errors.
    """

    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if line.strip():
                    return sanitize_ascii(line.rstrip())
    except OSError as exc:
        logger.error("Failed to read %s: %s", path, exc)
        return "(unreadable)"
    return "(empty)"


def list_commit_files(repo_root: Path) -> list[CommitFile]:
    """Discover .gitcommit files in the repository root.

    Args:
        repo_root: Path to the repository root.

    Returns:
        List of CommitFile objects sorted by display time descending.
    """

    entries = sorted(repo_root.iterdir(), key=lambda path: path.name)
    commit_files: list[CommitFile] = []
    for entry in entries:
        if not entry.is_file():
            continue
        if not entry.name.startswith(".gitcommit"):
            continue
        timestamp = parse_timestamp(entry.name)
        mtime = datetime.fromtimestamp(entry.stat().st_mtime)
        preview = first_non_empty_line(entry)
        commit_files.append(
            CommitFile(
                path=entry,
                name=entry.name,
                timestamp=timestamp,
                mtime=mtime,
                preview_line=preview,
            )
        )
    commit_files.sort(key=lambda item: item.display_time, reverse=True)
    return commit_files
