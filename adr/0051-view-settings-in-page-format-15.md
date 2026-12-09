# ADR 0051: The view settings, in page format 15

- **Status**: accepted (2026-12-05)
- **Implementation**: 2026-12-05 (`database/view.rs`, `storage/format.rs` in the
  core; the rows shown in `inline_database.rs` and `view_menu.rs` of the
  desktop app; the card size in `gallery.rs` and `view_menu.rs`: 160,
  240 and 360 px at least, covers 96, 132 and 200 px tall; "Show
  database name" and "Colour columns" in `view_menu.rs`; "Open pages
  in", side panel, centre or full page, in `side_panel.rs` and
  `view_menu.rs`; the column order, 2026-12-06: `move_property` and
  `ordered_properties` in `database/view.rs` of the core, dragging a
  header or a handle of the view menu in `column_drag.rs`; the lock,
  2026-12-06, see [ADR 0052](0052-locking-a-database.md))
- **Deciders**: Alexandre, Claude
- **Revised** (2026-12-05, Alexandre): the next rows load with a "Load
  more" button, not when the block's last row comes into view, and in
  each column of a board.

## Context

Several decisions about database views wait for a change of the saved
format ([databases spec](../product/features/databases.fr.md), "Chantier
« vues »"). They were batched so the format changes once:

| Setting | Belongs to | Values |
|---|---|---|
| How many rows a view block shows, then loads at a time | each view | 10, 25 (default), 50, 100 |
| The order of a table's columns | each view | the properties, in order |
| Where a row's page opens | each view | side panel (default), centre, full page |
| Whether a view block shows its database's name | each view | shown (default), hidden |
| Whether a board's columns are coloured | each view | coloured (default), plain |
| How big a gallery's cards are | each view | sizes to settle |
| Locked: views, properties and values can't be changed in the views | the database | unlocked (default), locked |

Views and the database's settings are saved inside the page
(`storage/format.rs`, `PAGE_FORMAT_VERSION`, now 14). Adding them makes it
**page format 15**.

Before the first release, [ADR 0009](0009-no-migrations-before-first-release.md)
refuses an older format: a workspace saved at format 14 doesn't open
anymore. Alexandre now uses Atelier every day, on his real notes (the
release candidate `0.0.5-rc.1`). The migration skeleton of
[ADR 0037](0037-data-migrations-from-the-first-release.md) is built (the
registry of steps, the before-upgrade backup, opening that upgrades), but
holds no real step yet.

## Options

1. **Format 15, older workspaces refused** (ADR 0009 as written):
   nothing more to write, but Alexandre's workspace no longer opens; its
   notes must be typed again or exported and imported (Markdown loses the
   databases' views).
2. **Format 15, with one upgrade step from 14** through the migration
   skeleton: opening a format 14 workspace makes the before-upgrade
   backup, then gives every view and database the default values. The old
   page types are kept as `…V14` copies to read them. The first real step
   of ADR 0037, ahead of the first release.
3. **Keep these settings outside the pages** (a side table): no format
   change, but the views' settings would live in two places, and sync
   would have to merge both.

## Decision

Option 1, chosen by Alexandre "for this time": **format 15, and a
workspace saved at format 14 is refused**; his workspace is created
again. Claude had recommended option 2 (his notes keep opening, and the
skeleton gets its first real step); it stays the way for the next format
change once losing a workspace costs too much.

The gallery has **three card sizes**: small, medium (the default, today's
size) and large.

**Every setting of the table comes in at once**, with
its default, in one commit of the core: the format changes once. The app
then uses them one at a time, starting with the rows of a view block:
25 at first, 25 more each time the block's last row comes into view,
or the number chosen in the view's settings (a view in full page keeps
showing every row).

## Consequences

- Alexandre's workspace at format 14 no longer opens: the app says so
  (ADR 0009) and a new one is created.
- The settings other than the rows shown are saved but not used yet: each
  comes with its own change of the app.
- The reminders proposal planned page format 15 for dates in the text: it
  becomes format 16, or joins this batch if it is decided first.
