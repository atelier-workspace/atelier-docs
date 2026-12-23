# ADR 0102: A click on a dot makes a sibling

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-core`: `whiteboard/siblings.rs`
  (`Whiteboard::add_sibling`); `atelier-desktop`:
  `editor/whiteboard_siblings.rs` (branches `feat/whiteboard-siblings`).

## Context

The dots around an element are where an arrow is drawn from. A click on one,
without dragging, did nothing. Diagrams are mostly the same shape repeated
and joined by arrows.

## Decision

**A click on a dot adds a sibling on that side, joined by an arrow.** A drag
still draws an arrow.

- The sibling has the same kind, form, size and colours, and no text. It is
  90 units away: room for the arrow and a short label.
- **Where something already is**, the sibling slides along the side until it
  finds room: several clicks on the same dot make a column (or a row), like
  the branches of a tree.
- It is selected, so clicking its own dots goes on. A sticky note or a free
  text is typed in at once; a shape waits, because a diagram's boxes are
  often placed first and named later.
- One undo removes the sibling and its arrow. The view glides to a sibling
  made off screen.
- **Shapes, sticky notes, free texts and tables** have siblings. From a
  document, a link, an image or a file, a copy makes no sense: the click
  draws the arrow and asks what goes at its end
  ([ADR 0073](0073-the-end-of-an-arrow-and-texts-that-fit.md)).

The rule (what is copied, where it goes) is in the core, so the iPad can use
it.

## Rejected

- **Copying the text**: it would nearly always be deleted.
- **Pushing the others aside**: the board would move under people's hands.

## Consequences

- A click that used to do nothing now adds something: one undo away.
- No change to the saved format.
