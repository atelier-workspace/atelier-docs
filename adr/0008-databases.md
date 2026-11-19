# ADR 0008: Databases

- **Status**: accepted (2026-11-17)
- **Deciders**: Alexandre, Claude

## Context

Databases are an essential feature (see the product spec,
`product/features/databases.fr.md`): Alexandre wants them to work like
Notion's. A database defines **properties** once; every page of the database
then has a value for each of them. The database is shown as a table first,
then as a gallery and a board.

What already exists:

- a workspace whose index (`DocumentInfo`) is always in memory and whose
  page contents are loaded on demand (ADR 0004);
- the index has a `kind` column ready for other document kinds, and
  contents are saved as versioned bytes (ADR 0007);
- undo works with page snapshots (ADR 0005);
- document ids are UUIDv7s, which carry their creation time.

## Decision

### A database is a document, its rows are pages

- `DocumentKind` gains `Database`. A database lives in the workspace tree
  like a page: in the sidebar, inside a page (through a page block), deleted
  and undone the same way.
- **Each row is a real page**, whose parent is the database. It can be
  opened and written in, like any page. Its properties are shown above its
  content.
- The sidebar shows databases but not their rows (a database may have
  thousands).
- Rows are ordered by their position among the database's children (manual
  order); views can sort them differently.

### Properties

A property is defined once, in the database:

```rust
struct Property {
    id: PropertyId,          // stable, so renaming keeps every value
    name: String,
    kind: PropertyType,      // with its settings, see below
}
```

| Type | Value stored in each page | Settings in the database | When |
|---|---|---|---|
| Title ("Name") | the page title | — | Now: always present, always first, can be renamed, not deleted |
| Text | text | — | Now |
| Number | a number (`f64`) | display format: integer, decimal places, percent, currency (€, $, £…) | Now |
| Select | one option | options (name, color) | Now |
| Multi-select | several options | options (name, color) | Now |
| Status | one option | options in three groups: To-do, In progress, Complete | Now |
| Checkbox | ticked or not | — | Now |
| URL | text | — | Now |
| Email | text | — | Now |
| Phone | text | — | Now |
| Created time | nothing: read from the page id (UUIDv7) | date format | Now, read-only |
| Last edited time | nothing: read from the index | date format | Now, read-only |
| Date | a date, an optional time and end | date format | Later, with the date object |
| Files | files | — | Later, with encrypted media |
| Relation, rollup, formula | — | — | Later: they link databases together and need their own design |

- Values are a `PropertyValue` enum, one variant per stored type. A page
  with no value for a property shows an empty cell.
- **A number's format only changes how it is displayed**: changing it never
  touches the stored values.
- Select, multi-select and status options have their own ids
  (`SelectOptionId`), so renaming an option keeps every value pointing to it.
- Deleting a property removes its values from every page (undoable).
- Changing a property's type converts what can be converted (a number to
  text, a select to text…) and empties the rest, after a confirmation.

### Views

A database has one or more views; each view has a name and a type, and its
own visible properties, column order and widths, sorts and filters.

- **Table** first, then **Gallery** (cards in a grid), then **Board**
  (columns by select or status). Other views (list, calendar, timeline)
  later.
- Choosing which rows a view shows, and in which order, is a pure function
  in the core: rows and their values in, ordered row ids out. It is tested
  on its own.

### Storage and performance

- The database document (properties and views) is saved like a page
  content, as versioned bytes.
- **The property values of the rows are stored apart from the rows'
  content**, in a `row_values` table (row id, database id, values as
  versioned bytes). Opening a database reads them all at once: a few MB
  for 10,000 rows, sorted and filtered in memory in milliseconds. A row's
  blocks are loaded only when the row is opened.
- The index gains the **last edited time** of every document, updated when
  its content or its values change.
- The table draws only the visible rows (all rows have the same height).

### Undo

Changing a value, a property or a view is undoable like editing a page:
the history keeps the previous state of what changed (a row's values, or
the database's properties and views), as in ADR 0005.

### Where databases appear

1. **Full page** first: a database opened like a page, with its views as
   tabs.
2. **In a page** later: a block showing a view of a database, created
   there or already existing elsewhere (a "linked view").

## Consequences

- The core gets a `database` module: properties, values, views, and the
  rules of a database (`validate`).
- The storage schema changes (new table, new column): the database gets a
  migration and its schema version goes up.
- The desktop app gets a table view with editable cells, then gallery and
  board views.
- Nested blocks (ADR 0004, step 2) stay independent and come after.
- Open points, to settle while building:
  - numbers stored as `f64` can show rounding (0.1 + 0.2); fine for display
    and sorting, to revisit if money calculations (rollups, formulas)
    arrive;
  - how a row's properties are shown and edited at the top of the row's
    page.
