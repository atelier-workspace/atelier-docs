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
  To come: step 2, a link to each block concerned, which flashes it.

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
- It goes **next to what was imported**: last at the top level, or last
  under the page that received the import. With nothing to report, no page
  is written.
- Links use **`atelier://` addresses** in the ordinary link style. The app
  shows the document (⌘+click: in a new tab) instead of opening the
  address; a deleted page or one in the Bin gives a notice. Markdown and
  HTML exports keep the text alone.
- The bottom of the sidebar offers **"View report"**, which opens the page
  in a new tab, and **×**. The window and "Copy report" are gone.

## Consequences

- Saved pages now hold `atelier://` addresses: they must stay readable.
- Atelier 0.0.7 shows these links, and a click does nothing.
- A page's title in the report doesn't follow a later rename.
- Each import with conversions adds a page, to delete once read.
