# ADR 0076: Sidebar pills cut out of the whiteboard, in place

- **Status**: accepted (2026-12-15)
- **Revised by**: [ADR 0077](0077-the-capsule-follows-the-tabs.md) (the capsule
  follows the tabs; pills rise only while they lift; room and corners).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0075](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md),
  whose "The sidebar stands in pills" and "The capsule lines up with the
  tabs" it revises.
- **Implementation**: built on 2026-12-15, on `feat/table-block`.
  `atelier-desktop`: `editor/sidebar_pills.rs`, `editor/sidebar.rs`,
  `editor/whiteboard_top_bar.rs`.

## Context

The pills of ADR 0075 were boxes around the sidebar's parts: going from a
page to a board, the text, rows and icons moved by a few points, and the
switch happened in one frame. The capsule was also lower than the search
field beside it.

## Decisions

### The pills are a layer; nothing on them moves

The sidebar is laid out the same way over a page and over a board. The
pills are painted under it, from where its parts were laid out in the same
frame:

- search: exactly the field, with the same rounding (8 points);
- favourites and documents: the rows, with 4 points above and below,
  inside the room where they scroll;
- the footer: its icons and the workspace.

On a pill, the rows' highlights keep 4 points off its sides; the rows give
that room back inside, so their text stays where it is. The search
field's fill fades as its pill lifts. The footer's icons are spread with
the same inset on both sides, over a page too, so a count on the Bin fits
on its pill. Search no longer scrolls with the tree: it stays above it.

### Cut out, then lifted

Going from a page, a database or another document to a whiteboard (a tab,
a link, back and forward), each pill is cut out of the board's paper, then
lifts:

- first its outline appears (the first 40% of the way);
- then it turns opaque, rises by 1.5 points and its shadow grows.

Going back, the same in reverse: it flattens onto the board. It takes
420 ms up and 300 ms down, at an even pace with no bounce; reduced motion
skips it.

Rejected: a spring (paper doesn't bounce), and moving the content with the
pill (the point is that nothing to read moves).

### The capsule is level with the search

Beside a pinned sidebar, the capsule's top is the search field's, and it
is as tall (36 points), with or without tabs.

## Consequences

- The pills follow the sidebar's parts in the frame they are laid out, so
  they never lag behind a scroll or a fold.
- The board under a part on a pill can't be pressed; between the pills, it
  can.
