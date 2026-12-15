# Data model

> [Home](../README.md) › [Architecture](README.md)

Pages in a workspace, sub-pages as page blocks, and blocks as a tree:
[ADR 0004](../adr/0004-pages-and-block-tree.md). Databases, their
properties, views and rows: [ADR 0008](../adr/0008-databases.md); data
sources and databases shown in pages: [ADR 0023](../adr/0023-data-sources-and-view-blocks.md);
whiteboards and their cards: [ADR 0025](../adr/0025-whiteboard-skeleton.md).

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
    WORKSPACE ||--o{ WHITEBOARD : contains
    WHITEBOARD ||--o{ CARD : "places"
    WHITEBOARD ||--o{ ELEMENT : "shapes, texts, arrows, tables…"
    WHITEBOARD ||--o{ STROKE : "drawn by hand, in tiles"
    CARD ||--|| PAGE : "opens (page, database or whiteboard)"
    BLOCK ||--o| WHITEBOARD : "page block / link"
    BLOCK ||--o| DATABASE : "view block (shows, not owns)"
```

- **Identifiers**: UUIDv7 (time-sortable, generated offline without
  collisions).
- **One saved document per page, whiteboard or database.** Today a page is
  saved whole, as versioned bytes (postcard), at each save: its blocks
  (a flat list with a depth per block, ADR 0004) and, for a database, its
  data source and views. A row's property values are saved apart
  (`page_properties_values`). With sync, each document becomes a CRDT
  document ([sync](sync.md)).
- **Database = a workspace document with a data source and views.** Its
  data source holds its properties and the order of its rows (ADR 0023). Each row is
  a real page whose parent is the database: you can open it and write in it.
  Row values are stored apart from row contents (ADR 0008).
- **Whiteboard = a workspace document of its own, not a page** (ADR
  0025). Its children are the documents placed on it as cards (pages,
  databases, whiteboards), in the order of the cards. Everything placed on it is an
  **element** with an id, a layer and a frame
  ([ADR 0067](../adr/0067-elements-on-a-whiteboard.md)); the **strokes**
  drawn by hand are saved apart, by tile of the canvas, in
  `whiteboard_strokes` ([ADR 0068](../adr/0068-strokes-on-a-whiteboard.md)).
  The documents an arrow joins are kept in the index (`pages.connections`).
  A page links a whiteboard with a page block, like a sub-page.
- **View**: layout (table, gallery, board), shown properties, sorts,
  filters. A database's own views are stored in its document; a **view
  block** in a page keeps views of its own (ADR 0023).
- **The tree** (parent, order) is kept in the index (the `pages` table, one
  row per document, with its parent and position); the parent's content
  says how it lists the child (a page block, a card, a row) — see
  [the `links` module](core.md#where-documents-live-in-the-tree-the-links-module).
- **Assets** (images, files): kept whole in the encrypted database (table
  `assets`, ADR 0017), outside the documents that show them.

**Why one document per page:** we only load what we display, and later
we sync page by page. And the AI sandbox naturally works at the document
level.
