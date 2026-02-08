"""Package for the gcmm TUI."""

from __future__ import annotations

import re
from importlib import metadata
from pathlib import Path


def _load_version_from_pyproject() -> str:
    """Load the project version from a nearby pyproject.toml file.

    This is a best-effort fallback for running directly from a source checkout
    without installed package metadata.

    Returns:
        The project version string, or "0.0.0" if unavailable.
    """

    pyproject_path: Path | None = None
    current = Path(__file__).resolve()
    for parent in current.parents:
        candidate = parent / "pyproject.toml"
        if candidate.is_file():
            pyproject_path = candidate
            break
    if pyproject_path is None:
        return "0.0.0"

    try:
        contents = pyproject_path.read_text(encoding="utf-8")
    except OSError:
        return "0.0.0"

    match = re.search(r'^\s*version\s*=\s*"([^"]+)"\s*$', contents, flags=re.M)
    if not match:
        return "0.0.0"
    return match.group(1)


def _load_version() -> str:
    """Load the installed package version.

    Returns:
        The package version as defined by package metadata.
    """

    try:
        return metadata.version("gitcommit-manager")
    except metadata.PackageNotFoundError:
        return _load_version_from_pyproject()


__version__ = _load_version()
