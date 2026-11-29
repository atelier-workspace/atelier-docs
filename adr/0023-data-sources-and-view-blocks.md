# ADR 0023: Data sources and view blocks

- **Status**: accepted (2026-11-29); every step done the same day. Two
  points stay open (see the end).
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0008](0008-databases.md) (databases inside a page,
  2026-11-27: a database shown in a page was a sub-database of that page,
  and its views were the database's own).

## Context

A database can be shown inside a page since 2026-11-27
(`BlockKind::Database { database }`). Today that block can only show a
database **created there**: the database becomes a sub-page of the page,
deleting the block sends the whole database to the trash, and the block
shows the database's own views.

Three needs don't fit:

- **Showing an existing database in another page**, without copying its
  data. A workspace should never hold the same data twice.
- **Importing from other apps** (Notion first). Notion exports a page that
  shows a database elsewhere ("linked view") together with a full copy of
  that database: the same rows, with the same ids. The import must create
  the database once and point every view at it.
- **Several views of one database in several pages**, each page with its
  own filters and sorts, without one page changing what another shows.

Notion calls the data behind a database a **data source**: its properties
and its rows. A database shows a data source through views, and a view can
live in any page.

## Options

1. **Keep a database shown in a page as a sub-page of that page** (today),
   and add a separate "linked view" block for databases that live
   elsewhere. Two blocks that look the same but behave differently when
   deleted; the sidebar shows the database under the page as well as the
   page itself.
2. **Synced views**: a block shows the database's own views, and a change
   made in the page changes the database everywhere. Rejected by
   Alexandre: hard to follow for the user (a filter added in one page
   appears in others).
3. **A view block with its own views, copied, never synced; data sources
   kept apart from the pages that show them** (chosen).
4. **Notion's full model**: a database holding several data sources.
   Rejected by Alexandre (2026-11-29): a database is one data source, and
   always will be.

## Decision

### Words

- A **data source** is the data: properties and rows. It is today's
  `Database` without its views.
- A **database** is a document holding **exactly one** data source and its
  views (tabs). The database's document id is therefore the data source's
  id: a view never needs another one.
- A **view block** is a block in a page that shows a data source, with
  **its own views**. It points at the database by its document id. It
  replaces the inline `BlockKind::Database`.

### Views are copies

- A view block's views belong to the block. Changing them (filter, sort,
  hidden property, layout, width) never changes the database's views, and
  changing the database's views never changes a block.
- **Push to data source**: right-click on a view block's tab adds a copy of
  that view to the database, as a new view (its name gets a number if the
  database already has a view of that name). Nothing is ever synced
  silently.
- Changing the **data** (values, properties, rows) from a view block
  changes the data source, so every view everywhere shows it: only views
  are copies, never data.

### Creating a database in a page

`/Database – Inline` asks where the data comes from:

- **New data source**: creates a new database (one property, the title)
  and a view block with one table view.
- **Existing data source** (searched by name): the block starts with a
  **copy of one of the database's views**, chosen in a list, or with a
  **new view** (a table showing every property).

`/Database – Full page` is unchanged: the new database is a child of the
page, shown as a link to open it.

### Where the database lives, and the sidebar

- A database created by **New data source** in a view block is stored at
  the **root** of the workspace tree, not under the page.
- It is **not listed** at the root of the sidebar while a view block shows
  it. Instead, the page that holds the block lists **one entry** among its
  children: "*Database name* – *view name*" (the block's first view).
  Clicking it opens the page and scrolls to the block.
- When no view block shows it any more (blocks deleted, pages trashed), the
  database is listed at the root, so it can never be lost.
- A full-page database keeps its place in the tree, as today.

### Deleting

- **Deleting a view block never deletes data.** ⌘Z puts the block back.
- A database sent to the trash leaves its view blocks in place: they show
  "This data source is in the trash", with **Restore**.
- Deleting a database for good leaves the blocks showing "This data source
  was deleted"; the user removes them.

### Duplicating a page

- A view block is copied with its views: the copy shows the **same** data
  source.
- A **child** database (a full-page database under the page) is
  duplicated with the page, rows included, as pages are today. Above
  **100 rows**, the app asks whether to copy the rows or only the
  properties and views ("Duplicate without content", already planned in
  the product spec).

### Importing

An importer creates each data source **once per import**, keyed by the
id the other app gives it. A database found twice in one import (Notion
exports the database with every page that shows it) becomes one database
and as many view blocks. Two separate imports of the same database create
two databases; the import report says so. No other app's id is kept in
the workspace.

### Saved format

The view block changes shape (step 2): the page format gets a
new version, and older workspaces are refused with a clear error, without
migration ([ADR 0009](0009-no-migrations-before-first-release.md)).

## Steps

1. **Split the data source out of `Database`** (core, refactoring): a
   `DataSource` (properties, rows) held by `Database` beside its views.
   No visible change, and the same saved bytes (postcard writes a nested
   struct's fields in a row), so no new format version yet.
   Done 2026-11-29: `DataSource` (`database/data_source.rs`) holds the
   properties and rows; `Database::source()` and `source_mut()` lend it.
   The three changes that also tidy the views (`remove_property`,
   `change_property_type`, `remove_option`) stay on `Database`; their
   `DataSource` versions are `pub(super)`. A test checks that a database is
   still saved as its properties, rows and views in a row.
2. **View blocks**, in three parts (decided 2026-11-29):
   - **2a** (core, no visible change, same saved format): the view
     changes work on any list of views with the data source that checks
     them, a `ViewsEditor` (`database.views_mut()`, or
     `ViewsEditor::new(source, &mut views)` for a block). Reading the rows
     through a view (`rows_in_view`, `board_columns`, `shown_properties`,
     `values_for_new_row`) moves to `DataSource`, taking the view. Done
     2026-11-29.
   - **2b** (core, then the app shows block views; new page format): the
     block keeps its views **in the block** (`Block::views`, empty for
     other blocks), so copies, moves, the clipboard and undo carry them
     with no extra code. `BlockKind::Database` becomes
     `BlockKind::DatabaseView` and is no longer a sub-page link. Block
     views are tidied when read: settings naming a property the data
     source no longer has are ignored, as the data source doesn't know
     the blocks that show it. `DocumentInfo` lists each page's view blocks
     (block, database), like its mentions. Creating from a new data source
     (stored at the root, marked as created from a block) or an existing
     one (a copy of one of its views, or a new view).
     Core done 2026-11-29: `Block::views`, `BlockKind::DatabaseView`
     (no longer a link: `linked_page` only knows page blocks;
     `needs_a_document` keeps both out of "turn into" and inserts),
     `View::copy_with_new_id` and `View::tidy_for`, a page invariant (a
     view block has views, no other block has any),
     `Workspace::create_database_view` (`ViewSource::New` /
     `ViewSource::Existing` with `ViewStart::CopyOf` or `NewView`),
     `Workspace::views` and `Workspace::edit_views` with a `ViewsOwner`
     (a database, or a block), `Workspace::data_source_state` and
     `Workspace::pages_showing`. The index keeps each page's view blocks
     and whether a database was made in a page (`DocumentInfo` and SQLite
     schema 9); the page format is version 14, the clipboard version 2.
     `create_sub_database` only makes full-page databases now. The
     desktop app creates inline databases as view blocks, and every view
     function of the editor (tabs, table, gallery, board, view menu,
     sorts, filters, column widths, card and row drags, view icons) takes
     a `ViewsOwner` instead of a database id, as does the state it keeps
     (shown view, sideways scroll, "Load more" limits, cached rows, open
     menus): a block shows and changes its own views.
     `Workspace::move_card` takes a `ViewsOwner` too. Done 2026-11-29.
   - **2c** (app): the `/` menu's choice of data source, the sidebar
     entry and the scroll to the block, the "in the trash" and "deleted"
     states. Done 2026-11-29: "Database – Inline" opens the page palette
     ("Show data from": "New data source" first, then the databases
     matching what is typed); an existing database goes on to its views
     ("Start from a view of …", then "New view"). The sidebar lists a
     page's view blocks after its sub-pages ("*database* – *view*", the
     database's icon); a click opens the page and scrolls to the block.
     The top level comes from `Workspace::top_level_in_sidebar` (core),
     which leaves out a database made in a page while a page shows it. A
     block whose database is in the trash says so, with "Restore"; one
     whose database was deleted says so too. Known limit: the index
     doesn't keep where view blocks sit among sub-pages, so their rows
     always come after them.

   Sidebar rules (Alexandre, 2026-11-29): a database made by **New
   database** sits at the root; one made by **/Database – Full page** sits
   under its page; one made by **/Database – Inline** shows as
   "*Database* – *view*" under the page holding the block. The pages of a
   database (its rows) never show in the sidebar.
3. **Push to data source**, and duplicating pages (the copy of child
   databases, the question above 100 rows). Done 2026-11-29:
   `Workspace::push_view_to_data_source` adds a tidied copy of a block's
   view to the database, numbered when its name is taken ("Table 2"); a
   right click on a view block's tab offers it. `copy_page_without_rows`
   copies the databases of a branch with their properties and views only,
   and `rows_copied_with` counts the rows a copy would take; above
   `MANY_ROWS_TO_COPY` (100), "Duplicate" asks: "Duplicate everything" or
   "Properties and views only".

## Consequences

- One mechanism for every database shown in a page; deleting a block is
  always safe.
- The import can never duplicate a database it meets twice.
- Views in pages drift apart from the database's views over time: that is
  the intent (each page shows what it needs), and Push brings a view back
  when wanted.
- The sidebar must list entries that are not documents (view blocks),
  and a database's place in the sidebar depends on whether a block shows
  it: the sidebar is no longer just the document tree.
- Finding which blocks show a database needs an index (data source →
  pages holding a view block), kept like the index of mentions.

## Open points

- The default name of a database created by **New data source**
  ("Untitled", or taken from the page).
- Whether **Push** should also offer to **replace** the view it was copied
  from, instead of always adding one.
