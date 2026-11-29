# ADR 0022: Tidying the workspace up when the app quits

- **Status**: accepted (2026-11-28)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0017](0017-page-icons-and-covers.md) (unused images
  deleted when opening a workspace).
- **Implementation**: `Workspace::close` and `PageStore::tidy_up` in the
  core (`workspace/assets.rs`, `storage/sqlite.rs`); the desktop app calls
  it when quitting (`Editor::close_workspace`).

## Context

Images and files no page uses any more were deleted when the app opened a
workspace (ADR 0017), the only moment nothing can be undone. Two problems,
measured on an encrypted database of 272 MB (63 real photos):

- **Opening paid for it.** Deleting a photo takes about 27 ms: SQLCipher
  reads and decrypts its pages to free them. Twenty photos deleted the day
  before made the next launch 0.7 s slower. Atelier aims at an instant
  launch.
- **The file never shrank.** SQLite keeps the space of deleted rows as free
  pages inside the file, reused later but never given back: a 20 MB file
  imported then deleted left `workspace.db` 20 MB larger for good.

## Options

For the space:

1. **`VACUUM`** after deleting: rewrites the whole file (about 5 ms per MB,
   so seconds for a workspace of photos), needs twice its size free on the
   disk, and can't stop halfway.
2. **`auto_vacuum = INCREMENTAL`**, then `PRAGMA incremental_vacuum`:
   gives back only the freed pages (about 15 ms per photo), page by page,
   so it can stop at any time. The mode must be set before the file's first
   write; an older file needs one `VACUUM` to switch.

For the moment:

1. **When opening** (as before): slows the launch.
2. **In the background while the app runs**: competes with saving for the
   database, and undo could still bring a file back.
3. **When quitting**: nothing can be undone any more, and the user is done.

## Decision

Option 2 for the space, option 3 for the moment.

- New database files are made in incremental mode. The tables and the data
  don't change, so the layout version stays (ADR 0009 is not involved): an
  older file is switched once, by one `VACUUM` when it is first tidied up.
- `Workspace::close(self, time_limit)` saves, then tidies up for at most
  `time_limit`: deletes the unused images and files one at a time, then
  gives the free pages back. What it has no time for waits for the next
  closing. It takes the workspace by value: the undo history goes with it,
  so nothing can bring a deleted file back.
- The desktop app, when quitting, hides itself first (quitting feels
  instant), then closes the workspace with 1 second at most, short enough
  that opening the app again right after finds the workspace closed.
- Opening a workspace tidies nothing up any more.
- The decrypted copies written by "Open" on a file block are erased when
  the app quits too, so they don't stay on the disk between sessions.
  Launching still checks for copies a crash left behind: the folder is
  normally gone, so it costs a single check.

## Consequences

- Launching no longer depends on what was deleted before.
- The database file shrinks after deletions, at the next quit.
- Deleting a lot at once (hundreds of photos) takes a few quits to be fully
  tidied up.
- The one-time switch of an older file ignores the time limit: about
  1.4 s for 272 MB, once, while the app is already hidden.
- If the app is killed instead of quitting, nothing is lost: the next quit
  does the work (checked by killing it while it tidies up,
  [ADR 0026](0026-crash-safety.md)).
- Since ADR 0026, a failed save gives the workspace back
  (`CloseError::NotSaved`) instead of dropping its changes, and closing
  leaves only `workspace.db` (with `keys` and `workspace.lock`).
