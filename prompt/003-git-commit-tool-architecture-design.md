# Git Commit Tool Architecture Design

## 1. Architecture Overview
The solution is a single-process Python CLI with a TUI front end and a small set of service modules. The core loop is event-driven: read input, update state, redraw. All file and git operations are performed via clearly defined service boundaries so they can be tested in isolation.

## 2. Components
2.1 App Layer
- main: entry point, parses args, invokes repository guard, initializes state and UI.
- app_state: holds all mutable state (files, selection, focus, scrolls, messages).
- controller: maps key events to state transitions and service calls.

2.2 Domain Layer
- commit_file: model for `.gitcommit*` file metadata and display fields.
- discovery: scans repo root, parses timestamps, sorts results.

2.3 Service Layer
- git_repo: repo guard and repo root resolution.
- git_status: runs `git status` and returns lines.
- git_commit: runs `git commit -F <file>` and returns result.
- file_ops: deletes `.gitcommit*` files.

2.4 UI Layer (Textual)
- tui: Textual App/Screen with layout and rendering for panels and footer.
- confirm_view: Textual modal or overlay for commit/delete prompts.

## 3. Data Flow
3.1 Startup
- main -> git_repo.check_work_tree
- main -> git_repo.get_root
- main -> discovery.load(repo_root)
- main -> git_status.load(repo_root)
- main -> tui.run(app_state)

3.2 Interaction Loop
- ui captures key event -> controller.handle_event
- controller updates app_state and/or calls services
- ui redraws with new state

3.3 Commit Flow
- user presses Enter on list item
- confirm_view displayed, user confirms
- controller -> git_commit.run(repo_root, file)
- on success: file_ops.delete(file), discovery.reload, git_status.reload
- on failure: show error message, keep file

3.4 Delete Flow
- user presses Backspace on list item
- confirm_view displayed, user confirms
- controller -> file_ops.delete(file)
- discovery.reload, git_status.reload

## 4. Module Responsibilities
4.1 git_repo
- check_work_tree(): returns bool
- get_root(): returns repo root path or error

4.2 discovery
- list_commit_files(repo_root): returns list[CommitFile]
- parse_timestamp(name): returns datetime or None
- first_non_empty_line(path): returns str

4.3 git_status
- load(repo_root): returns list[str]

4.4 git_commit
- run(repo_root, commit_file): returns (ok, message)

4.5 file_ops
- delete(path): returns (ok, message)

4.6 tui (Textual)
- Compose widgets for list, status, detail, and footer regions.
- Update widget content from app_state on refresh.

4.7 controller
- handle_event(state, key): updates state or triggers service calls
- switch_focus(state)
- move_selection(state, delta)
- scroll_panel(state, delta)

## 5. State Management
5.1 Single Source of Truth
- app_state is the only mutable data structure in the UI loop.
- Services return data; controller applies updates.

5.2 Immutable Inputs
- CommitFile objects are rebuilt on refresh; avoid in-place mutations.

## 6. Error Handling Strategy
6.1 Git Errors
- Display short error messages in footer or transient message area.
- Do not exit the UI on git errors unless repo guard fails.

6.2 File Errors
- If a file disappears, refresh list and clear selection if needed.
- On delete errors, keep selection and show error.

## 7. Testing Approach
7.1 Unit Tests
- parse_timestamp, sorting, and display formatting.
- discovery with temporary files.
- controller transitions for key events.

7.2 Integration Tests
- repo guard against a temporary git repo.
- git_status and git_commit with mocked subprocess calls.

## 8. Dependency Boundaries
- The UI layer does not call subprocess directly.
- Service modules do not import UI modules.
- Controller coordinates service calls and state updates.

## 9. Non-Functional Considerations
- ASCII-only UI strings.
- Responsive layout on resize by recomputing layout each draw.
- Avoid repeated filesystem scans; refresh only on explicit actions.

## 10. Library Choice
- Use Textual as the TUI framework for layout, focus, scrolling, and resize handling.
