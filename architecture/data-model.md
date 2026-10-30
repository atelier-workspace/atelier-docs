# Data model

> [Home](../README.md) › [Architecture](README.md)

Pages in a workspace, sub-pages as page blocks, and blocks as a tree:
[ADR 0004](../adr/0004-pages-and-block-tree.md).

```mermaid
erDiagram
    WORKSPACE ||--o{ PAGE : contains
    PAGE ||--o{ PAGE : "sub-pages"
    PAGE ||--o{ BLOCK : contains
    BLOCK ||--o| PAGE : "page block / link"
    PAGE ||--o| DATABASE : "can be"
    DATABASE ||--o{ PROPERTY : schema
    DATABASE ||--o{ VIEW : views
    DATABASE ||--o{ PAGE : "rows"
```

- **Identifiers**: UUIDv7 (time-sortable, generated offline without
  collisions).
- **One CRDT document per page.** It holds the page's blocks (an ordered
  tree) and, if the page is a database row, its property values.
- **Database = page + schema + views.** Each row is a real page, as in Notion:
  you can open it and write in it.
- **View**: type (table, grid, cards…), filters, sorts, grouping, visible
  columns. Stored in the database's document.
- **The page tree** (parent, order) lives in a separate "workspace" document.
  Moving a page only touches that document.
- **Attachments**: encrypted blobs addressed by their hash, outside the CRDT,
  synced separately.

**Why one document per page:** we only load what we display. We sync and
encrypt page by page. And the AI sandbox naturally works at the document
level.
