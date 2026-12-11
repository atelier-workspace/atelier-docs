# ADR 0062: The import report is a page

- **Status**: accepted (2026-12-11)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0024](0024-importing-from-notion.md) (the report was a
  window, closed for good).
- **Builds on**: [ADR 0056](0056-tabs.md) (tabs),
  [ADR 0013](0013-text-styles-mentions.md) (links in the text).
- **Implementation**: step 1 on 2026-12-11 (the page and its links to
  pages): `internal_link.rs` and `workspace/import_report.rs` in the core,
  `editor/import_screen.rs` and `editor/link_editor.rs` in the desktop app.
  Step 2 the same day (links to blocks): `import/note.rs`,
  `workspace/importing.rs` in the core; `editor/block_flash.rs`.

## Context

An import reports every conversion it makes. The report was a window: once
closed, it was gone, although fixing what was converted takes time. With
tabs, it can stay open beside the imported pages.

## Options

- **A view of its own**, kept somewhere outside the pages: a new saved
  shape, and a screen that can't be searched or annotated.
- **An ordinary page**, written by the core at the end of the import: kept,
  searched, edited and deleted like any other.

For the links:

- **A new text style** for links inside Atelier: typed, but a new page
  format, a new workspace layout and a migration step.
- **The existing link style with an address of Atelier's own**,
  `atelier://page/<id>`: no saved format changes.
- **Mentions** for the pages: they follow renames, but every imported page
  would list the report in its backlinks.

## Decision

- The core writes an **"Import report" page** in the same undo step as the
  import: how many documents came in and when, the notes about the whole
  import, then a heading per page, linking to it, with its notes below.
- A note made about some blocks **links to each of them**, by their first
  words (ten at most, then how many more). Readers say where in the page
  each conversion happened; the writer ties it to the block made there.
  Something left out leads to the block just before the gap. Notes about
  the page as a whole (icon, cover, comments, properties) have no link.
- It goes **next to what was imported**: last at the top level, or last
  under the page that received the import. With nothing to report, no page
  is written.
- Links use **`atelier://` addresses** in the ordinary link style
  (`atelier://page/<id>`, followed by `/block/<id>` for a block). The app
  shows the document (⌘+click: in a new tab) instead of opening the
  address, opens the toggles hiding the block and makes it flash, as a
  search result does; a deleted page or one in the Bin gives a notice. Markdown and
  HTML exports keep the text alone.
- The bottom of the sidebar offers **"View report"**, which opens the page
  in a new tab, and **×**. The window and "Copy report" are gone.

## Consequences

- Saved pages now hold `atelier://` addresses: they must stay readable.
- Atelier 0.0.7 shows these links, and a click does nothing.
- A page's title and a block's first words in the report don't follow
  later changes. A block deleted since gives a notice.
- Each import with conversions adds a page, to delete once read.
