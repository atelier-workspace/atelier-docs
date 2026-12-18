# ADR 0084: A writer of its own for each copy

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0082](0082-storing-documents-in-loro.md) (the Loro
  copies), [ADR 0083](0083-sync-on-the-local-network.md) §3 (this
  device's peer id), [sync](../architecture/sync.md).
- **Revises**: [ADR 0083](0083-sync-on-the-local-network.md) §3: a copy
  is written under this device's peer id XOR a number drawn for that
  copy, not under the device's peer id alone.
- **Implementation**: done (layout 23, 2026-12-18).

## Context

Loro numbers each peer id's changes in a document from zero: `7@1` is
the eighth change of peer 1. A document's copy can be **started again**
on a device that already wrote into it:

- deleted for good, its copy goes; undo brings it back, and its copy is
  written again from scratch;
- a copy that can't be opened is written again from the document.

The new copy numbers this device's changes from zero once more. A device
that holds the old copy then refuses everything it receives for that
document (Loro: "ID 7@1 has been used"), and the two devices never catch
up. A two-device test showed it.

Even with new numbers, a copy started again is a history the other
devices don't know: at the merge, every value it holds loses to the old
ones, written later in their history. The test lost the text typed after
the undo.

## Options

1. **Keep a deleted document's copy in the database.** Its history goes
   on, but "Delete for good" leaves all the content behind.
2. **Empty the copy instead of removing it.** The numbering goes on, but
   a device that edits the document meanwhile sends changes the emptied
   copy keeps refusing.
3. **Save the writing peer id in the database.** A backup restored on
   another computer would bring the same peer id to two devices, what
   ADR 0083 §3 forbids.
4. **A number drawn per copy**, saved next to it, XORed with this
   device's peer id (kept in the keychain); and the copy of a document
   deleted for good **kept in memory** until the workspace closes.

## Decision

Option 4.

- `crdt_snapshots.writer_draw` (layout 23) holds, for each copy, a
  number this device drew at random. It writes the copy under
  `device peer id XOR draw`. A copy without one (received from another
  device, or written before layout 23) draws it at its next write.
- A copy started again draws a new number: its peer id was never used in
  that document, and its numbering may start from zero.
- A backup carries the draws but not the device's peer id: on another
  computer, the XOR gives other peer ids, as ADR 0083 §3 requires.
- The copy of a document deleted for good stays in memory (its saved
  rows and its draw) until the workspace closes. If an undo brings the
  document back, its copy is saved again as it was and goes on: no
  history is started again, nothing is lost at the merge. Nothing is
  left in the database: "Delete for good" still deletes.
- The layout upgrades before 23 write each copy once, under a peer id
  drawn for the upgrade, and keep no removed copy.

## Consequences

- Devices no longer refuse each other's changes because a copy was
  started again; they always catch up.
- A copy started again because it couldn't be read still loses its
  unsynced changes to the other devices' values: rare, and it no longer
  blocks anything.
- A document's list of writers grows by one peer id per copy started
  again: a few bytes.
- The copies of documents deleted for good in a session stay in memory
  until it closes: as big as their saved rows.
