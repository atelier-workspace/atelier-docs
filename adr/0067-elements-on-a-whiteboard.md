# ADR 0067: Elements on a whiteboard

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0023](0023-data-sources-and-view-blocks.md) (views of
  a database shown elsewhere), [ADR 0025](0025-whiteboard-skeleton.md) (the
  whiteboard and its cards),
  [ADR 0031](0031-selecting-cards-on-a-whiteboard.md) (the selection),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (upgrading a
  workspace), [ADR 0048](0048-two-panes-in-one-editor.md) (the side panel).
- **Extended by**: [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md)
  (scenes in pages, fonts, arrows that snap; format 3, layout 15).
- **Revised by**: [ADR 0095](0095-what-holds-an-arrow.md) (an arrow without
  a label goes with what held it; ink holds arrows).
- **Goes with**: [ADR 0068](0068-strokes-on-a-whiteboard.md) (what is drawn
  by hand).
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  - `atelier-core`: `whiteboard/`, `workspace/board_elements.rs`,
    `storage/migrations/layout_14.rs`.
  - `atelier-desktop`: `editor/whiteboard_*.rs`, `editor/linked_pages.rs`.

## Context

A whiteboard held cards of its sub-documents and nothing else. We want to
think on it: shapes with text, arrows, sections, tables, images, files,
and above all our own pages and databases, next to each other.

## Decisions

### One list of elements

Everything placed on a board is a `WhiteboardElement`: an id, a layer, a
frame and a kind (document, link, shape, text, section, connector, table,
image, file). Moving, copying, ordering and selecting are written once.
One list per kind was rejected: each of these rules would be written nine
times, and the order between kinds would need a tenth list.

The **layer** is apart from the order of the list. The list is the order of
the sub-documents in the sidebar: bringing a card to the front must not
reorder the sidebar. Sections are always under everything else.

### A sub-document or a link

A card either *is* what places a document in the tree (removing it sends
the document to the Bin), or is a **link** to a document that lives
elsewhere (removing it touches nothing). They look alike and are two kinds:
a flag would make it easy to delete a document by mistake.

### Documents shown by their content

- A page and a database can show their content. A whiteboard is always a
  card: a board drawn in a board could hold itself.
- The content is **read-only** on the board. A double-click opens the page
  or the row in the side panel, where the real editor is. Editing in place
  would need the whole editor to work at any zoom, and GPUI has no
  transformation that scales a drawn element.
- A database keeps its tabs and scrolls. Its views are copies, like a view
  block's (ADR 0023).
- A page shows its first 200 blocks, a gallery or a board its first 60
  cards: a preview, whose cost stays bounded.

### Arrows

An end is free or held by an element, on a chosen side or on the side that
faces the other end. The path is worked out from the frames, never saved.
When an element goes, its arrows stay with that end where it was; an arrow
that has lost both its elements goes too.

### Linked pages

A page joined to another document by an arrow lists it in its "Linked
pages" section, with the arrow's direction and label; a click shows the
arrow on its board. Like the mentions behind the backlinks, the pairs joined by a board
are kept in the workspace's index (`pages.connections`), so showing the
section opens no board.

### Snapping to the grid

Elements snap to the 18-unit dots; Cmd held lets go of them. Snapping by
default keeps a diagram tidy without effort, and the key keeps freedom one
finger away. Lines drawn by hand never snap.

### Scenes

A scene is a name and a list of element ids: no group, no frame. Moving its
elements moves the scene. Elements that are removed leave it, and a scene
left empty goes.

### Images from an address

The image is downloaded once, by the app's network module, and kept in the
workspace. Showing it from its address each time was rejected: it would
disappear offline or with the website, and tell that website each time the
board is looked at.

### Saved format

Whiteboard format 2, database layout 14. Layout 13 (0.0.9) is upgraded when
the workspace opens: each card becomes an element at the same place. A
version older than 0.0.10 refuses the upgraded workspace (ADR 0039).

## Left out

- The mind map (dropped) and sticky notes (not now).
- Editing a page on the board, rotating elements, groups.
- Seeing the inside of files other than images.

## Consequences

- A new kind of element or shape goes last in its enum, with a new format
  version.
- Drawing a page's content on a board is a second, simpler drawing of
  blocks: a new kind of block needs a line in `whiteboard_documents.rs`.
- Elements, arrows and scenes are named by ids that never change: sync
  (CRDT) will be able to merge two versions of a board element by element.
