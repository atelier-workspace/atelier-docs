# Data model

> [Home](../README.md) › [Architecture](README.md)

Pages in a workspace, sub-pages as page blocks, and blocks as a tree:
[ADR 0004](../adr/0004-pages-and-block-tree.md). Databases, their
properties, views and rows: [ADR 0008](../adr/0008-databases.md); data
sources and databases shown in pages: [ADR 0023](../adr/0023-data-sources-and-view-blocks.md)
(proposed).

```mermaid
erDiagram
    WORKSPACE ||--o{ PAGE : contains
    PAGE ||--o{ PAGE : "sub-pages"
    PAGE ||--o{ BLOCK : contains
    BLOCK ||--o| PAGE : "page block / link"
    PAGE ||--o| DATABASE : "can be"
    DATABASE ||--|| DATA_SOURCE : "holds one"
    DATA_SOURCE ||--o{ PROPERTY : schema
    DATA_SOURCE ||--o{ PAGE : "rows"
    DATABASE ||--o{ VIEW : views
```

- **Identifiers**: UUIDv7 (time-sortable, generated offline without
  collisions).
- **One CRDT document per page.** It holds the page's blocks (an ordered
  tree) and, if the page is a database row, its property values.
- **Database = a workspace document with a data source and views.** Its
  data source holds its properties and the order of its rows (ADR 0023). Each row is
  a real page whose parent is the database: you can open it and write in it.
  Row values are stored apart from row contents (ADR 0008).
- **View**: type (table, gallery, board…), visible properties, sorts,
  filters. Stored in the database's document.
- **The page tree** (parent, order) lives in a separate "workspace" document.
  Moving a page only touches that document.
- **Attachments**: encrypted blobs addressed by their hash, outside the CRDT,
  synced separately.

**Why one document per page:** we only load what we display. We sync and
encrypt page by page. And the AI sandbox naturally works at the document
level.
