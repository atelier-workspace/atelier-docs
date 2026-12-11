# ADR 0061: Favourite documents

- **Status**: accepted (2026-12-10)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0042](0042-the-window-on-the-dot-grid.md) (the
  favourites row, shown as a placeholder, goes away),
  [ADR 0018](0018-search-palette-and-workspace-name.md) ("Private" and the
  hidden "Add to favourites").
- **Builds on**: [ADR 0037](0037-data-migrations-from-the-first-release.md)
  and [ADR 0039](0039-several-versions-of-atelier-and-one-workspace.md)
  (upgrade steps, older readers), [ADR 0029](0029-dragging-documents-to-and-from-the-tree.md)
  (carrying documents to the sidebar).
- **Implementation**: 2026-12-10, `workspace/favourites.rs`,
  `storage/sqlite.rs` and `storage/migrations/layout_13.rs` in the core;
  `editor/favourites.rs`, `editor/sidebar.rs`, `editor/sidebar_drag.rs`,
  `editor/document_drop.rs` and `editor/page_menu.rs` in the desktop app.

## Context

The v0 ([roadmap](../roadmap/v0.md)) needs favourites: documents kept at
hand in the sidebar. Since ADR 0042, a row of four empty tiles held their
place under the search field. Favourites don't exist in the core yet, and
workspaces saved by 0.0.6 and 0.0.7 (layouts 11 and 12) are upgraded when
they open: a new saved shape needs an upgrade step, not a refusal.

## Options

Where the favourites are kept:

- **A column `favourite_position` in `pages`**: the favourite would follow
  its document's row, but reordering renumbers several rows, and a choice
  of the user would sit in the index of documents.
- **A field of the settings**: the settings' encoded shape changes, so the
  step that upgrades them can't keep older readers: Atelier 0.0.7 couldn't
  even read the workspace.
- **A `meta` row `favourites`** (chosen): an ordered list of ids, written
  in one go. An older Atelier doesn't know the row and reads the rest as it
  is.
- **No layout change at all**: it would work, but breaks the rule that any
  new saved data raises the layout (ADR 0037).

How they show (decided with Alexandre, who changed the first proposal):

- **The tiles of ADR 0042**, filled with the favourites' icons: compact,
  but titles hide behind tooltips. The row may come back later, under the
  name **"Essentials"**, for a few documents.
- **A "Favourites" list** like the list of documents (chosen): titles in
  full, the same rows, the same folding.

## Decision

**In the core.** The favourites are an ordered list of document ids,
`Workspace::favourites`, saved in the `meta` row `favourites`: a format
version (`u16`, 1), then each id's 16 bytes. A missing row means no
favourites.

- **Layout 13**, with a step from 12 that writes nothing and **keeps older
  readers**: Atelier 0.0.7 still reads a workspace of layout 13, read-only.
- **API**: `favourites`, `is_favourite`, `add_to_favourites`,
  `add_to_favourites_at`, `remove_from_favourites`, `move_favourite`. An
  index means "before the favourite now at this index", the place a line
  shows while dragging; past the end, at the end. Pages, databases,
  whiteboards and database rows can all be favourites.
- **Not a step of undo**, like the workspace's name: Cmd+Z never takes a
  favourite back. A read-only workspace refuses every change.
- **The Bin**: a favourite in the Bin, or inside a document in the Bin, is
  hidden, not forgotten; restoring it brings it back at its place. A
  document deleted for good leaves the saved list at the next save.
- Imports and exports don't carry favourites.

**In the app.**

- **The sidebar** reads, top to bottom: search, **"Favourites"**, then
  **"Documents"** (the old "Private", renamed). Both headings fold their
  list. With no favourite, the "Favourites" heading shows no chevron and
  does nothing on a click; it stays, as a place to drop documents.
- **A star** (Lucide `star`) at the top left of the open document, before
  its path: outlined, "Add to favourites"; filled, "Remove from
  favourites". A read-only workspace shows only the filled star, which does
  nothing.
- **The page menu** gains "Add to favourites" / "Remove from favourites".
- **Dragging**: a document dragged from "Documents", page blocks dragged
  from a page and cards dragged from a whiteboard become favourites where
  they are dropped on the list (a line between rows, or the heading lit up
  when the list is folded or empty). They stay where they were: no undo
  step, nothing moves in the tree. A favourite dragged within the list
  moves among the others; dropped anywhere else, nothing happens.
- A new favourite unfolds the list. A click opens a favourite (with the
  secondary modifier, in a new tab); a right-click opens the page menu.

## Consequences

- The workspace's layout is now 13. The step keeps older readers, so the
  golden workspaces' check (`every_step_that_keeps_older_readers_leaves_every_row_as_it_was`)
  covers it once they exist.
- The favourites row of ADR 0042 and its tokens (`FAVOURITE_TILE_*`) are
  gone; the sidebar's layout is the same rows and headings as before.
- A favourite can't be unfolded to show its sub-pages yet, and has no
  keyboard navigation; both are left for later.
- "Essentials", the row of a few documents shown as tiles, is a word kept
  for later in the [glossary](../glossary.md), not a feature.
