# ADR 0064: Exporting databases for Obsidian's Bases

- **Status**: accepted (2026-12-14)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0032](0032-never-lose-anything.md) (the Markdown export).
- **Builds on**: [ADR 0057](0057-importing-a-folder-of-markdown-notes.md)
  (reading an Obsidian vault), [research: Lydie in
  depth](../research/lydie-deep-dive.md) (a folder format written as a
  spec).
- **Implementation**: 2026-12-14, in `atelier-core/src/export/`:
  `base_file.rs` (new), `markdown_files.rs`, `mod.rs`, and
  `markdown.rs` for the callouts.

## Context

The Markdown export of ADR 0032 already reads well in Obsidian: standard
links, a database's rows as notes with their properties in the front
matter, equations. Three things were missing for a folder to feel like a
vault made in Obsidian:

- a database was a page with a frozen table and a CSV file: its views
  (sorts, columns, cards, board) were lost. Obsidian has "Bases", `.base`
  files that show the notes of a folder through live views;
- a callout came out as a plain quote;
- a date in a property was written between quotes, so Obsidian saw text,
  not a date to sort and filter.

## Options considered

### A. Keep the table and the CSV only

Nothing to build. The views stay lost.

### B. A `.base` file next to each database (chosen)

`Books.base` beside `Books.md`, with every view of the database. The
rows are the notes of the folder `Books/`.

### C. Obsidian's own wikilinks and a vault of its own conventions

Rejected again: ADR 0032 chose standard links, which every editor
follows, and Atelier's folder must stay readable without Obsidian.

## Decision

**Option B, and the two small fixes.**

- **The `.base` file** (Markdown exports only, not HTML). Its filter is
  `file.inFolder("<path of the database in the export>")`, so the export
  folder must be opened as the vault. Each view of the database becomes a
  view of the file:

  | Atelier | `.base` |
  |---|---|
  | Table | `type: table` |
  | Gallery | `type: cards` |
  | Board grouped by a select or status | `type: kanban`, `groupBy`, `groupOrder` (options in menu order) |
  | Board with nothing to group by | `type: table` |
  | Shown properties, in the view's column order | `order`, the title as `file.name` |
  | Sorts | `sort` (`property`, `direction: ASC` or `DESC`) |

  A property is named as its key in the rows' front matter: the bare name
  when it is a plain word, `note["Due date"]` otherwise. A name holding a
  quote or a backslash is left out. The first of two properties with the
  same name (ignoring case) is the only one written, as in the front matter.
- **Callouts** are written `> [!note] first line`, the other lines quoted
  below. Obsidian draws a boxed note. Our own reader (ADR 0057) reads the
  first line back as the callout's text. Only exports do this: the
  clipboard's Markdown is unchanged.
- **A single day** in a property is a plain YAML date (`Due: 2026-12-25`).
  A period stays text (Obsidian has no such type).
- **No dependency.** The YAML is written by hand, like the front matter.

## Consequences

- **Left out of the `.base` file**: the views' filters (they need
  translating into Obsidian's expressions), column widths, row limits,
  colours, and a view block's own views. Said here so they are not
  forgotten.
- The base shows every note under the database's folder, so a note inside
  a row's own folder (`Books/Dune/Notes.md`) appears as a row.
- **Not checked in Obsidian itself.** The syntax comes from Obsidian's
  documentation and from a real `.base` file of the test vault. What the
  documentation doesn't say, and was inferred: `note["Due date"]` for a
  name with spaces, and `sort` as a view key (the test vault's own file
  uses it). The first thing to do is to open an export in Obsidian
  (1.14 or later for boards).
- Tested by reading the files written, and by a round trip: an export read
  again as a vault by our own importer gives the same documents and the same
  callout.
- The importer still keeps a `.base` file as code (ADR 0057): turning one
  into a database again stays for later.
- No saved format changes.
