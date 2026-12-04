# ADR 0004: Pages in a workspace, and blocks as a tree

- **Status**: accepted (2026-10-25), revised on 2026-10-30: the workspace
  keeps only a light index of its pages in memory and loads page contents on
  demand (Alexandre's performance review). The editing rules of nested blocks
  will be refined when we build them (step 2).
- **Revised by**: [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards built as a document kind of their own, not a page), [ADR 0023](0023-data-sources-and-view-blocks.md) (a database shown in a page is a view block, not a sub-page).
- **Deciders**: Alexandre, Claude
- **Implementation**: sections 1 to 3 (pages) built on 2026-10-30, with
  `DocumentId` and `DocumentInfo`; `DocumentInfo::children` holds the
  sub-pages. Section 4 (block tree) built on 2026-11-20, **revised**: the
  tree is kept as a flat list with a depth per block (option C below).

## Context

The prototype edits a single page, held in memory, whose blocks are a flat
list. The cursor points to a block by its position in that list.

Two features need more:

- **Pages**: a workspace holds many pages; a page can contain sub-pages; the
  user moves between them (click a sub-page, back and forward arrows,
  breadcrumbs). See [documents](../product/features/documents.fr.md) and
  [navigation](../product/features/navigation.fr.md).
- **Nested blocks**: a toggle folds the blocks it contains, Tab indents a
  block under the one above, callouts and columns will contain blocks.

Alexandre chose, on 2026-10-25: a **tree** of blocks (like Notion), back and
forward arrows that behave like a **browser history**, and **pages first**,
nesting second.

## Options considered for nesting

### A. A tree: each block has children

- ✅ Same model as Notion: a toggle *contains* its blocks. Import and export
  from Notion, Markdown or HTML map directly.
- ✅ Containers (callouts, columns, toggles) are natural.
- ✅ Loro, our CRDT candidate, has a movable tree type.
- ⚠️ Every editing operation must handle parents and children.

### B. A flat list with an indentation level per block

- ✅ Much simpler: the cursor, arrows and splitting work as today.
- ❌ "Contains" is only implied by the order and the indentation, which
  breaks down for containers such as columns.

### C. A tree kept as a flat list with a depth per block (chosen on 2026-11-20)

The blocks stay in a list, in reading order, and each one has a `depth`:
its children are the blocks right after it with a greater depth, the way
an indented outline is written. It is **the same tree as A**, written
differently, and B's weakness is fixed by an invariant: the title is at
depth 0, a block is at most one level deeper than the block above it,
and only blocks that can have children (text blocks other than the title)
have some.

- ✅ A block and its branch are a contiguous range: moving a branch (drag
  and drop) moves a range.
- ✅ Positions keep working: the cursor, the undo history and the editor's
  scrolling list (one item per block) didn't need rewriting.
- ⚠️ Sync (Loro's tree) will need a conversion to and from parent links.

## Decision

### 1. A workspace knows every page, but loads only the ones in use

A workspace may hold thousands of pages: loading all their blocks would cost
hundreds of megabytes (10,000 pages of 20 KB is 200 MB, more than the whole
memory budget in [desktop interface](../architecture/desktop-interface.md)). So, as in ADR 0003, the workspace works
on two levels:

```rust
pub struct Workspace {
    index: HashMap<PageId, PageInfo>,  // every page, light: always in memory
    root_pages: Vec<PageId>,           // top-level pages, in sidebar order
    loaded_pages: HashMap<PageId, Page>, // full contents of the pages in use
    store: Box<dyn PageStore>,         // where contents are read and written
}

pub struct PageInfo {   // a few hundred bytes per page
    id: PageId,
    parent: Option<PageId>,
    title: String,
    icon: Option<String>,
    sub_pages: Vec<PageId>,
}
```

- **The index** (`PageInfo`) is always in memory: about 3 MB for 10,000 pages.
  It is all the sidebar, breadcrumbs, page blocks and title search need.
- **Page contents** (blocks) are loaded only when a page is opened. Opening a
  page loads *its* blocks, not those of its sub-pages: a page block only
  needs the sub-page's `PageInfo`.
- **A small cache** keeps the open page and a few recently visited ones
  loaded, so back and forward are instant; the oldest are released.
- **`PageStore`** is a trait (an interface) with operations such as "load this
  page" and "save this page". An in-memory store serves the prototype and the
  tests; the encrypted SQLCipher database of ADR 0003 will be another
  implementation, without changing the `Workspace` API.
- `PageId` is a UUIDv7, like `BlockId` (unique, created offline, sortable).
- Each `Page` knows its `id` and its `parent: Option<PageId>` (`None` for a
  top-level page). When a page's title changes, its `PageInfo` is updated.

In Unreal terms: the index is the Asset Registry (it knows every asset
without loading it), a `PageId` is a soft reference, and opening a page is
loading the asset.

Very large single pages are a separate concern: drawing only the visible
blocks (virtualization) is planned in the roadmap.

### 2. A sub-page is a block of its parent page

As in Notion, a sub-page appears in its parent as a **page block**:
`BlockKind::Page { page: PageId }`.

- The block shows the sub-page's icon and title, read from the workspace; it
  holds no text of its own. Clicking it opens the sub-page.
- Its position among the parent's blocks is the sub-page's position in the
  tree: moving the block moves the page.
- A page block is never deleted by Backspace or Delete. Backspace at the start
  of the block below a page block jumps to the end of the nearest text block
  above, over any number of page blocks in between (the title is always
  there, so there is always somewhere to land). Deleting a page will be an
  explicit action that sends it to the trash ([never lose anything](../product/features/history-and-safety.fr.md)).
- `/page` creates a sub-page at the cursor and opens it.

**Workspace invariants**, checked by `Workspace::validate` after every
operation in the tests:

- every loaded page passes `Page::validate`;
- the index and the loaded pages agree (parent, title, sub-pages);
- a page with a parent has exactly one page block pointing to it, in that
  parent, and a top-level page has none;
- every page block points to an existing page;
- following parents always ends at a top-level page (no cycles).

### 3. Navigation lives in the app, the tree lives in the core

- The **core** answers questions about the tree: a page's ancestors (for
  breadcrumbs), its sub-pages, its title.
- The **app** keeps the **navigation history** of each window: back and
  forward stacks of `PageId`, like a browser. It is window state, not
  document data: it isn't saved or synced.
- Shortcuts: ⌘[ and ⌘] (Ctrl elsewhere), as in Notion.

### 4. Blocks become a tree (step 2)

Revised on 2026-11-19 (Alexandre and Claude): option C.

- `Block` gains `depth` (page format 3); `BlockKind::Toggle` gains `open`,
  saved with the page (it settles the open point below: document data).
  Pages saved before are refused, as every older format before the first
  release ([ADR 0009](0009-no-migrations-before-first-release.md)).
- The cursor keeps designating a block by its position; switching to a
  `BlockId` waits for sync, which needs it.
- Up and Down arrows move through the blocks in reading order, entering and
  leaving children, skipping the children of folded toggles.
- Tab makes a list item (bulleted, numbered) or a toggle the last child of
  the block above; on other blocks it does nothing (decided on 2026-11-19:
  paragraphs, headings and to-dos get children by Enter inside a toggle or
  a list, or by drag and drop). Shift+Tab moves any nested block one level
  up, and its siblings below become its children (as in Notion).
  Toggles can be folded and unfolded.
- Enter at the end of a block with children shown (an open toggle always)
  creates its first child; on a closed toggle, a new toggle after its
  branch. Enter on an empty nested list item moves it up first.
- Backspace at the start of a block: a typed block becomes text, then a
  nested paragraph moves up, then it merges into the visible block above,
  which takes its children.
- The page title stays the first block of the page (`BlockKind::Title`), so
  moving from the title to the body with Enter and arrows keeps working; the
  workspace reads titles from it. Other page properties (icon, description,
  cover, tags, dates, author) are fields of `Page` and of its `PageInfo`.
- Shift+Enter inserts a line break inside a text block instead of creating a
  new block ([editing](../product/features/editing.fr.md)): the "no line break in a block" invariant will
  be relaxed for that, and pasted multi-line text still becomes several
  blocks.

## Consequences

- The core gets `workspace.rs`, `PageId`, `PageInfo` and the `PageStore`
  trait with an in-memory implementation; `Page` gets an id and a parent.
- `BlockKind::Page` is the second block type without text (with the divider);
  the "divider has no text" invariant becomes "blocks without text have no
  text".
- The desktop app moves from "an editor of one page" to "a window showing one
  page of a workspace", with history, breadcrumbs and page opening.
- Step 2 rewrites the editing operations for the tree, and changes `Caret`
  from an index to a `BlockId`: a large change, made once pages are in place
  and tested.
- **Whiteboards and databases** will be documents at the same level as pages
  ([whiteboards](../product/features/whiteboards.fr.md)): they have a title, can contain pages and other
  whiteboards, and appear in the same tree and the same index. Decided on
  2026-10-30: they share **one identifier type, `DocumentId`**, and each
  index entry carries its document kind (page today; whiteboard and database
  later). Wherever this ADR says `PageId`, read `DocumentId`; `PageInfo`
  becomes `DocumentInfo`.
- Open points, to settle while building:
  - is a toggle's folded state document data (synced) or a per-device view
    setting? Settled: document data, saved in the block.
  - Shift+Tab on a block in the middle of a list: do the following siblings
    follow it, as in some outliners, or stay in place? Settled: they become
    its children, as in Notion.
