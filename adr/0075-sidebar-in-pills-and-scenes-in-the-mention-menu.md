# ADR 0075: A sidebar in pills over a whiteboard, scenes in the `@` menu

- **Status**: accepted (2026-12-15)
- **Revised by**: [ADR 0076](0076-sidebar-pills-cut-out-of-the-whiteboard.md)
  (the pills are a layer that moves nothing, and lift; the capsule is level
  with the search).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0070](0070-what-floats-over-a-whiteboard.md) (the
  capsule), [ADR 0013](0013-text-styles-mentions.md) (mentions). Revises
  [ADR 0072](0072-flat-sidebar-over-a-whiteboard.md) (the ground behind a
  pinned sidebar) and the `/scene` of
  [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md).
- **Implementation**: built on 2026-12-15, on `feat/table-block`.
  `atelier-desktop`: `editor/sidebar.rs`, `editor/whiteboard_top_bar.rs`,
  `editor/mentions.rs`.

## Context

In use, two things felt wrong over a whiteboard:

- the capsule started 8 points right of the tabs above it, and the flat
  sidebar with its ground left a wide band on the left. Up close, the
  sidebar seemed to touch the tabs;
- linking to a scene was an item of `/`, a menu of blocks, while a scene
  link is written in the text, as a mention is. `/` will get a scene later,
  as a block that shows it, once a page can preview a scene.

## Decisions

### The sidebar stands in pills

Pinned over a whiteboard, the sidebar's parts stand on the board in three
pills with the capsule's look (opaque, outlined, the toolbar's shadow):

- search;
- the favourites and the documents, as tall as their rows, up to the room
  the other pills leave, then scrolling;
- the footer: its icons, spread, above the workspace.

The window buttons and the arrows stay bare above them, on the tabs' line.
Between the pills the board shows and takes presses; a pill passes the
mouse's moves on, so a card dragged onto a page of the tree still moves.
The ground of ADR 0072 goes: the pills are readable over anything.

Over a page, and while floating, the sidebar keeps its one piece.

Rejected: one tall pill for the whole sidebar (the same band as the
ground, with a border), and pills on pages too (a page has no busy
background to stand out from; not needed now).

### The capsule lines up with the tabs

Beside a pinned sidebar, the capsule starts where the tabs do, 8 points
right of the board's edge. Without a pinned sidebar, it keeps its corner.

### Scenes are in the `@` menu

The `@` menu lists, after the documents, the scenes whose board's title
and name hold all the typed words (`@trip last`), four at most. `@page` and
`@db` list none; `@whiteboard` lists them with the boards. The link written
is the one of ADR 0069. `/scene`, and its search palette, are gone.

## Consequences

- No more need to work out whether something of the board is under the
  sidebar at each frame: that code is gone with the ground.
- A scene link is found where a mention is; the menu shows few scenes, so
  a big board doesn't flood it.
