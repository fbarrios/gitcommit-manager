"""File operations for the TUI."""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def delete(path: Path) -> tuple[bool, str]:
    """Delete a file on disk.

    Args:
        path: Path to delete.

    Returns:
        Tuple of (ok, message) describing the result.
    """

    try:
        path.unlink()
    except FileNotFoundError:
        message = "file not found"
        logger.error("delete failed: %s", path)
        return False, message
    except OSError as exc:
        message = f"delete failed: {exc}"
        logger.error("delete failed: %s", message)
        return False, message
    return True, "deleted"
