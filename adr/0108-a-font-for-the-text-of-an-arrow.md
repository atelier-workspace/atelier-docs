# ADR 0108: A font for the text of an arrow

- **Status**: accepted (2026-12-23)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md)
  (only shapes and free texts had a font) and
  [ADR 0091](0091-the-atelier-file.md) (which Atelier files are read).
- **Builds on**: [ADR 0037](0037-data-migrations-from-the-first-release.md)
  (migrations), [ADR 0082](0082-storing-documents-in-loro.md) (the
  synced copies), [ADR 0107](0107-pictures-of-a-board-and-its-menus-on-the-ipad.md)
  (the iPad's bar).
- **Implementation**: `atelier-core`: `whiteboard/saved.rs`,
  `storage/migrations/layout_26.rs`, `storage/format.rs`,
  `storage/atelier_file.rs`, `crdt/whiteboard.rs`,
  `atelier-ffi/src/workspace.rs` (`set_arrow_font`); `atelier-ipad`:
  `Shell/StyleBar.swift`, `Board/ElementsView.swift`; `atelier-desktop`:
  `editor/whiteboard_style_bar.rs`, `whiteboard_elements.rs`.

## Context

A shape and a free text choose between the blocks' three fonts; the text of
an arrow was always in the interface's. A whiteboard is saved with postcard,
which writes fields by position: one more field in an arrow changes the
saved format, and Atelier 0.1.0 is out, so what it saved must be read.

Also, `proto` already refused the Atelier files (`.atelier`) of 0.1.0,
since strokes went to format 2 (ADR 0093), although their strokes can be
read.

## Decision

- **An arrow has a font**, saved after its text; the interface's by default,
  as arrows looked before.
- **It is offered only when the arrow has text**: three buttons in the
  desktop's bar, also while the text is being typed; on the iPad, one
  button whose choices open out of it in a pill of their own, for the
  arrows with text among those selected.
- **Whiteboard format 4, database layout 26.** Opening an older workspace
  writes its whiteboards again in format 4, after a backup, in one
  transaction (ADR 0037). An older Atelier can't open it afterwards.
- **In the synced copies, only an arrow in another font than the
  interface's is written in the new format** (element value format 2).
  Every other element keeps format 1, byte for byte. Writing them all again
  would make changes nobody made, which could win over what another device
  did to the same arrows while offline.
- **Every Atelier file made since 0.1.0 can be imported, for good.** The
  import accepts each saved format from 0.1.0's to today's
  (`FormatVersions::OLDEST_READ`, never raised). A format that changes keeps
  a decoder for the older ones, for the files as well as for the
  migrations. Files made by older versions are kept in
  `tests/fixtures/atelier_files/` and imported by a test.

## Between an old and a new version

- Two devices exchange changes only at the same layout. Until both are
  updated, neither takes anything from the other, and each says which one
  has the older Atelier. So an older version can neither lose a font nor
  misread it.
- An arrow stays one value: when two devices change the same arrow at the
  same time, the later change wins whole, font included.

## Rejected

- *Converting a board when it is next saved*: the database would hold a mix
  of versions for years (ADR 0037).
- *A second kind of arrow, with a font*: no migration, but two kinds of
  arrows to handle everywhere.
- *The font kept apart from the arrow*: a copy or a merge could separate
  them.
- *A version of the element values raised for every element*: see above.

## Consequences

- The Mac and the iPad must be updated together to go on syncing.
- `decode_whiteboard` reads formats 3 and 4; layout 20 relies on it.
- A copied piece of whiteboard can't be pasted between two versions of the
  app running side by side (the clipboard's version goes to 2).
- An `.atelier` file made by this version can't be imported in an older one,
  which says so.
- The page and property values formats must keep an older decoder the day
  they change, like the whiteboards' and the strokes'.
