# ADR 0072: A flat sidebar over a whiteboard, with a ground when needed

- **Status**: accepted (2026-12-14)
- **Revised by**: [ADR 0075](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md)
  (pills instead of the ground).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0070](0070-what-floats-over-a-whiteboard.md), whose
  "A pinned sidebar is lifted" it replaces.
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-desktop`: `editor/sidebar.rs`, `editor/whiteboard_marks.rs`,
  `editor/sidebar_motion.rs`.

## Context

A pinned sidebar floated over a board, as a panel. In use, pinned should
mean flat: the sidebar changed shape from a page to a board.

## Decision

A pinned sidebar stays where it is beside a page. Behind it, a ground of the
app's background, with a thin line on its right, fades in while something of
the board is under it or within 48 points of it, and fades out when nothing
is. What it hides can't be
pressed. The capsule and the side panel still float.

Rejected: a ground always there (it cuts an empty board in two for nothing),
and no ground at all (the sidebar can't be read over an element, which is
why ADR 0070 lifted it).

## Consequences

- Whether something is under the sidebar is worked out again only when the
  board, the view or the sidebar changes. On a big board, moving around asks
  for it at each frame.
