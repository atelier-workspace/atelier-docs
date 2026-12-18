# ADR 0071: The options of the whiteboards, and a floating side panel

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0048](0048-two-panes-in-one-editor.md) (the side
  panel), [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md) ("Auto
  snap"), [ADR 0070](0070-what-floats-over-a-whiteboard.md) (what floats
  over a board).
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-desktop`: `editor/whiteboard_options.rs`, `editor/side_panel.rs`,
  `editor/whiteboard_documents.rs`, `preferences.rs`.

## Context

A double-click on a page's card opened it in full page, and lost sight of
the board; only a page shown by its content opened beside. The side panel
was still the one of a page: against the window's edge.

## Decisions

### A page of a board opens beside it

Card or content, a page opens in the side panel, and the view glides until
its element is in the middle of what stays visible. A page too big for that
room is zoomed out to fit. A row of a database opens there too, without
moving the view. Databases and whiteboards still open in full page: the
panel only shows pages. The sidebar's tree still opens in full page: it is
for going somewhere else.

### Options, for every board of this device

A button in the capsule opens them: where pages open (side panel, centre,
full page), the shape of new arrows, and "Auto snap". They are kept with
the device's preferences, where "Auto snap" already was.

Rejected: options kept by each board. They would be part of the saved
format, and have to be set again on every new board. A board could later
have its own, over these.

### The panel floats over a board

Same margin, outline and corners as the sidebar there. In the centre, its
veil covers the whole window, under the sidebar. Over a page or a database,
the panel doesn't change.

## Consequences

- The panel covers a part of the toolbar, the scenes and the zoom menu while
  it is open.
