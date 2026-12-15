# ADR 0078: Whiteboard previews in pages

- **Status**: accepted (2026-12-15)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md)
  (scenes, and a page linking to one),
  [ADR 0023](0023-data-sources-and-view-blocks.md) (a block that shows a
  document living elsewhere), [ADR 0013](0013-text-styles-mentions.md)
  (mentions and backlinks).
- **Implementation**: built in steps, on `feat/whiteboard-preview`.
  Step 1 (the core), 2026-12-15: `atelier-core`: `block/embed.rs`,
  `block/kind.rs`, `page/whiteboard_embeds.rs`,
  `workspace/whiteboard_embeds.rs`, `Whiteboard::content_bounds`.
  Step 2a (drawing), 2026-12-15: `atelier-desktop`:
  `editor/whiteboard_previews.rs`. Step 2b (inserting from the `/` menu,
  a palette that chooses the board then its scene), 2026-12-15:
  `editor/page_palette.rs`. Step 2c (the pill: alignment, source, and
  open, copy, duplicate, delete), 2026-12-15: `editor/whiteboard_previews.rs`,
  `editor/page_palette.rs`, three alignment icons. Resizing the frame by
  dragging came after. Step 3 (the opening), 2026-12-15:
  `editor/whiteboard_opening.rs`, `editor/whiteboard_previews.rs`. A click
  on a preview works in two moves: its frame grows over the page to the
  edges of the page card (the page stays as it is, and waits); then the
  board opens from those edges to the window's, the card's corners
  flattening while the camera goes to the framing of what the preview
  showed. Reduced motion, an empty board, or a preview not drawn yet skip
  it. Step 4 (resizing), 2026-12-15:
  `editor/preview_resize.rs`. The frame's bottom edge, side edges and
  corners are dragged to resize it, within the core's limits and the text's
  width; a centred frame changes twice as fast, a side of a full-width
  frame makes it left-aligned, a double click gives back the default size,
  and Escape cancels. It is saved as one undo step on release. Step 5 (the way back),
  2026-12-15: `editor/whiteboard_previews.rs`. Back from a board opened out
  of a preview plays the opening backwards: the board shrinks to the page
  card, then the page shows and the board's picture shrinks into the
  preview, with the same one zoom. It only applies to Back (button,
  shortcut, swipe); with reduced motion, a preview gone or off the window,
  or a board opened another way, Back is immediate.

## Context

A page can link to a scene of a whiteboard, but only as a line of text.
To show what a scene looks like, the page needs a picture of it that stays
true while the board changes, framed like an embedded frame in a design
tool.

## Decisions

### One block, for a scene or a whole board

`BlockKind::WhiteboardEmbed { whiteboard, scene, frame }`. `scene: None`
shows the whole board, `Some(..)` frames one scene. One type covers both,
like a view block covers any database.

- It is **not the board's link**: deleting the block never touches the
  board (as for a view block).
- It **counts as a mention** of its board: `Page::mentioned_pages` lists
  it, so the backlinks, the index and the deletion of a board work without
  new rules.
- A board deleted for good takes its previews out of the pages
  (`Page::remove_mentions_of`), like it takes its mentions; undo brings them
  back with the board.
- A scene removed from its board is not an error of the block: the app
  shows the whole board. A board in the Bin can't be chosen as a source.
- Copying a page with its board makes the preview show the copy.

### The frame

`EmbedFrame { align, width, height }`: where the frame sits in the text
(left, centre, right or full width, the default) and its size in pixels.
The content is fitted inside the frame, so the size is the user's choice,
not the scene's proportions. Sizes are kept between 160×120 and
4000×4000 (`EmbedFrame::clamped`); a saved page with a frame outside the
limits is refused (`InvariantError::InvalidEmbedFrame`).

### Made by the workspace

The preview needs a board that exists, so only the workspace makes one
(`Workspace::place_whiteboard_embed`, `change_embed_source`,
`set_embed_frame`), and `BlockKind::needs_a_document` is true for it: the
page never turns a block into one.

### Saved format

The new variant is added **last**: page format 17 and database layout 16
don't change, and no step is needed (same as ADR 0069).

### Exports

Markdown and HTML write the preview as a link to its board; a picture of
it is left for later.

## Consequences

- The app draws a read-only miniature from the board in the workspace,
  with its own camera fitted to the scene (next steps).
- Opening a preview reuses the glide of ADR 0069; a zoom of the frame into
  the board is a later step.
