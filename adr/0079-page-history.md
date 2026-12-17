# ADR 0079: Page history

- **Status**: accepted (2026-12-17)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0005](0005-undo-with-page-snapshots.md) (undo is in
  memory), [ADR 0007](0007-saving-pages.md) (saving whole documents),
  [ADR 0026](0026-crash-safety.md) (one transaction),
  [ADR 0032](0032-never-lose-anything.md) (backups),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (upgrades),
  [ADR 0063](0063-who-made-a-change.md) (who made a change).
- **Implementation**: `atelier-core/src/workspace/page_history.rs` and the
  store (layout 17); the history panel in `atelier-desktop`.

## Context

Today a save overwrites the previous content of a page: nothing remembers
how a page looked yesterday. Undo ([ADR 0005](0005-undo-with-page-snapshots.md))
is in memory and forgets everything when the app quits; backups
([ADR 0032](0032-never-lose-anything.md)) copy the whole workspace once a
day and are too coarse to bring back one page. The v1's fifth focus asks
for earlier versions of a page, to look at and restore.

Sync (v1, next) will bring a change log of its own (a CRDT), and
[ADR 0063](0063-who-made-a-change.md) already says it "may replace this
history". The history must not block that choice.

## Decisions

### What a version is

A **version** is a complete copy of a page (its content and its property
values) as it was saved at some moment, with the time it was last saved,
who made it ([ADR 0063](0063-who-made-a-change.md)'s `Actor`, as text) and
an optional name. Ordinary pages and the rows of a database (pages with property values) are
covered. **Databases themselves and whiteboards are not, in this ADR**:
a database's page holds the list of its rows, so restoring an old one
would have to reconcile rows (as restoring a page reconciles sub-pages),
and a whiteboard's strokes are stored by tile. Both need their own design
(a later step and ADR). The store already keeps versions of a database's
page when it saves it, but the API refuses to name or restore them
(`HistoryError::NotAPage`), and the window says it isn't available yet.

### When a version is made

Decided with Alexandre (option C of the design): the version is the **old
stored content**, archived when a new editing session starts, so it costs
no encoding (SQLite copies the stored bytes). When a save overwrites a
page, the old content becomes a version if:

1. the page was idle for **5 minutes** or more since its previous save
   (the end of an editing session), or
2. its latest version is **30 minutes** old or more (a long session; a
   page with no version yet has no such clock, its first version comes
   with its first idle moment or big deletion), or
3. the save **shrinks the content by more than half** (a big deletion: the
   state before it is archived at once, whatever the delay).

Also, always:

- **restoring** a version first archives the state it replaces;
- **naming a version** ("Save a version…" in the history panel, also the
  action for the page menu) archives the current state with a name the
  person chose.

Two columns are added to `pages`: `saved_at` (seconds) and `saved_by`
(the actor as text), written with the row that is already written at each
save. The actor is the one of the latest undo step, so a page edited by
several actors in a row is credited to the last one: approximate, and said
so.

### Where versions live

A table `page_versions (document, taken_at, actor, name, content,
property_values)` in the encrypted database, so backups carry it. Full
copies, not deltas: simple and robust, the same reasoning as ADR 0005.
Compression (zstd) is not decided: it is a new dependency, to consider if
the sizes bother people.

### Limits and retention

The aim: someone can find their work from weeks, or a few months, ago, and
backups keep covering a disaster. Per document:

- everything of the last **24 hours** (at most 50 versions);
- then the newest of each **day** for 30 days;
- then the newest of each **week** for 6 months; nothing older;
- at most **20 MB** of versions per document: the oldest unnamed ones go
  first until it fits;
- **named versions are never pruned** by these rules (only by the person,
  or with the document).

Pruning runs inside the save transaction, only for the page just saved.
Versions leave with the document when it is deleted for good (emptying the
Bin), and stay while it is in the Bin. They are not exported.

### History and backups complete each other

Page history answers "I want the page as it was last Tuesday"; a backup
answers "the whole workspace is damaged or lost". Because versions are in
the database, each backup also holds them. Backups are therefore the
second net: **a later, separate change** can keep fewer of them (for
example the last 3 days, 4 weeks and 3 months instead of 7 days, 4 weeks
and 6 months), now that a single page no longer needs a backup to come
back. Not done here.

### Restoring

Restoring puts the chosen version in place of the page's content, **as an
undo step**, so Cmd+Z takes it back, and the state it replaced is archived
first: nothing is ever lost. The page keeps its place (its parent, its Bin
state): only its content, properties and cover come from the version.

### An interface independent of the storage

The core's public API speaks in neutral types: `VersionSummary` (id, time,
actor, name) and a whole `Page`. `Workspace::page_versions`,
`page_version`, `name_page_version`, `delete_page_version` and
`restore_page_version`. The desktop never sees the table. The history
panel (a list by day, a read-only preview with a banner "Restore · Back to
current") and the `OpenPageHistory` action, which the page menu's
"Page history" button will dispatch, are written against that API.

## If sync replaces the storage

| Thrown away | Kept |
|---|---|
| the `page_versions` table, the `saved_at` / `saved_by` columns, the capture rules, the pruning (about 40 % of the code) | the API types and methods, the whole panel and preview, "restore is an undo step that archives first", named versions as a notion, and the tests written against the API |

Once released, replacing the table needs an upgrade step
([ADR 0037](0037-data-migrations-from-the-first-release.md)): versions are
imported as checkpoints of the change log, or dropped, as sync decides.

## Consequences

- A page restored from a version keeps its place: its parent and its Bin
  state stay as they are. Its sub-pages are reconciled: a link to a
  sub-page that is gone, in the Bin or moved elsewhere is dropped, and a
  sub-page the version did not know is linked again at the end.
- A version is a page **in the format of its day**. A future step that
  changes the page format must convert `page_versions.content` too, as it
  does `page_content` (said in `storage/migrations/layout_17.rs`).
- Measured (`cargo bench --bench history`, release): saving an ordinary
  page (50 blocks) takes 0.15 ms inside a session and 0.22 ms when it
  archives the old content; a page of 10,000 blocks takes about 18 to
  20 ms either way, the cost being the save itself, not the archiving.

- Layout **17**: two columns and a table, a step that keeps older readers
  (it only adds).
- A save of a page that starts a new session copies its old content once:
  about a kilobyte to a megabyte, inside the same transaction; a benchmark
  checks the save budget.
- The database grows with use, bounded by the limits above (about 0.5 MB
  per ordinary page at most).
