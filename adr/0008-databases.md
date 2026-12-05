# ADR 0008: Databases

- **Status**: accepted (2026-11-17), revised 2026-11-19: values belong to
  the page, and a page entering a database is matched to its properties;
  first views 2026-11-26. Databases shown in pages: see
  [ADR 0023](0023-data-sources-and-view-blocks.md).
- **Revised by**: [ADR 0009](0009-no-migrations-before-first-release.md) (no migrations), [ADR 0023](0023-data-sources-and-view-blocks.md) (data sources and view blocks), [ADR 0047](0047-moving-rows-in-a-sorted-view.md) (moving rows in a sorted view).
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
  order); views can sort them differently. Only direct children are rows:
  the sub-pages of a row are not rows, and move with their page.
- Implementation (2026-11-19): a database document **is a page holding a
  `Database`** (`Page::database`: its properties and the order of its
  rows), with only its title block. Saving, the cache of loaded pages,
  undo and deletion then work for databases exactly as for pages. A page's
  values are `Page::properties`.

### Values belong to the page (revised 2026-11-19)

As in Notion, every page is the same object: a database only **defines**
properties, and **shows** the values its pages hold for them.

- A page keeps its values in its own `PagePropertiesValues`, by property id. Each
  value (a `PageProperty`) carries a **snapshot of its property**: a copy of its property's name and type, and of
  the chosen options (name, color, status group). So a page always knows
  what its values are, even away from the database that defined them, or
  after that database is deleted.
- A page created in a database has no values yet: its cells are empty.
- **Changes to a property** (rename, remove, options renamed, recolored or
  removed) apply to the pages **in** the database: their values and property snapshots
  follow. Pages that left keep what they had when they left.
- **A page that leaves its database keeps its values, hidden**: nothing
  defines them any more, so they are neither shown nor editable. Whether a
  value is hidden is computed (`Database::is_visible`), never stored.
  Hidden values stay forever: nothing proposes to delete them.
- Exports, sharing and AI only see visible values.

### A page entering a database is matched to its properties

When a page enters a database (moved from another database, from a page,
or anywhere), the core adapts **the page to the database**, never the
opposite. For each property of the database, in column order, it looks at
the page's values with the **same id** or the **same name** (ignoring
case, surrounding spaces and accents: "État" = "etat"):

1. first, values of the **same type**, the most recently edited one;
2. otherwise, values of another type that can be **converted**, the most
   recently edited one.

A page value fills one property at most. The original values stay in the
page (hidden if nothing shows them), so moving back restores them. Missing
select, multi-select or status options are **created** in the database
with their color; an existing option whose name matches (case and accents
ignored) is reused as it is. The matching is part of the move: undo
removes it, created options included.

**Conversions**, used by the matching and later when a property's type is
changed:

| From → to | Result |
|---|---|
| Same type | Copied (options mapped by id, then by name, created if missing) |
| Select, multi-select, status → one of the three | Options mapped by name; from several to one, the first is kept |
| Text, URL, email, phone → one of the four | Copied as text |
| Anything → text | The displayed text: "In progress, Done", "€1,234.50", "Yes" |
| Text → number | Only if the text is a number ("42") |
| Anything else | Nothing: the cell stays empty |

Every value records **when it was last edited**, relative to the page's
other values: a page going A → B → A with an edit in B comes back to A with
the edit from B, not A's older value.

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
- Implementation, first step (2026-11-26): `Database::views` holds the
  views in tab order, always at least one (a new database has a "Table"
  view). A `View` has a stable `ViewId`, a name, a `ViewLayout` (only
  `Table` for now) and the properties it hides. The title is never hidden;
  removing a property removes it from the views; the last view can't be
  removed. Hiding a property only changes what a view shows, never the
  values. Views change through `Workspace::edit_database`, so they are
  saved and undone with the database. The page format goes to version 9.
  Sorts, filters, column widths and conditional colors come next, as more
  settings of a view.
- Icons (2026-11-27): a property and a view can each have an icon, the
  same kind as a page's (an emoji or a symbol), shown before its name;
  without one, the type's or the layout's icon is shown. A value's
  property snapshot keeps the icon. The page format goes to version 10
  and the property values to version 2.
- Column widths (2026-11-27): a view keeps the widths chosen for its
  columns, between 80 and 800 pixels (`MIN_COLUMN_WIDTH`,
  `MAX_COLUMN_WIDTH`); setting a width brings it back within them. Page
  format version 11.
- Sorts (2026-11-27): a view lists sorts (`Sort { property, direction }`),
  most important first; a property is sorted by at most once. The pure
  `Database::rows_in_view` orders the rows; `Workspace::rows_in_view`
  gathers each row's title and values for it. Texts compare without case
  or accents (`comparable_text`, no new dependency), options by their place
  in the menu, statuses by group then place, unticked boxes first. Empty
  cells go last in both directions; rows the sorts find equal keep the
  manual order (a stable sort). Each cell is turned into a sort key once,
  before sorting. Created and last edited times sort as empty until pages
  keep their dates. Page format version 12. In the desktop app
  (`view_sorts.rs`): "Sort ascending" and "Sort descending" in the
  property menu, a "Sort" page in the view menu, one chip per sort under
  the tabs, and no drag handles while a view is sorted.
- Filters (2026-11-27, core): a view lists filters (`Filter { property,
  condition }`); a row is shown if it passes all of them (AND; OR and
  groups later). A property can be filtered more than once (a range), so
  filters are found by position. Conditions: is empty / not empty; text
  is, contains, does not contain (without case or accents); number =, >,
  <; is any of / none of some options; checked or not. A condition not
  filled in lets every row through. Removing an option takes it out of
  the filters; changing a type removes the filters that no longer fit.
  `Database::values_for_new_row` gives a new row the values its view's
  filters ask for, so it doesn't vanish. The times can't be filtered
  until pages keep their dates. Page format version 13. In the desktop
  app (`view_filters.rs`): "Filter" in the property menu, a "Filter" page
  and a page per filter in the view menu, and one chip per filter under
  the tabs. While a filter's text is typed, the table shows a draft of
  the view (`Workspace::rows_shown_by`); the text is saved once, as one
  undo step, when its page is left.
- Date property (2026-11-27, core): `PropertyType::Date` and
  `PropertyValue::Date { start, end }`, both added last, so the saved
  formats keep their versions. A value is a floating `CalendarDate` (ADR
  0014), or a period whose end is not before its start. Typed like a date
  after `@`, a period with `to` or `→`; edited from its dates written out
  (`2026-12-24 → 2026-12-28`); shown with `PropertyValue::date_label`.
  A text property converted to a date reads its text from the day of the
  change; a date converted to text keeps its written-out dates.
- Date sorts and filters (2026-11-27): dates sort by start, then end.
  Filters `DateIs`, `DateBefore`, `DateAfter`, `DateOnOrBefore`,
  `DateOnOrAfter` compare days (times ignored; a period covers its days)
  with a `DateTarget`: `Today`, `Tomorrow` and `Yesterday` stay relative,
  `Day` is fixed. Filtering is therefore seen from a `today` passed in:
  `rows_in_view`, `rows_shown_by` and `values_for_new_row` take it, which
  keeps the core pure and its tests fixed. In the desktop app, date cells
  are a plain text field for now (a proper date picker later).
- Databases inside a page (2026-11-27, core): `BlockKind::Database {
  database }`, added last (no new format version), shows a sub-database
  in its page. `BlockKind::linked_page` returns its database, so it is the
  sub-database's link like a page block: the trash, undo, moves and copies
  treat it the same way, and Markdown leaves it out like page blocks.
  `Workspace::create_sub_database` takes a `DatabaseDisplay` (`Inline` or
  `FullPage`). Its views are the database's own: per-block views come with
  linked views. A database restored from the trash comes back as a page
  link (the trash doesn't keep how its block looked); undo keeps it inline.
- Databases inside a page, desktop (2026-11-27): the table is drawn inside
  the block's own item of the page's list, so the list keeps one item per
  block (block selection, block drag, toggles and the cursor rely on it).
  Its rows are therefore not virtualized: a page shows at most 50 of them
  (`INLINE_ROW_LIMIT`), and a line opens the database in full page for the
  rest. The table code takes the database it draws; the sideways scroll is
  kept per database. The `/` menu offers "Database – Inline" and
  "Database – Full page".
- Gallery and board (2026-11-27, core): `ViewLayout::Gallery` and
  `ViewLayout::Board { group_by }`, added last (no new format version).
  The grouping property lives in the board's layout: switching to a table
  and back forgets it, and a new board groups by the first status, or else
  the first select (`default_group_by`). Only select and status group a
  board (a multi-select would put a card in several columns).
  `board_columns` puts the rows the view shows (filtered and sorted) into a
  "no value" column, then one column per option in menu order (a status's
  by group). `Workspace::move_card` sets or clears a card's value and,
  when the board isn't sorted, places it in the manual order. Removing or
  changing the grouping property leaves the board grouping by nothing.
- Gallery in the desktop app (2026-11-27): cards of 240 pixels in a grid,
  drawn in one item of the page's list (`ListItem::Gallery`, with its card
  count so the list measures it again); inside a page, at most 50 cards.
  No cover images on cards yet: the app keeps one decoded cover at a time.
- Board in the desktop app (2026-11-27): columns of 260 pixels side by
  side, drawn in one item of the page's list (`ListItem::Board`, with a
  fingerprint of its columns' sizes so the list measures it again when a
  card changes column); inside a page, at most 50 cards per column. Cards
  are the gallery's. "Group by" in the view menu; switching to the layout
  a view already has keeps its settings (a board keeps its grouping).
- Dragging cards (2026-11-27): plain mouse events, like the table's rows;
  the columns' and cards' bounds are recorded while drawn. A press that
  doesn't move opens the card's page (board cards have no click handler,
  so a drop never opens one). The drop calls `Workspace::move_card`, one
  undo step.

### Storage and performance

- The database document (properties and views) is saved like a page
  content, as versioned bytes: the page format goes to version 2 (a
  `database` field, last). Version 1 pages were read as ordinary pages
  until [ADR 0009](0009-no-migrations-before-first-release.md) dropped
  migrations before the first release.
- **A page's values are stored apart from its content**, in a
  `page_properties_values` table (page id, values as versioned bytes). Opening a
  database reads the values of its pages at once: a few MB for 10,000
  rows, sorted and filtered in memory in milliseconds. A row's blocks are
  loaded only when the row is opened. The layout goes to version 2 (the
  new table); a version 1 workspace got the table when opened, until ADR
  0009. The values
  of rows that are not loaded are kept in memory by the workspace while
  their database is in use (`Workspace::open_database`).
- The index gains the **last edited time** of every document, updated when
  its content or its values change.
- The table draws only the visible rows: header, rows and "+ New page" are
  items of the editor's scrolling list, after the title.

### Undo

Changing a value, a property or a view is undoable like editing a page:
the history keeps the previous state of what changed (a row's values, or
the database's properties and views), as in ADR 0005.

### Where databases appear

1. **Full page** first: a database opened like a page, with its views as
   tabs.
2. **In a page** later: a block showing a view of a database, created
   there or already existing elsewhere (a "linked view").

### Duplicating a database (later)

Two actions, as in Notion: **Duplicate** (properties, views and pages; the
copies' values are attached to the new properties) and **Duplicate without
content** (properties and views only).

## Consequences

- The core gets a `database` module: properties, values, views, and the
  rules of a database (`validate`).
- The storage schema changes (new table, new column): the database gets a
  migration and its schema version goes up.
- The desktop app gets a table view with editable cells, then gallery and
  board views.
- Nested blocks (ADR 0004, step 2) stay independent and come after.
- Matching names ignores accents through Unicode normalization: new
  dependency `unicode-normalization` (MIT or Apache-2.0, from the
  unicode-rs team, like `unicode-segmentation`).
- Open points, to settle while building:
  - "most recent wins" is the rule for now; we'll see how it feels in use;
  - numbers stored as `f64` can show rounding (0.1 + 0.2); fine for display
    and sorting, to revisit if money calculations (rollups, formulas)
    arrive;
  - how a row's properties are shown and edited at the top of the row's
    page: settled on 2026-11-19, one line per property (icon, name, value)
    under the title, edited like the table's cells.
