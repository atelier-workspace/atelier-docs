# ADR 0082: Storing documents in Loro, for sync

- **Status**: accepted (2026-12-17)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0081](0081-sync-first-choices.md) (merging by block,
  local-only content, the local network first),
  [ADR 0004](0004-pages-and-block-tree.md) (blocks with stable ids),
  [ADR 0005](0005-undo-with-page-snapshots.md) (undo),
  [ADR 0007](0007-saving-pages.md) (saving whole documents),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (upgrades),
  [ADR 0041](0041-repairing-a-page-as-it-opens.md) (repairing a page),
  [ADR 0079](0079-page-history.md) (page history).
- **Revised by**: [ADR 0083](0083-sync-on-the-local-network.md) (§9:
  this device's Loro peer id is kept in the keychain, not in `meta`).
- **Will revise**, once accepted: ADR 0005 (how an undo is written),
  ADR 0007 (what a save writes), ADR 0068 (strokes are no longer kept by
  tiles).
- **Implementation**: not started. The measures come from the throwaway
  prototype `sync-prototype/` (next to the repositories, 2026-12-17).

## Context

Today a save writes each changed document whole, as versioned bytes
(`page_content`, `page_properties_values`, `whiteboard_strokes`), and the
index (`pages`) next to it. Two devices that change the same page can only
keep one of the two pages: sync needs to record and exchange **changes**,
and merge them the same way on every device (a CRDT).

The prototype compared Loro and Automerge on documents shaped like ours,
each modelled as an ordered list of ids plus one whole value per item
(merging by block, ADR 0081):

| | Loro | Automerge | Today |
|---|---|---|---|
| Opening a page of 10,000 blocks | 6 ms | 46 ms | 1 ms |
| Opening a board of 20,000 strokes (budget 50 ms) | 18 ms | 82 ms | 4 ms |
| Opening a database of 1,000 rows × 10 properties | 4 ms | 31 ms | 0.6 ms |
| A save's packet (one block changed) | ~250 B | ~250 B | the whole document |
| The board on disk | 12.8 MB, 6.5 MB compacted | 3.8 MB | 7 MB |
| 3 devices, 300 random changes, 40 runs | all the same | all the same | |
| Blocks duplicated by concurrent moves | 0 | 80 | |

Automerge's lists have no move: a move is a delete and an insert, so two
devices moving the same block make two copies of it. With its opening
times above the budget, it is set aside.

## Decision

### 1. Loro, a new dependency

[Loro](https://github.com/loro-dev/loro) (`loro` 1.21, MIT licence), in
`atelier-core` only. It brings the movable list (blocks, rows, elements in
order), the map with one winner per key (one value per item), the movable
tree (the documents' tree), version vectors (what each device has seen) and
compaction. Loro is young and made by a small team: everything Atelier
does with it goes through one module of the core (`sync/` or `crdt/`), so
it could be replaced without touching the rest.

### 2. One Loro document per Atelier document, plus one for the workspace

- **Each page, database and whiteboard is a Loro document of its own.**
  Opening a page reads only its own; a local-only document is simply never
  sent; compacting is done document by document.
- **One workspace document** holds the tree of documents (Loro's movable
  tree: parent and place among the siblings), each document's title, kind,
  icon, cover, Bin date and sync setting, the workspace's name and the
  favourites.
- Rejected: **one Loro document for the whole workspace** (simplest to
  send, but opening the workspace would read every page; a local-only page
  could not be kept out).

What each Loro document holds:

| Atelier document | Order (movable list) | Values (map, one winner per key) |
|---|---|---|
| Page | block ids | one value per block: kind, text, styles, depth… (postcard, as today) |
| Database | row ids | one value per property and per view (the schema) |
| Database row | its block ids | one value per block, and one per property value |
| Whiteboard | element ids, in z order | one value per element, one per stroke |

A database row is a page: its property values live in its own document,
one value per property, so two devices changing two cells of a row keep
both.

### 3. The core's model stays; the CRDT sits behind the store

The editor keeps working on `Page`, `Database` and `Whiteboard` as today;
`Workspace::edit_page` does not change.

- **Saving** (still a second after the last change): the store compares the
  document with what it last wrote, item by item (ids are stable), and
  turns the difference into Loro changes: a value replaced, an item
  inserted, removed or moved. One save is one Loro commit.
- **A change from another device** updates the Loro document, then the
  `Page` is read again from it and the editor redraws, keeping the caret on
  its block.
- **Reading a document repairs it without writing** (ADR 0041): a merge can
  leave a block deeper than its parent allows (4 times in 40 prototype
  runs). The repair is computed on every device the same way and is written
  only if the user then edits the block.
- **Deleting an item removes it from the order, not its value**: a
  concurrent edit or move on another device still finds it (without this
  rule, the prototype left 74 blocks without content). Values no longer in
  the order are dropped when the document is compacted.
- Rejected: making the Loro document the editor's model (every rule of the
  editor rewritten for a design choice of the storage).

### 4. The tables

| Table | Holds | Synced |
|---|---|---|
| `crdt_snapshots` (new) | each Loro document, compacted (id, bytes) | yes, as packets |
| `crdt_updates` (new) | the saves since the last compaction (id, sequence, bytes): a save appends a small row instead of rewriting the document | yes, as packets |
| `sync_peers` (new) | for each paired device and document, the version vector it has seen | no |
| `local_content` (new) | the content of local-only blocks (document, block, bytes) | **never** |
| `pages` | becomes **an index rebuilt from the Loro documents**: title, parent, mentions, reminders, connections… | no (derived) |
| `search`, `search_rows` | the search index, derived | no |
| `assets` | images and files, by id | yes, apart from the documents (below) |
| `page_versions` | the page history, local (ADR 0079) | no |
| `meta` | this device's Loro peer id and name, settings | no |
| `page_content`, `page_properties_values`, `whiteboard_strokes` | **removed**: their content moves into the Loro documents | |

- **Compaction**, when the app is idle or quits: the updates of a document
  are folded into its snapshot. The history inside a snapshot is kept for
  now (1,000 saves made a page 3 to 5 % bigger); dropping old history
  (Loro's shallow snapshots) needs every device to have seen it first, and
  waits for measures on real use.
- **Assets** travel as files of their own, by id, never inside a document's
  packet; a device asks for those it lacks. An image inside local-only
  content is never sent.

### 5. Local-only content (ADR 0081)

- **A block**: in the Loro document, its value is a placeholder saying
  "local only, kept on device X"; its real content is in `local_content`.
  Other devices show the placeholder.
- **A document**: its Loro document is never sent. In the workspace
  document, its node says so, so other devices show it in the tree as
  "A local document, kept on device X". **Its title, icon and cover are
  not synced**: they stay in this device's `local_content`. **That it is
  local only is synced.**
- **Turning it on for content already synced** does not take back what was
  sent: the other devices keep the last version they received (the
  prototype found it in Loro's history; compacting removes it from this
  device's file only). The app says so when the setting is turned on.
- Turning it off sends the content as a normal change.

### 6. Undo writes changes, not snapshots

An undo step keeps its snapshots in memory (ADR 0005), but **undoing
writes back, as new changes, only the items the step changed**: the blocks
it edited get their earlier value, the blocks it added are removed, those
it removed come back. Changes from other devices to other blocks stay.
Loro's own undo manager works on one Loro document at a time, while one of
our steps can change several documents (a page moved with its parent): it
is not used.

### 7. The page history and the merge

The page history stays local (ADR 0079, ADR 0081). When a packet replaces
a block holding a change of this device that the other device had not
seen, the page is archived as a version before the packet is applied (the
prototype shows the device can tell).

### 8. Versions of the format

- Each value keeps a format version in front of its bytes, as today. A
  packet carries the workspace's layout version. A device that receives a
  newer one stops syncing that workspace and asks to update Atelier; it
  never applies what it can't read (ADR 0037).
- **Upgrading a workspace to this layout** (one step of ADR 0037): every
  document is converted to a Loro document in the upgrade's transaction,
  with a before-upgrade backup. Nothing is sent: pairing comes later.

### 9. Several workspaces

The app will hold several workspaces (v1, eighth focus). Everything above
is **per workspace**: each one has its own workspace document, its own
paired devices (`sync_peers`), its own key and its own packets. This
device's Loro peer id is chosen per workspace, in its `meta`. Nothing of
one workspace's sync names or reaches another: pairing a device to one
workspace gives it nothing of the others.

### 10. Favourites

Favourites are synced, in the workspace document, **except those of
local-only documents**: they stay in this device's `local_content`, at
their place in the list, and other devices never see them.

### 11. Reminders

- A reminder rings on every device that is on at its time.
- **A reminder handled on one device is handled everywhere**: its
  notification was clicked or closed, the reminder was edited while it
  rang, or its document was opened from it. "Handled" is synced with the
  reminder; a device that has not rung it yet never will.
- **A device that was off does not ring what it missed** until it has
  synced with the devices it can reach: it first receives what they
  handled, then rings only the reminders still not handled. So a laptop
  turned on in the evening does not ring the whole day's reminders that
  the phone already showed.

## Answered by Alexandre (2026-12-17)

1. A local-only document's title is not synced; that it is local only is
   (§5).
2. Favourites are synced, except those of local-only documents (§10).
3. A reminder handled on one device rings nowhere else (§11).
4. Several workspaces are to come: everything is per workspace (§9).

## Consequences

- The core gets a CRDT module, and the store changes what it writes;
  the editor, the desktop app and the `Workspace` API barely change.
- A new layout version, with its upgrade step, golden workspace and crash
  test (ADR 0037).
- Saving writes small updates instead of whole documents: faster for big
  pages; opening reads a Loro snapshot (6 ms for 10,000 blocks, 18 ms for
  20,000 strokes in the prototype) instead of postcard bytes.
- The database file grows by about 1.5 to 2 times before compaction
  (Loro's snapshots are not compressed); to measure on a real workspace,
  and to compress later if needed.
- Tests to add: convergence with `proptest` (the prototype's run, in the
  core), "a local-only content never leaves the device", "undo leaves other
  devices' changes", the merge-to-history hook, and benchmarks of opening
  and saving against the [performance budgets](../architecture/performance.md).
- "Handled" becomes part of a reminder's saved value; the notification
  code tells the core when one is handled.
- Next: the ADR of the first transport (peer to peer on the local network:
  discovery, connection, encryption of the packets, pairing).
