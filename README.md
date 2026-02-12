# gitcommit-manager

`gitcommit-manager` (`gcmm`) is a local, offline Python TUI for reviewing, committing, and deleting `.gitcommit*` message files in a Git repository.

## What it does

- Runs only inside a Git work tree and operates relative to the repo root.
- Discovers `.gitcommit*` files in the repo root (no subdirectories).
- Shows a 3-panel workspace (list, `git status`, detail) plus a footer with key help and version.
- Commits using `git commit -F <file>` and deletes the message file on success.
- Deletes message files from disk via an explicit confirmation flow.
- Does not edit or modify `.gitcommit*` contents.

## Requirements

- Python 3.10+
- Git available on `PATH`
- Optional: [`uv`](https://github.com/astral-sh/uv) for running/installing without managing a venv manually

## Run (development, with `uv`)

From this repo:

```bash
uv run -- gcmm
```

## Install / update (with `uv tool`)

From this repo:

```bash
uv tool install -e .
```

Then run `gcmm` from anywhere.

## Install (development / editable, with `pip`)

From this repo:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Run (after install)

Run from anywhere inside a Git repository:

```bash
gcmm
```

If you run it outside a Git repo, it prints an error and exits non-zero.

## Creating `.gitcommit*` files

Create message files in the repository root with names that start with `.gitcommit`.

- Recommended: `.gitcommit-YYYYMMDDHHMMSS` (for example, `.gitcommit-20260207123045`)
- The UI display time is parsed from the first 12 or 14 digits after `.gitcommit` when present; otherwise it falls back to file mtime.
- Each list row shows `YYYY-MM-DD HH:MM - <first non-empty line>`.

## Key bindings

Global:

- `q` / `Ctrl+C`: quit
- `Esc`: quit (main screen only)
- `Tab`: cycle focus across panels (list -> status -> detail)

List panel (when focused):

- `Up` / `Down`: move selection
- `Enter`: commit selected file (confirmation)
- `Backspace`: delete selected file (confirmation)

Status panel (when focused):

- `Up` / `Down`: scroll

Detail panel (when focused):

- `Up` / `Down`: scroll

Confirm dialogs:

- `y` / `Enter`: confirm
- `n` / `Esc`: cancel

## Notes and limitations

- Only `.gitcommit*` files in the repository root are managed.
- The UI is ASCII-only by design.
- Git errors are shown as messages; failed commits do not delete the `.gitcommit*` file.
