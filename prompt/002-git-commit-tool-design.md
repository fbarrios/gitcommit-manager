# Git Commit Tool Design

## 1. Overview
Design a Python-only TUI CLI named `git-commit-tool` that manages `.gitcommit*` files in a Git repo root. The tool provides a 3-panel workspace plus footer and supports review, commit, and delete flows without modifying file contents.

## 2. Goals and Non-Goals
2.1 Goals
- Operate only inside a Git work tree.
- Discover and render `.gitcommit*` files from repo root.
- Provide commit and delete confirmations.
- Keep UI responsive and ASCII-only.

2.2 Non-Goals
- Editing commit messages.
- Managing `.gitcommit*` files outside repo root.
- Network access or external services.

## 3. User Experience
3.1 Layout
- Left column (1/3 width): list panel on top, git status panel on bottom.
- Right column (2/3 width): detail panel for selected file.
- Footer at bottom: key help for focused panel; version on far right.

3.2 Focus and Navigation
- Focus cycles among list, status, and detail panels via Tab.
- Focused panel is visually highlighted.
- Global quit key exits cleanly.

3.3 List Panel Behavior
- Each row: `YYYY-MM-DD HH:MM - first line`.
- Date/time from filename timestamp when valid; else file mtime.
- First line is first non-empty line, trimmed of trailing whitespace.
- Up/Down moves selection when items exist.
- Enter triggers commit confirmation.
- Backspace triggers delete confirmation.

3.4 Status Panel Behavior
- Renders `git status` from repo root.
- Up/Down scrolls output when focused.
- Refreshes after commit or delete.

3.5 Detail Panel Behavior
- Shows selected file name then full contents.
- Placeholder when no selection or no files.
- Updates on selection change.

3.6 Confirmation Views
- Modal overlay or full-panel prompt with confirm/cancel options.
- Commit confirm runs `git commit -F <file>` at repo root.
- On success, delete the file and show a brief success message.
- On failure, show error message and keep file.
- Delete confirm removes file, then refresh list/detail/status.

## 4. Data Model
4.1 CommitFile
- path: absolute path in repo root
- name: basename
- timestamp: optional parsed datetime from filename
- mtime: file mtime fallback
- display_time: timestamp if valid else mtime
- preview_line: first non-empty line

4.2 AppState
- repo_root: path
- files: list[CommitFile]
- selected_index: int or None
- focus: enum(list, status, detail, confirm)
- status_lines: list[str]
- status_scroll: int
- detail_scroll: int
- message: transient success/error text
- version: string

## 5. File Discovery and Ordering
5.1 Discovery
- List repo root entries where basename starts with `.gitcommit`.
- Ignore directories and non-regular files.

5.2 Timestamp Parsing
- After `.gitcommit`, read first 12 or 14 digits.
- If 12 digits: parse as `YYYYMMDDHHMM`.
- If 14 digits: parse as `YYYYMMDDHHMMSS`.
- Invalid parse yields no timestamp.

5.3 Sorting
- Sort by display_time descending (newest first).
- Use stable ordering to avoid churn for equal times.

## 6. Git Integration
6.1 Repository Guard
- On startup, check `git rev-parse --is-inside-work-tree`.
- If not inside a repo, print a short message and exit non-zero.
- If inside, resolve repo root via `git rev-parse --show-toplevel`.

6.2 Status
- Run `git status --short` or default `git status` at repo root.
- Capture stdout as text, split into lines.

6.3 Commit
- Execute `git commit -F <file>` at repo root.
- Capture exit status and stderr.
- On success, delete the `.gitcommit*` file.

## 7. TUI Architecture
7.1 Framework
- Use the Textual TUI library for layout, focus management, scrolling, and resize handling.
- Maintain a single event loop with key handling and repaint.

7.2 Rendering Strategy
- Compute layout based on terminal size each redraw.
- Left column width = max(30, floor(total_width / 3)).
- Ensure footer height = 1.
- Highlight focused panel border or title.

7.3 Scrolling
- List panel uses selection index and top offset.
- Status and detail panels track scroll offsets.

7.4 Resize Handling
- On terminal resize, recompute layout and visible ranges.
- Keep selection index stable.

## 8. Error Handling and Messages
8.1 No Files
- Show placeholder in list and detail panels.
- Disable selection movement.

8.2 Git Errors
- Show short error message in footer or transient message area.
- Keep UI responsive after error.

8.3 File Errors
- If file disappears, refresh list and clear selection when needed.

## 9. Performance
- Load file list and preview lines on refresh.
- Defer full file content read to selection change.
- Avoid per-frame filesystem scans; refresh after explicit actions.
- Target responsiveness with 200+ files.

## 10. Testing Strategy
- Unit tests for timestamp parsing and sorting.
- Integration tests for discovery in temp repo.
- Mock git command failures for error paths.

## 11. Versioning
- Hardcode version string (e.g., `v0.1.0`) displayed in footer.
