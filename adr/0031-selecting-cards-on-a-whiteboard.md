# ADR 0031: Selecting cards on a whiteboard with a rectangle

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Extended by**: [ADR 0067](0067-elements-on-a-whiteboard.md): a plain
  click selects, and the selection holds any element.
- **Builds on**: [ADR 0010](0010-block-selection.md) (the selection
  rectangle in a page), [ADR 0025](0025-whiteboard-skeleton.md) (the
  whiteboard and its cards), [ADR 0028](0028-collapse-to-page.md) (the
  cards' menu), [ADR 0030](0030-block-menu-from-the-keyboard.md) (that menu
  from the keyboard).
- **Implementation**: done on 2026-11-29.
  - `atelier-core`: `CanvasOffset` and `CanvasPoint::moved_by`
    (`whiteboard/mod.rs`), `Workspace::move_whiteboard_cards`
    (`workspace/links.rs`), `Workspace::can_move_pages` and
    `Workspace::move_pages` (`workspace/moving.rs`).
  - `atelier-desktop`: `editor/whiteboard_view.rs` (`CardMarquee`,
    `cards_touching`, `CardMenuLine`, `trash_selected_cards`,
    `move_selected_cards_to`), `PalettePurpose::MoveSelectedCards` in
    `editor/page_palette.rs`, Delete and Backspace in `editor/mod.rs`.

## Context

An essential of the v0 (roadmap, item 14): on a whiteboard, dragging on
the empty canvas draws a rectangle that selects the cards it touches. The
selection then gets "Collapse to page", "Move to", the Bin, and a drag that
moves all of it.

What the board already did: scrolling (two fingers) moves the canvas,
pinching zooms, a press on a card drags it, Shift+click selects cards, a
right-click opens their menu with "Collapse to page". A press on the empty
canvas only left the selection, so it was free for the rectangle.

What the core lacked: every tree operation took one document. A loop of
`move_page` in the app would be one undo step, but it could stop halfway
when a later document can't be read, leaving some documents moved and
some not.

## Options

**The gesture.**

1. Drag on the empty canvas (chosen): what a trackpad user expects, and
   it doesn't compete with moving the canvas, which is the scroll.
2. A modifier (Shift+drag, or a "select" tool in the toolbar): one more
   thing to learn for the most common action.
3. Space+drag to move the canvas, plain drag to select: useful with a mouse
   without a wheel; left for later, it doesn't change this decision.

**What a rectangle selects.** The cards it **touches** (chosen, Alexandre's
wording), rather than the cards it fully contains: a quick gesture over a
group catches it all.

**Shift with a rectangle.** It **adds** the touched cards to the selection
(chosen), rather than toggling each one: predictable, and Shift+click
still takes one card out.

**Several cards dragged over the sidebar.** First left for later (a drag
of several cards stayed on the board); done the same day after Alexandre
tried it: they all go to the tree, where every one of them can go (see the
revision of [ADR 0029](0029-dragging-documents-to-and-from-the-tree.md)).

**Where the rules live.** Moving several cards and moving several documents
are rules (all or nothing, order kept), so they go in the core, with unit
and property tests. Which cards a rectangle touches depends on the card's
drawn size (a design token), so it stays in the app, as a small pure
function with its own test.

## Decision

- **The rectangle**: a press on the empty canvas becomes a rectangle once
  the mouse moved 4 pixels, like in a page; it is drawn the same way. Its
  fixed corner is kept as a canvas point: scrolling while drawing moves the
  canvas under it and what it touches follows. Without Shift, the press
  leaves the selection first.
- **Escape** closes the cards' menu, then stops the rectangle (its cards
  stay selected), then leaves the selection. A click on the empty canvas
  leaves the selection, as before.
- **Dragging together**: a press on a card selected with others drags them
  all. The drop is one call to `Workspace::move_whiteboard_cards`, so one
  undo step; the cards keep their order, so the sidebar's order never
  changes.
- **The Bin**: Delete or Backspace on the board (no field nor tree having
  the keyboard) moves the selected cards' documents to the Bin, in one
  undo step that brings the window back to the board.
- **The cards' menu** has three lines: "Collapse to page", "Move to" and,
  apart, "Move to Bin" (red when lit, `⌫` beside it). From the keyboard
  (Cmd+/) its first line is highlighted; Up and Down move the highlight and
  wrap around.
- **"Move to"** opens the palette that moves documents. It lists only the
  places where all the selected documents can go
  (`Workspace::can_move_pages`), and "Private" for the top level. The
  documents land side by side, in the cards' order, in one undo step
  (`Workspace::move_pages`).
- **In the core**:
  - `move_whiteboard_cards(board, documents, offset)`: refused, nothing
    changed, for an empty list, a document without a card there, or a card
    that would land at a non-finite position; a document listed twice moves
    once.
  - `can_move_pages` / `move_pages(pages, place)`: refused for an empty
    list, a document listed twice, one inside another of the list, or one
    that `can_move_page` refuses; every document involved is read before
    the first one moves. "After X" keeps the list's order (each page goes
    after the one before it).
  - `CanvasOffset`, apart from `CanvasPoint`: a distance is not a place.

## Consequences

- No change to the saved format: a selection is not saved, and the moves
  use what the format already holds.
- Property tests: cards dragged by an offset then back are where they were,
  the other cards never move and their order never changes; "Move to" on
  several documents is all or nothing and keeps their order. Both new
  operations also run in the random sequences of workspace operations.
- UI tests cover the rectangle (with Shift, Escape, while scrolling), the
  drag of several cards and its undo, Delete and Backspace, "Move to", and
  the menu's lines from the keyboard.
- Later: Cmd+A to select every card, Space+drag to move the canvas with a
  mouse.
