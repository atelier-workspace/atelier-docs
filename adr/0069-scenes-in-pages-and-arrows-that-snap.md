# ADR 0069: Scenes in pages, fonts and arrows that snap

- **Status**: accepted (2026-12-14)
- **Revised by**: [ADR 0075](0075-sidebar-in-pills-and-scenes-in-the-mention-menu.md)
  (scenes are linked from the `@` menu, not `/scene`) and
  [ADR 0108](0108-a-font-for-the-text-of-an-arrow.md) (an
  arrow's text has a font too; format 4, layout 26).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0067](0067-elements-on-a-whiteboard.md) (elements,
  arrows, scenes), [ADR 0013](0013-text-styles-mentions.md) (mentions),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (migrations).
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-core`: `whiteboard/`, `block/marks.rs`, `page/mentions.rs`,
  `storage/migrations/layout_15.rs`. `atelier-desktop`:
  `editor/whiteboard_marks.rs`, `editor/growth.rs`,
  `editor/whiteboard_scenes.rs`, `preferences.rs`.

## Context

The first whiteboards with elements were tried for an evening. Scenes were
out of reach from pages, texts had one font, and an arrow had to be dropped
on an element to hold on it, with nothing showing where.

## Decisions

### A page links to a scene

`/scene` lists the scenes of every whiteboard; the chosen one is written in
the text as an inline object, like a mention: an icon, then
`Board - Scene`. It keeps two ids, the board's and the scene's, and no
name: renaming either changes the link. A click opens the board and glides
to the scene.

- The scene counts as a mention of its board: the board's backlinks and
  its deletion work without new rules.
- A scene removed from its board leaves a link to the board; a click says
  that the scene is gone.
- The names of the scenes are kept in the workspace's index
  (`pages.scenes`), as `pages.connections` is: drawing a page that names a
  scene doesn't load the board.
- A web link to an internal address was rejected: its text would go stale,
  and the address would mean nothing outside the app.

### The fonts of the blocks

Shapes and free texts take one of the three fonts of the blocks (sans,
serif, mono), with the same type (`BlockFont`): one list of fonts in the
whole app.

### Arrows snap to dots

While an arrow's end is moved, the dots of the elements within 48 pixels
grow around the pointer. Released there, the end holds on the nearest one.
Until then it stays under the pointer: an arrow that jumps from dot to dot
before being released is hard to aim.

- Near the middle of an element, the end holds on the element itself, and
  the side follows the other end, as before.
- **Auto snap** turns it off, in the arrows' list and in an arrow's style
  bar. Cmd held (Ctrl on Linux) turns it off for one gesture. The choice
  is kept on the device (`preferences.txt`), not in the workspace: it is a
  way of working, not content.
- The reach is in pixels of the screen, not of the canvas: it feels the
  same at every zoom.

### Curved by default, round elbows

An arrow is curved unless another route is chosen. The corners of elbowed
arrows are rounded in the path itself (12 units, less on short pieces), so
pressing, labels and exports follow what is drawn.

### Saved format

Whiteboard format 3, database layout 15. The fonts are added last to a
shape and a text; layout 14 is upgraded when the workspace opens.

Nothing at layout 14 was released, so [ADR 0009](0009-no-migrations-before-first-release.md)'s
spirit would allow a change without a step. A step was written anyway:
the workspaces used to try 0.0.10 are already at layout 14, and must not
be lost. The page format doesn't change: the new kind of inline object is
last in its enum.

## Consequences

- `storage` and `whiteboard` may now use `block` in the core's table of
  modules: a board uses the blocks' fonts, and the step converts them.
- A copied board keeps the ids of its scenes, so that a page copied with it
  links to the copy's scene.
