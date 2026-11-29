# ADR 0028: "Collapse to page"

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0004](0004-pages-and-block-tree.md) (blocks as a flat
  list with depths), [ADR 0005](0005-undo-with-page-snapshots.md) (undo),
  [ADR 0010](0010-block-selection.md) (block selection),
  [ADR 0012](0012-block-menu-clipboard-code.md) (block menu),
  [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards and the `links`
  module).
- **Implementation**: done on 2026-11-29. Core:
  `Page::take_group_into_page_block` (`page/groups.rs`),
  `Workspace::collapse_blocks_to_page` and
  `Workspace::collapse_cards_to_page` (`workspace/collapsing.rs`). Desktop:
  "Collapse to page" in the block menu (`editor/block_menu.rs`,
  `editor/block_selection.rs`), the cards' selection and menu
  (`editor/whiteboard_view.rs`).

## Context

An essential of the v0 added on 2026-11-29 (roadmap, item 10): several
selected blocks or documents, in a page or on a whiteboard, go into a new
page, which takes the place of the selection's first block (or card).
Pages already have a block selection and a block menu; whiteboards had no
selection of several cards yet (selecting with a rectangle is item 14).

## Options

**The new page's title**:

1. Empty, and the new page opens with the cursor in its title, as `/page`
   and the board's toolbar already do.
2. The text of the first block, which stays in the content (the text is
   then twice there) or leaves it (but only for some block types: a
   rule with exceptions).

**On a whiteboard**: build the core operation only and leave the interface
for item 14, or add a minimal selection now.

## Decision

- **Title**: option 1. The new page has an empty title and opens, ready
  for its title. Simple and predictable; Back returns to where it was.
- **In a page**: the selection's group (whole branches, never the title,
  like Delete and Cmd+D) leaves the page, page blocks included, and a page
  block for the new page takes its place, at the depth of the first
  selected block. In the new page, the blocks keep how they were nested
  (the shallowest at the top level). A moved page block takes its
  sub-document along: its parent becomes the new page. Pages, databases
  and whiteboards move the same way. A view block (ADR 0023) moves like
  any block: the database it shows stays where it is.
- **On a whiteboard**: each selected document becomes a page block of the
  new page, in the order of the cards (the sidebar's order, not the order
  of the clicks). The new page's card takes the first card's place: its
  position on the canvas and its rank among the cards.
- **Refused**: in a database (its sub-documents are its rows, which are
  never collapsed; a row is an ordinary page, so its own blocks can be),
  in the Bin, on a selection holding only the title.
- **Undo**: the app opens one undo step (`EditKind::Other`); the source
  page or board, the new page and every moved document join it, so one
  Cmd+Z puts everything back and returns to the page or board.
- **Interface**:
  - In a page, "Collapse to page" in the block menu, after "Duplicate";
    also found by "Search actions". No shortcut of its own: the block menu
    from the keyboard (roadmap, item 12) will reach it.
  - On a whiteboard, the minimum: Shift+click adds a card to the
    selection or takes it out (tinted and outlined in blue); a click on
    another card or on the canvas, or Escape, leaves it. A right-click on
    a card selects it (or keeps the selection it belongs to) and opens the
    cards' menu, holding "Collapse to page" for now. Item 14 adds the
    rectangle and the other actions to this menu.

## Consequences

- No change to the saved format.
- `tests/properties.rs` runs both operations among random workspace
  operations: the workspace stays valid, and undo and redo give it back
  exactly.
- Escape now reaches a whiteboard (to leave its cards' selection); what it
  does on a page stays out of the board's way.
