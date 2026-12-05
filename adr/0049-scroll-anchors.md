# ADR 0049: Scroll anchors

- **Status**: accepted (2026-12-05)
- **Deciders**: Alexandre, Claude

## Context

Back and forward always show a page from its top. Opening a row low in a
database's table, in full page, then going back, loses the place in the
table: the row just opened is screens away.

Later, pages get a **table of contents**: a click on a heading scrolls
the page to it, and the heading on screen is shown as the current one.
Both need a way to name "a place in a page".

The page is drawn as one scrolling list (`gpui::list`): its blocks, then,
for a database in full page, its view tabs, its table header and rows (or
its gallery's lines, or its board), then the pages linking to it. GPUI
knows a place in the list as an item's index and an offset in that item.

## Options

1. **The list's raw place** (item index and offset), kept per history
   step. Simple, but the index shifts as soon as the page changes (a block
   added above, a row moved by a sort), and a table of contents can't name
   a heading by an index that moves.
2. **An anchor on what is on screen**: the item at the top named by what
   it shows (a block by its id, a database row by its page), with the
   offset in it and the index as a fallback. Resolved back to an index
   when it is used.
3. **An anchor on the row opened**: going back scrolls the row that was
   opened back to where it was. Only useful for databases.

## Decision

Option 2, chosen by Alexandre, written so that a table of contents uses
it as it is.

- A **`ScrollAnchor`** names a place in a page: a target (a block by its
  `BlockId`, a database row by its page), the offset into it, and the
  item's index as it was, used when the target is gone (a deleted block,
  a row filtered out). A gallery's line is named by its first card's row.
- A **`ScrollPlace`** is what a history step keeps: the anchor of the
  item at the top, and the sideways scroll of the page's tables.
- **The history** keeps a place with each back and forward step: going
  away from a page records its place; going back or forward to it
  restores it. A new visit starts at the top, as today. The history
  stays in the window: nothing is saved, no saved format change.
- The editor has two calls, `scroll_anchor()` (the anchor at the top of
  the page on screen) and `scroll_to_anchor(anchor)`. The table of
  contents will make an anchor from a heading's `BlockId` and call the
  second one, and find the current heading from the first.

## Consequences

- A row moved by a sort since the page was left is found again: the
  place follows it rather than its old index.
- A place whose target is gone falls back to its index, clamped to the
  list: the page opens near where it was.
- The caret is not part of a place: going back puts it at the end of the
  page's title, as today. Pages restored by undo keep their own caret.
