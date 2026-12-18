# ADR 0074: Simple tables in a page

- **Status**: accepted (2026-12-15)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0058](0058-the-roadmap-in-three-versions.md) (a basic
  table block in the v0), [ADR 0067](0067-elements-on-a-whiteboard.md) (the
  tables of a whiteboard). Revises the imports of
  [ADR 0024](0024-importing-from-notion.md),
  [ADR 0057](0057-importing-a-folder-of-markdown-notes.md),
  [ADR 0059](0059-importing-a-workspace-backup.md) and
  [ADR 0060](0060-importing-a-bundle-of-objects.md) on simple tables.
- **Implementation**: built on 2026-12-15, on `feat/table-block`.
  `atelier-core`: `text_table.rs`, `page/tables.rs`, `markdown.rs`,
  `storage/migrations/layout_16.rs`. `atelier-desktop`:
  `editor/table_blocks.rs`.

## Context

A page could only hold a grid by showing a database, which is too much for
four cells: properties, views, a page per row. Imports had nowhere to put
the simple tables of other apps, and turned them into lists.

## Decisions

### A table is one block, which holds its cells

`Block::table` is filled for `BlockKind::Table` and empty for every other
kind (checked by `Page::validate`).

- *A block per cell* was rejected: every rule about blocks (the cursor,
  selections, depths, moving) would have had to learn about the grid.
- *The cells in the block's text*, with separators, was rejected: typing a
  separator would break the table.

### The same `TextTable` in a page and on a whiteboard

The whiteboards already had a table of plain texts with an optional header
row. It moved to its own module, and both use it: one set of rules, one
limit (50 rows, 50 columns).

### Cells hold plain text

No bold, link or mention in a cell for now. Styles need marks, hence the
whole text editing of blocks, inside each cell. Plain text covers the need
and can grow later. An import says when a table lost its styles.

### A table is placed, never turned into

`/table` puts one at the cursor. "Turn into" offers no table, since a text
has no obvious cells, and Backspace beside a table never deletes it: it is
deleted as a selected block.

### Typing follows the cells of a whiteboard

A typed cell is a field, written as one undo step when it is left. Enter
goes down, Tab goes on, Shift+Enter starts a new line. Past the last cell,
they go back to the text below rather than add a row: rows are added on
purpose, with the bar under the table or the cell's menu.

### Columns share the width

No width is saved. Under 96 pixels a column, the table scrolls sideways.

### Markdown, HTML and imports

Tables are written and read as pipe tables, the form most Markdown tools
read. Markdown has no table without a heading: an empty one stands for "no
header row". The four importers now make tables. One of more than 50 rows
becomes several, its heading repeated; past 50 columns, the last ones are
joined.

## Consequences

- Page format 17, database layout 16: older workspaces are upgraded when
  they open, and older versions of the app can't open them afterwards.
- Every block takes one more byte when saved.
- How two of the importers (a workspace backup, a bundle of objects) tell a
  header row was written without a real export at hand: to be checked with
  one.
- Later: column widths, styles in cells, dragging rows and columns.
