# ADR 0005: Undo and redo with page snapshots

- **Status**: accepted (2026-10-30)
- **Revised by**: [ADR 0011](0011-trash.md) (the Bin), [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards are snapshotted whole, like pages), [ADR 0063](0063-who-made-a-change.md) (each step has an actor).
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-core/src/workspace/history.rs`, wired to Cmd+Z and
  Cmd+Shift+Z in the desktop editor (2026-10-30).

## Context

Every editor needs undo (Cmd+Z) and redo (Cmd+Shift+Z). In Atelier an
action can change more than one document: `/page` adds a page block to the
open page *and* creates the sub-page. Undo must bring back the cursor too,
on the right page.

## Options considered

### A. Snapshots: keep each changed page as it was

Each user action is an undo step. The first time the step changes a page,
the workspace keeps a copy of it (or remembers that it didn't exist yet).
Undo puts the copies back.

- ✅ Simple, and can't get out of step with the editing rules: whatever an
  operation does, undo restores exactly what was there.
- ✅ Works for every operation, present and future, with no extra code.
- ⚠️ One copy of the page per step: fine for normal pages, heavy for a page
  of 10,000 blocks (about a millisecond and a megabyte per step).

### B. Inverse operations: record how to undo each operation

Each operation records its opposite ("inserted 'a' at 3" → "delete 3..4").

- ✅ Light in memory, and close to what sync needs (CRDT operations).
- ❌ Every operation needs its exact inverse, written and tested by hand: a
  lot of code and room for bugs, before we even know our final operations.

## Decision

**Option A**, at the workspace level (not per page), so that one step can
change several documents.

- The app calls `Workspace::start_undo_step(caret, kind)` before each user
  action. `EditKind` groups actions as in Notion and macOS: typing is undone
  one word at a time, holding Backspace is one step, anything else is a step
  of its own.
- A step that changes nothing in the end is dropped; a new change after an
  undo makes redo impossible, as in every editor.
- At most 100 steps are kept.
- Changes made outside a step (building the demo pages) can't be undone.

## Consequences

- Undo is tested like the rest of the core: unit tests, and a property test
  that undoing everything gives back the starting workspace and redoing
  everything gives back the latest one.
- Once blocks are a tree (ADR 0004, section 4), steps can copy only the
  blocks they change, which removes the cost on big pages.
- Deleting a page (and its sub-pages, as in Notion) relies on undo for now:
  `Workspace::delete_page` joins the open step like any change. A trash
  comes with storage on disk, when deleted pages must survive quitting the
  app (decided with Alexandre on 2026-10-30). Done in ADR 0011: the app
  moves pages to the trash, and deletes for good only from there.
- Sync (CRDT) will bring its own undo, based on its operations; this history
  may then be replaced by it (`architecture/sync.md`).
