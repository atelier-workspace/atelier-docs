# ADR 0073: What goes at the end of an arrow, and boxes that follow their text

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0067](0067-elements-on-a-whiteboard.md) (the elements),
  [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md) (arrows that
  snap). Revises [ADR 0070](0070-what-floats-over-a-whiteboard.md) on the
  window buttons.
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-desktop`: `editor/whiteboard_spawn.rs`,
  `editor/page_palette.rs`, `editor/whiteboard_text.rs`,
  `editor/sidebar_motion.rs`.

## Decisions

### An arrow released over nothing asks what goes there

Only for a new arrow drawn from an element. The palette opens at its end: a
new page, database or whiteboard, a text, a shape, a table, and, once
something is typed, the documents of the workspace. The chosen one is placed
with the side the arrow arrives on at its end, and the arrow holds on it.
Escape, or a press elsewhere, keeps the arrow with its free end.

The palette was reused rather than a new menu made: it already searches,
and takes the keyboard.

### The box of a free text follows its text

It is as wide as its longest line, up to 720 units, then it wraps. Made
narrower by its sides, it wraps and keeps its width; made wider than its
lines, it follows them again. Nothing more is saved: a text is wrapped when
it is wider than its box.

Whether it wraps is worked out without the zoom. Small letters are up to
25 % wider than their size says: a text as wide as its box would otherwise
wrap when zooming out.

### The window buttons stay in the sidebar

The macOS window buttons leave and come back with the sidebar, over a board
as beside a page. The capsule no longer holds them.

## Consequences

- With the sidebar hidden, the window buttons are reached by the left edge,
  which brings the sidebar back.
- A free text placed before this keeps its wide box until it is edited.
- In an HTML export, the box of a free text is 10 % wider: the browser's
  letters may be.
