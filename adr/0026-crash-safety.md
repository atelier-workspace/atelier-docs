# ADR 0026: Crash safety

- **Status**: accepted (2026-11-29).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0003](0003-encrypted-local-database.md),
  [ADR 0007](0007-saving-pages.md) (saving, the lock),
  [ADR 0022](0022-tidying-up-when-the-app-quits.md) (closing),
  [ADR 0024](0024-importing-from-notion.md) (the import).

## Context

Alexandre's goal: after a crash, Atelier always finds the last state from
before the crash, a word or two short at most (the app saves 1 second
after the last change), without losing or damaging anything.

What already protected the data:

- every save is **one SQLite transaction** (`Workspace::save_changes`),
  in write-ahead-log mode: all of it reaches the file, or none of it;
- images and files are **inside the database** (`assets` table), so they
  share those transactions;
- a failed save keeps the changes in memory, and the next change tries
  again;
- **one app per workspace**, through the OS lock on `workspace.lock`;
- an import adds its pages in one step at its end (`ImportJob::finish`).

Nothing tested any of it against a real crash.

## Decision

### Crash tests

`atelier-core/tests/crash.rs` runs the test program again as a child
process, which saves, closes or imports, and **kills it** (SIGKILL: nothing
of the app runs any more) at chosen or random moments (a fixed seed, so a
failure can be replayed). Then the workspace is opened again and checked:
the database file (`SqlitePageStore::check_integrity`, SQLite's own check),
`Workspace::validate`, and the content, which must be **exactly** what one
save wrote, never older than the last save the child reported.

| Scenario | Killed | What must hold |
|---|---|---|
| Typing | 16 times in a row, half of them while a file of 1 to 3 MB is being written | Exactly the lines and files of one save; every file whole |
| Closing | While closing deletes unused files and gives their space back | Nothing of the pages lost; the next closing finishes the work |
| Importing (Notion) | At a random moment of the import | All of the import or none of it; files of a stopped import go at the next closing |
| Two apps | The app holding the workspace | The second app is refused while the first runs (another process, or the same one); a killed app leaves no lock |

The tests were checked against a broken setting: without SQLite's journal
(`journal_mode = OFF`), three of them fail at once.

A property test joins them (`tests/properties.rs`): after **any** sequence
of operations with saves along the way, a workspace dropped without saving
opens again exactly as its last save left it, images included. The random
operations now also copy and paste blocks through the clipboard's text,
drag blocks, and add images. 5,000 sequences per property found nothing.

### Fixes

- **Closing never loses a change.** `Workspace::close` gave up when its
  save failed (a full disk), and the workspace was dropped with its
  changes. It now returns `CloseError::NotSaved` with the workspace, so
  the app can try again; the desktop app tries once more, then logs the
  error and keeps the workspace. A failed tidy-up is
  `CloseError::NotTidiedUp`: everything was saved.
- **Quitting leaves only `workspace.db`.** The image reader (ADR 0021) has
  its own read-only connection, which closed last; only a connection that
  may write deletes the write-ahead log and its shared memory, so
  `workspace.db-wal` (empty) and `workspace.db-shm` stayed after every
  session that showed an image. The store now closes the reader's
  connection first; reading an image after closing fails instead of
  opening it again.
- **Renames reach the disk in order.** The keys file and the encryption of
  an old plain database are written to a temporary file, then renamed. The
  temporary file is now forced to the disk before the rename (else a power
  cut could leave an empty keys file), and the folder after it.

### What stays in the folder after quitting

```
workspace.db      everything
keys              the workspace id and key check
workspace.lock    always there: only the OS lock on it matters
```

`workspace.lock` is never deleted, on purpose: deleting it would let two
apps each lock a different file of the same name. `workspace.db-wal` and
`workspace.db-shm` exist while the app runs, and after a crash, until the
next launch replays them: they must stay next to the database (copying a
workspace while the app runs still needs them, ADR 0007).

## Durability against power cuts

A killed app loses nothing it saved: the data is in the OS's memory, which
writes it to the disk anyway. A **power cut** or a kernel panic is
different. With `synchronous = NORMAL`, a save doesn't wait for the disk,
and on macOS `fsync` doesn't even empty the disk's own cache: SQLite needs
`PRAGMA fullfsync` for that. Measured on 2026-11-29 (Mac of Alexandre,
SQLCipher, one save of 20 KB):

| Setting | Each save | Power cut |
|---|---|---|
| `NORMAL` (today) | 0.14 ms | The last saves may be lost; the order of writes on the disk isn't guaranteed either |
| `NORMAL` + `fullfsync` | 0.14 ms (11 ms at a checkpoint, every ~4 MB written) | The last saves since the last checkpoint may be lost, the file stays sound |
| `FULL` | 0.17 ms | Like `NORMAL` on macOS (the disk's cache isn't emptied) |
| `FULL` + `fullfsync` | **4 ms** (6 ms at worst) | Every save reported is on the disk |

Decided by Alexandre (2026-11-29): **`NORMAL` stays**. The app is light by
design and saves all the time; a power cut is rare, and it would cost the
last saves, not the workspace's history. `FULL` + `fullfsync` was proposed
(4 ms per save, every reported save on the disk) and set aside.

Open point: `NORMAL` + `fullfsync` costs nothing per save (only at a
checkpoint) and guarantees the order of writes at checkpoints, which keeps
the file sound after a power cut. To reconsider if a damaged file is ever
seen after a power cut. A power cut can't be simulated by a test.

## Consequences

- `scripts/check.sh` in the core runs the crash tests (about 5 seconds).
- A power cut may cost the last saves (see above).
- `CloseError` is new in the core's API; the desktop app handles it.
- `SqlitePageStore::check_integrity` can back a "Check the workspace"
  command later.
- Not covered: a disk that returns wrong bytes (SQLCipher refuses a page
  whose check fails: reported as damaged, not repaired), and a full disk
  during a save (the save fails and the changes stay in memory: tested
  with a store made to fail).
