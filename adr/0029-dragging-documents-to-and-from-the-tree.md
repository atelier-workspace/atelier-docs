# ADR 0029: Dragging documents to and from the sidebar's tree

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0010](0010-block-selection.md) (dragging blocks by
  their handle), [ADR 0015](0015-sidebar-hidden-floating-pinned.md) (the
  hidden, floating and pinned sidebar), [ADR 0023](0023-data-sources-and-view-blocks.md)
  (a view block is not its database's link),
  [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards and the `links`
  module).
- **Implementation**: done on 2026-11-29. Core: the `placing` module
  (`workspace/placing.rs`): `Workspace::move_page_into_page`,
  `move_page_onto_whiteboard`, `move_page_into_database` and their `can_`
  checks. Desktop: `editor/document_drop.rs` (what the three drags share),
  `editor/block_drag.rs`, `editor/whiteboard_view.rs`,
  `editor/sidebar_drag.rs`, `editor/sidebar_motion.rs`.

## Context

An essential of the v0 (roadmap, item 11): a sub-page, a sub-database or a
sub-whiteboard (its page block in a page), or a card on a whiteboard, is
dragged from the page or the board onto the sidebar's tree, to move it
there, whether the sidebar is floating or pinned. While designing it,
Alexandre asked for the other way too: a document dragged from the tree
onto the open page, whiteboard or database.

Three drags already existed, all with plain mouse events (not GPUI's drag
and drop): blocks by their ⋮⋮ handle, cards on a whiteboard, and pages in
the tree. The core already knew how to move a document before, after or
inside another one, whatever the kinds (`Workspace::move_page`), but not
to a precise spot in a page or on a board, and never into a database.

## Options

**How a drag reaches the other side**:

1. Rewrite the drags with GPUI's drag and drop (`on_drag`, `on_drop`).
2. Keep the three drags as they are: each asks, on every move, whether the
   pointer is over the sidebar (from the sidebar's layout), and if so asks
   the tree where the document would land, with the code that reorganises
   the tree.

**A hidden sidebar**: ADR 0015 said a pressed button never opens it (the
user is selecting or dragging in the page). Either keep that (the user pins
it first, Cmd+S), or open it when the press carries a document.

**A page dropped on an open database**: refuse it (rows are made in a
database), or make the page a row.

## Decision

- **Option 2.** The drop place needs the rows' and blocks' positions
  anyway, the UI tests drive plain mouse events, and the marks of the tree
  stay the same whatever the drag.
- **What carries a document**: a page block dragged *alone* (a selection
  holding other blocks stays a block drag: the tree takes documents, not
  text), a card dragged on a whiteboard, and a row of the tree. A view
  block (ADR 0023) is not a document's link, so it never goes to the tree.
  A database's cards and rows (board view, table) are rows: they stay in
  their database.
- **Over the sidebar**, a page block or a card shows where it would land
  exactly as when the tree is reorganised: a line above or below a row, or
  the row lit up for "inside" (a folded row unfolds after a moment). The
  line in the page disappears; the card goes back to its place, faded; a
  label (icon and title) follows the pointer. Back over the page or the
  board, the usual drag goes on.
- **Out of the sidebar**, a row of the tree shows where it would land in
  the open document: in a page, the blue line of a block drag (the page
  block takes the level of the block under the line); on a whiteboard, the
  outline of its card, centred on the pointer; on a database, an outline
  around the database: the page becomes its last row.
- **A hidden sidebar opens** at the left edge while a document is carried
  (an exception to ADR 0015, for this case only). A drag leaving a floating
  sidebar for the page lets it close, so the whole page is in sight.
- **A page becomes a row** when dropped on an open database (Alexandre's
  choice): only a page (a database or a whiteboard can't be a row), not
  already a row, keeping its blocks and sub-documents. Its values are
  adapted to the database like any page entering one (ADR 0008,
  `DataSource::adopt`, which nothing called until now): values kept from
  a database it was in fill the matching properties, other cells are
  empty.
- **Refused** (no mark; releasing changes nothing): a document inside
  itself or its sub-documents, a database row leaving its database, the
  Bin, a database or a whiteboard made a row, and the place a document
  already has.
- **Undo**: each drop is one undo step; on a whiteboard, it brings the
  window back to the board. **Escape** cancels the drag: nothing moves.

## Consequences

- No change to the saved format. The core gains the `placing` module; the
  rules stay in the core, the app only turns pixels into places.
- `tests/properties.rs` runs the three placings among random workspace
  operations, with any pair of documents: the workspace stays valid, and
  undo and redo give it back exactly.
- `Page::page_block_index` is now visible to the workspace, and
  `Workspace::keeping_all_values` to its modules.
- Mouse moves with a card pressed now go through the window's handler, like
  the other drags, so they still arrive over a floating sidebar (which hides
  the board from the mouse).
- Dragging several documents at once (several cards, several page blocks)
  comes later.

## Revised on 2026-11-29: several documents, and a page block into another

Alexandre, after trying it: several selected page blocks, or several
selected cards, must go to the tree in one drag, and a page block dropped
on another page block of the page must go inside it.

- **Several documents**: a selection made only of page blocks leaves the
  page like a single one; with text in it, it stays in the page (text has
  no place in the tree). On a whiteboard, dragging a card selected with
  others carries the whole selection. The tree shows a place only where
  every document can go (`Workspace::can_move_pages`, ADR 0031); the drop
  is one `Workspace::move_pages`, so one undo step, and the documents land
  side by side in the page's or the cards' order. The label reads
  "Kyoto + 2".
- **A page block into another**: dragged page blocks over the middle half
  of another page block of the open page (the same share as a row of the
  tree, `ROW_EDGE_SHARE`) go inside its document, if they all can: that
  block lights up like a row of the tree, and no drop line shows. Over its
  top or bottom quarter, they still drop between blocks.
- Desktop: `editor/block_drag.rs` (`BlockDrag::documents`,
  `into_document`, `page_block_to_go_into`), `editor/sidebar_drag.rs`
  (`move_documents_in_tree`), `editor/document_drop.rs`
  (`carried_documents`), `editor/whiteboard_view.rs`
  (`pressed_documents`). The core already had every rule.
