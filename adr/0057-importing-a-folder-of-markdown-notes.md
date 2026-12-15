# ADR 0057: Importing a folder of Markdown notes (Obsidian)

- **Status**: accepted (2026-12-10). Alexandre tried the import on a test
  vault and validated the choices and the `serde_json` dependency.
- **Revised by**: [ADR 0074](0074-simple-tables-in-a-page.md) (simple tables stay tables).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0024](0024-importing-from-notion.md) (importing),
  [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards).
- **Revises**: [ADR 0013](0013-text-styles-mentions.md) (opening links),
  [ADR 0024](0024-importing-from-notion.md) (where an import starts).

## Context

Obsidian keeps notes as Markdown files in a folder, the "vault", with
attachments, canvases (JSON) and settings. Plugins add conventions inside
the files (boards, tasks, drawings). There is no export to ask for: the
folder is the data. What it can hold is listed in the
[study](../research/import-obsidian.fr.md).

## Decision

**A second reader, one writer.** The writer of ADR 0024 now reads through
a small trait (`ImportReader`); `MarkdownFolderReader` is the reader of a
folder of linked Markdown notes. Its code names no product.

| In the vault | In Atelier |
|---|---|
| Folder | Page with sub-pages; a note of the folder's name is that page |
| Note | Page |
| `[[link]]`, Markdown link, `obsidian://` address | Mention, resolved by path, name, then alias |
| Properties (frontmatter) | A closed "Properties" toggle at the top; unreadable ones kept as code |
| Attachment | Image or file block; unused files are counted, not imported |
| Board note (Kanban plugin) | Database with a board view |
| Dates of tasks | Dates; due dates have a reminder |
| `.canvas` | Whiteboard |
| `.base`, queries, diagrams | Code, as written |
| Drawing (Excalidraw plugin) | Its texts, and the file attached |

**Canvas to whiteboard.** A document has one place in the tree, so a card
showing a note **moves the note** onto the first whiteboard showing it.
Every other card (text, address, file, a note already placed) becomes a
small page. Arrows and groups are left out and reported.

**Dependencies.** `serde_json` reads canvas files (MIT OR Apache-2.0). The
Markdown and the properties are read by our own code: the properties
notes apps write are flat, and the notes use syntax (wikilinks, callouts,
comments) a general Markdown library doesn't know.

**The app.** Settings has one "Import…" button, and `/import` does the
same: a window with a tab per app, each with an area to drop an export
on. From Settings the import goes to the top level, from `/import` under
the open page.

**Links open on a click** (before: Cmd+click only). The pointer shows a
hand over links and mentions, and a mention shows its page's icon.

## Consequences

- Plugins are not tracked version by version: an import happens once, and
  what is no longer recognised stays text. What is supported is listed in
  the [study](../research/import-obsidian.fr.md).
- Placing the cursor inside a link takes the keyboard, or a selection
  started beside it.
- To revisit when whiteboards hold text and arrows: canvases without
  small pages, arrows, groups, and notes shown without moving them.
- Tables become one bulleted list item per row until a table block exists.
- Not measured: very large vaults. The list of files is read at once when
  the import starts.
