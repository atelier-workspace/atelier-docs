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

## Correction (2026-12-14, the same day)

Opening a first export in Obsidian showed a base with the right columns and
**no rows**. The export had been put in a folder of an existing vault
(`Reading list (Markdown)/`), so `file.inFolder("Reading list")`, a path from
the vault's root, matched nothing. Two decisions above are replaced:

- **Where**: the `.base` file now sits **in the folder of its rows**, named
  like the database (`Books/Books.base`), not beside its page.
- **Which rows**: the filter is `file.folder == this.file.folder`: the notes
  next to the `.base` file. No path is written, so the exported folder works
  wherever it is put in a vault, and a note inside a row's own folder
  (`Books/Dune/Notes.md`) is no longer taken for a row.

`this` is the base file itself when it is opened on its own, as Obsidian's
documentation describes it; to check in Obsidian. "The export folder must be
opened as the vault" no longer applies. The rest of the decision stands.

## Addition (2026-12-14, the same day)

In a vault the export showed three things for one database: the folder of
its rows with the `.base` file, and the page with a frozen table. The page
stays (links and mentions land on it, it holds the icon, other readers
need its table), but it now shows the live views to Obsidian: under its
title it embeds the base, `![[Books/Books.base]]` (the path from the
export's root, so two bases of the same name in a vault don't clash). The
table follows, for every other reader, who see the embed line as text.
Left out when the path holds `[`, `]`, `#`, `^` or `|`, which a wikilink
can't. HTML pages have no embed.

## Second correction (2026-12-14, the same day)

Two more things came out of using it:

- With 250 rows, the `.base` file was hard to find: it sat inside the rows'
  folder. It is back **beside its page**: `Books.base` next to `Books.md`.
- Reading the documentation again showed that the previous filter
  (`file.folder == this.file.folder`) would have been wrong for the page's
  embed: in an embedded base, `this` is the *page*, so it would have listed
  the notes next to the page, not the rows.

The filter is now: the notes whose folder is the folder named like the base,
in the base's own folder (`file.folder == if(…root…) + this.file.basename`).
The page and the base have the same name and folder, so it gives the same
rows opened on its own and embedded. A base at the root of a vault has a
folder the documentation doesn't describe (`/` or empty): both are handled.
Still to check in Obsidian: this filter on a base opened on its own, embedded
in its page, and at the root of a vault.

