# ADR 0059: Importing a workspace backup (AppFlowy)

- **Status**: accepted (2026-12-10). Alexandre tried the import on a real
  backup.
- **Revised by**: [ADR 0074](0074-simple-tables-in-a-page.md) (simple tables stay tables).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0024](0024-importing-from-notion.md) (importing),
  [ADR 0057](0057-importing-a-folder-of-markdown-notes.md) (one reader per
  format), [ADR 0023](0023-data-sources-and-view-blocks.md) (databases in pages).

## Context

AppFlowy offers a Markdown export, a CSV export and a workspace "Backup"
(a `.zip`). The backup holds every document as JSON, with the files added
to pages. Its content, checked on a real backup, is described in the
[study](../research/import-appflowy.fr.md).

## Options

- **Markdown and CSV exports**: simple to read, but they lose whole
  sentences, nesting, database types and views.
- **The binary objects of the backup**: complete, but need a CRDT library
  and its schema.
- **The JSON of the backup** (chosen): complete for what is imported, and
  read with `serde_json`, already a dependency.

## Decision

**A third reader.** `WorkspaceBackupReader` reads the `.zip`, or the folder
it was unpacked into. Its code names no product.

| In the backup | In Atelier |
|---|---|
| Space | Top-level page |
| Page, sub-page, mention | Page, sub-page, mention |
| Callout, toggle, toggle heading, equation, code | The same |
| Image or file kept in the backup | Image or file block |
| Image or file kept on the web | Link |
| Embedded content (Google Drive…) | Text with a link |
| Columns, simple tables | Blocks one after the other; a bulleted line per row |
| Text and highlight colours, alignment, colour covers | Left out |
| Database (met once per view) | One database, with every view |
| Table, board, gallery views | The same |
| Calendar, list, chart views | Tables |
| Sorts, hidden columns, column order and widths | The same |
| Filters joined by "and" / by "or" | The same / left out |
| Checklist property | To-dos at the top of the row's page |
| Relation | Text (the related rows' titles) |
| Rollup, created by | Empty text property |
| Diagrams (code in the Mermaid language) | Code, as written |
| Meeting blocks | Their text |
| Chats | Left out |

Everything converted or left out is said in the import's report.

**An imported database holds its views.** `ImportedDatabase` had the sorts,
widths and board column of a single view; it now holds a list of
`ImportedView`, which the shared writer creates.

## Consequences

- Pages in the Bin aren't part of a backup, so they can't be imported.
- Favourites aren't kept.
- Not verified on a real backup: video, audio, PDF, a filled "Files &
  media" property, columns, comments, people, formulas and AI properties,
  image covers, and every filter condition but "text contains".
- The backup format isn't documented by AppFlowy: a later version may
  change it.
