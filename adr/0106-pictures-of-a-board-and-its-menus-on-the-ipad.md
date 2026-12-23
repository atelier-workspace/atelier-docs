# ADR 0106: Pictures of a whiteboard, and its menus on the iPad

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-core`: `export/board_svg.rs`,
  `whiteboard/editing.rs` (`set_route`), `workspace/page_history.rs`
  (`document_facts`), `atelier-ffi/src/workspace.rs`; `atelier-ipad`:
  `Board/BoardPicture.swift`, `Board/BoardExport.swift`,
  `Shell/StyleBar.swift`, `Shell/BoardOptions.swift`, `Shell/Icon.swift`.

## Context

On the iPad, a lasso selected things and stopped there; the colour of a
shape and the route of an arrow could not change; nothing left a
whiteboard as a picture; and the icons were Apple's, not the desktop's.

## Decision

- **A lasso opens its menu** as soon as it is let go, under the selection:
  Create Scene, Copy As, Share As (PNG or SVG), Delete. Copying and sharing
  take the selection itself; no scene has to be made first. Aligning comes
  later. "Collapse to page" is a separate piece of work, still to design.
- **The bar over a selection** of shapes, sticky notes and arrows offers
  only what changes something: the colour for all, the route for arrows,
  the form and the fill for shapes. Ink, text or a section selected with
  them don't take it away. A sticky note keeps its form and is
  always filled, as on the desktop.
- **The board's options** (…, top right): Export Board (PNG, PDF), Export
  Scene (PNG, SVG), Move To, Move to Bin, then the size (what is stored,
  images included) and the last update. No "Open in new tab": the iPad app
  has one window and no tabs.
- **Pictures are drawn in the light colours**, whatever the appearance. A
  PNG and an SVG have no background; a PDF page has the board's.
  PNG and PDF are drawn by the app, with the board's own layers and
  PencilKit's ink. In a PDF, shapes and text stay sharp at any size and
  the ink is an image.
- **The SVG is the core's**, with SVG text instead of the HTML of the HTML
  export, which drawing apps don't read. SVG text doesn't wrap and the core
  has no fonts: the app gives each line's place. The desktop can use the
  same function later.
- **The icons are the desktop's files**, copied by
  `atelier-ipad/scripts/import-icons.sh`.

## Rejected

- *The SVG drawn by the app*: two apps, two drawings of the same board.
- *The HTML export's SVG*: its text shows only in a browser.
- *Exporting what is around a scene too*: a scene is the elements it was
  made of.

## Consequences

- An SVG uses the colours of the HTML export, a little different from the
  screen's; ink is drawn as plain lines of one width.
- Images and tables are cards in every picture, as on the iPad's board for
  now.
- An exported file is not encrypted. The app's temporary copy is deleted
  when the share sheet closes, or at the next launch.
- The iPad has no Bin screen yet: Move to Bin asks first, and Undo or a
  computer brings the board back.
