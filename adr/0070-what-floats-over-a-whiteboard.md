# ADR 0070: What floats over a whiteboard

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0015](0015-sidebar-hidden-floating-pinned.md) (the floating
  sidebar), [ADR 0025](0025-whiteboard-skeleton.md) (a board fills the
  window), [ADR 0048](0048-two-panes-in-one-editor.md) (the side panel).
- **Revised by**: [ADR 0072](0072-flat-sidebar-over-a-whiteboard.md) (a
  pinned sidebar stays flat),
  [ADR 0073](0073-the-end-of-an-arrow-and-texts-that-fit.md) (the window
  buttons stay in the sidebar)
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-desktop`: `editor/whiteboard_top_bar.rs`,
  `editor/sidebar_motion.rs`, `editor/whiteboard_zoom.rs`.

## Context

A board fills the window, under the path, its title and a pinned sidebar,
which were all transparent. As soon as an element passed under them,
nothing could be read.

## Decisions

### A capsule for the path and the title

The path, the icon, the title and the star go in one opaque bar, with the
outline and the shadow of the toolbar. The large title on the canvas goes:
the capsule already says it, and a click there renames the board.

Without a pinned sidebar, the capsule also has the arrows back and forward
and the macOS window buttons, which used to leave with the sidebar. The tab
bar, when it is out, holds the buttons as before.

Rejected: a full-width strip (it cuts the board and takes height all the
time), and a label that unfolds on hover (it hides back and the star).

### A pinned sidebar is lifted

Over a board, a pinned sidebar takes the shape of the floating one, opaque,
and stays. Beside a page, nothing changes. Going from one to the other uses
the sidebar's own springs. An opaque sidebar against the edge was rejected:
a large flat area beside a canvas that reaches the window's edges.

### The free part of the board

Centring (F, scenes, linked arrows, zooming, back to the centre) now aims
at the middle of what is left between a pinned sidebar, or the window's
edge, and an open side panel.

A page placed from the toolbar opens in the side panel, which could cover
it: the view glides until its card is in that middle. The zoom stays as it
is, unless the page is too big for the room left.

## Consequences

- The top of a board moves the window only from the capsule and the margin
  above it: the rest belongs to the canvas.
