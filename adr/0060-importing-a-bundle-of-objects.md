# ADR 0060: Importing a bundle of objects (Anytype)

- **Status**: accepted (2026-12-11). Alexandre tried the import on a real
  export.
- **Revised by**: [ADR 0074](0074-simple-tables-in-a-page.md) (simple tables stay tables).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0024](0024-importing-from-notion.md) (importing),
  [ADR 0059](0059-importing-a-workspace-backup.md) (databases with their
  views), [ADR 0023](0023-data-sources-and-view-blocks.md) (databases in
  pages).

## Context

Anytype has no page tree: everything is a typed object, linked to others. A
list shown in a page is a view over a type (a query) or over a hand-made set
of objects (a collection). What it exports is described in the
[study](../research/import-anytype.fr.md).

## Options

- **Markdown export**: it loses types, properties and views.
- **Any-Block v1 (JSON)**: the older format, close to the app's internals.
- **Any-Block v2** (chosen): documented and readable. Marked "Preview", so
  the reader accepts version `2.0` and refuses the others.

## Decision

**A fourth reader**, `ObjectBundleReader`, with `serde_json` only. Its code
names no product.

| In the export | In Atelier |
|---|---|
| Page, note, collection, query | Top-level page |
| Any other type (bookmark, task, custom) | A database named after it, its objects as rows |
| Property holding other objects | Text, their names |
| Date of creation and author, when the type's listing shows them | Date and text properties |
| Formula between dollars in a text | Inline equation |
| Property holding files | The files at the top of the row's page |
| Task status | Status property |
| View of a type | View of its database |
| List shown in a page (a query on one type) | View block of the database, with the list's own views |
| Collection shown in a page | Mentions of its objects, in order |
| List, calendar and graph views | Tables |
| Filters joined by "and" / by "or" | The same / left out |
| Equation / diagram embeds | Equation / code |
| Other embeds | Link |
| Columns, simple tables | Blocks one after the other; a bulleted line per row |
| Colours, callout icons, covers that aren't images | Left out |
| Templates, objects in the bin | Not imported |

Everything converted or left out is said in the import's report.

**A view block can have its own views.** `ImportedBlock::DatabaseView` now
holds a list of `ImportedView`; empty, the block shows the database's views.

**A collection isn't a database.** A row belongs to one database, and a
collection mixes objects of several types: turning it into one would take
them out of their own.

## Consequences

- An import under a whiteboard puts its documents on it, as cards, for
  every format. A database offers no import: it holds rows only.
- The task views of the export hide most columns: the imported views do too.
- Properties of pages and notes are lost.
- A list of all pages, or on several types, is left out: pages aren't a
  database.
- Sorts on dates of creation and change are left out.
- Not verified on a real export: filled number, date and choice properties
  of a custom type, board and gallery views, queries, filters.
