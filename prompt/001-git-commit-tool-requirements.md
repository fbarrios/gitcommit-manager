# Git Commit Tool Requirements

## Goal
Provide a Python CLI named `git-commit-tool` that helps browse, commit, and delete `.gitcommit*` files via a text UI.

## Scope
- The tool is a local, offline TUI.
- It must only operate inside a Git repository.
- It must not modify `.gitcommit*` file contents.

## Functional Requirements

### 1. Repository Guard
- On launch, check whether the current working directory is inside a Git work tree.
- If not inside a Git repo, print a short message and exit with a non-zero status.
- When inside a repo, the tool should operate relative to the repository root.

### 2. TUI Layout
- The UI is split into four panels:
  1. Upper-left: `.gitcommit*` file list.
  2. Lower-left (one-third of the left side height): `git status` output.
  3. Right side: selected file name and contents.
  4. Footer: key help for the focused panel; version number on the far right.
- The left side is stacked vertically (upper list, lower status). The right side occupies the remaining width.
- The footer spans the full width at the bottom.

### 3. Focus and Navigation
- `Tab` cycles focus among the first three panels only.
- The focused panel should be visually highlighted.
- Provide a global quit key (for example, `q`) to exit the tool cleanly.

### 4. Commit File List Panel (Upper-Left)
- Discover commit files in the repository root whose basename starts with `.gitcommit`.
- Sort files by timestamp parsed from the filename when possible; otherwise, fall back to file mtime.
- Display each row as `YYYY-MM-DD HH:MM - first line`, where:
  - The date/time is derived from the filename timestamp when available (use the first 12 or 14 digits).
  - The first line is the first non-empty line of the file, trimmed of trailing whitespace.
- If no files are present, show a message (for example, `No .gitcommit files found`) and disable selection movement.
- When focused:
  - `Up`/`Down` move the selection when files exist.
  - `Enter` opens a confirmation prompt to commit using the selected file.
  - `Backspace` opens a confirmation prompt to delete the selected file.

#### 4.1 Commit Confirmation
- The confirmation view must allow canceling (for example, `Esc` or `Back`) without changes.
- On confirm, execute `git commit -F <file>` from the repository root.
- Delete the `.gitcommit*` file if succesfully commited.
- Show a brief success or error message, then refresh the list and status panels.

#### 4.2 Delete Confirmation
- The confirmation view must allow canceling without changes.
- On confirm, delete the file from disk.
- Refresh the list and detail panels after deletion.

### 5. Status Panel (Lower-Left)
- Render `git status` output captured from the repository root.
- Allow vertical scrolling with `Up`/`Down` when focused.
- Refresh after commit or deletion actions.

### 6. Detail Panel (Right)
- Show the selected commit file name on top, then its full content.
- If no file is selected or none exist, show a placeholder message.
- Update content when selection changes.

### 7. Footer
- Display panel-specific key help based on focus.
- Display the tool version on the far right (for example, `v0.1.0`).

## Non-Functional Requirements
- Python-only implementation.
- All UI text should be ASCII.
- The tool should handle terminal resizes gracefully.
