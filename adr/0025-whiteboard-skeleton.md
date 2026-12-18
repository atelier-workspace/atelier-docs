# ADR 0025: A whiteboard skeleton before the v0

- **Status**: accepted (2026-11-29). Every step done the same day.
- **Deciders**: Alexandre, Claude
- **Extended by**: [ADR 0067](0067-elements-on-a-whiteboard.md) (elements),
  [ADR 0068](0068-strokes-on-a-whiteboard.md) (strokes).
- **Builds on**: [ADR 0004](0004-pages-and-block-tree.md) (one
  `DocumentId` for every document, the light index),
  [ADR 0005](0005-undo-with-page-snapshots.md) (undo),
  [ADR 0007](0007-saving-pages.md) (saving),
  [ADR 0009](0009-no-migrations-before-first-release.md) (no migrations
  before the first release),
  [ADR 0011](0011-trash.md) (the Bin).

## Context

Whiteboards are a document of their own, next to pages and databases
([product spec](../product/features/whiteboards.fr.md)): a title, a place
in the tree, sub-pages and sub-whiteboards, and later strokes drawn on an
iPad, saved in tiles. The full feature is planned after the v0
([status](../roadmap/status.md)): its value comes with the iPad, and the
desktop app doesn't draw.

But the core assumes today that **every document is a `Page`**:

- the workspace keeps loaded documents in `loaded_pages:
  HashMap<DocumentId, Page>`;
- `DocumentKind` is worked out from the page (`DocumentKind::of_page`): a
  database is a `Page` whose `database` field is set (ADR 0008);
- a document's children are read from its page blocks, and the tree's
  operations (move, copy, Bin, restore, delete) edit the parent's blocks;
- the undo history keeps snapshots of pages;
- the desktop app reads documents through `page()` and `page_mut()`
  (162 calls on 2026-11-29).

Every feature added before the v0 (export, content search, metadata)
strengthens that assumption. And the saved formats will be frozen at the
first release: after it, every change to the layout needs a migration.
Adding a third kind of document **now**, even an almost empty one, makes
every next feature handle it from the start, and settles the layout while
changing it is still free.

## Options

### A. A whiteboard is a `Page` with a `whiteboard` field (like databases)

- ✅ Cheapest: title, icon, parent, Bin, copy, move, save and undo work
  with no new code.
- ❌ A page's title is its first block and its children are its page
  blocks: a whiteboard would carry a list of blocks it doesn't show, and
  the positions of its cards would live apart from the blocks that make
  them children.
- ❌ A `Page` is saved and loaded in one piece. A whiteboard must load only
  its visible tiles (20,000 strokes stay fast to open): it doesn't fit.
- ❌ `Page` keeps growing into an object that is three things at once.

### B. One `Document` enum for every loaded document

`enum Document { Page(Page), Whiteboard(Whiteboard) }`, and
`loaded_documents: HashMap<DocumentId, Document>`.

- ✅ The cleanest model on paper.
- ❌ Rewrites every place that reads a page (the 162 calls of the app, most
  of the workspace) for a document that does almost nothing yet. Too big a
  step for a skeleton, and databases would stay a special case anyway.

### C. A `Whiteboard` type of its own, kept beside the pages (chosen)

- `DocumentKind::Whiteboard` in the index. The index (`DocumentInfo`)
  already describes any document: title, icon, parent, children, Bin.
- `loaded_whiteboards: HashMap<DocumentId, Whiteboard>` beside
  `loaded_pages`, with the same loading rules (last ones used kept,
  unsaved ones never released).
- Operations on the tree go through the index and ask the parent's kind
  which content to change: a page block in a page, a card in a
  whiteboard.
- ✅ Pages don't change; the 162 calls of the app keep working.
- ✅ Room for tiles later, without touching pages.
- ⚠️ Each tree operation (move, copy, Bin, restore, delete, undo) needs a
  whiteboard branch. **That is the point of the skeleton**: those branches
  are written once, now, and tested.

## Decision

Option C, with the smallest whiteboard that still exercises the tree
(Alexandre, 2026-11-29). A whiteboard can hold **pages, databases and
other whiteboards** from the start.

### In the core

```rust
/// A whiteboard: an infinite canvas holding cards.
pub struct Whiteboard {
    pub id: DocumentId,
    pub parent: Option<DocumentId>,
    pub title: String,
    pub icon: Option<PageIcon>,
    pub trashed_at: Option<u64>,
    /// What is placed on the canvas, back to front.
    pub cards: Vec<WhiteboardCard>,
}

/// One thing placed on a whiteboard, at a place in canvas coordinates.
pub struct WhiteboardCard {
    pub position: CanvasPoint,
    pub kind: WhiteboardCardKind,
}

pub enum WhiteboardCardKind {
    /// A sub-page, sub-database or sub-whiteboard: what makes it a child
    /// of this board.
    Document { document: DocumentId },
    // Later: text, a link to any document, an image, a handwritten block.
}
```

- **Children**: a whiteboard's children are its `Document` cards, back to
  front, and may be pages, databases or whiteboards. A database on a
  whiteboard is a card that opens it, not a table drawn on the canvas
  (a view of a database inside a board: later, if use asks for it). The workspace invariant becomes "every child has exactly one page
  block **or one card** in its parent pointing to it".
- **A page may hold a whiteboard** as a sub-document: its page block
  points to it, and the app shows it as a link with the whiteboard's icon.
- **Undo** keeps snapshots of whiteboards the way it keeps pages
  (ADR 0005): a whiteboard of cards is small.
- **Saving**: the `pages` table gets the kind `"whiteboard"`; the
  whiteboard's cards are saved in `page_content` as bytes, with their own
  format version (`WHITEBOARD_FORMAT_VERSION = 1`). Strokes will go in a
  `whiteboard_tiles` table, added with them: adding a table is the
  simplest migration there is, so it doesn't need to exist before.
- **Not in the skeleton**: strokes, tiles, text cards, links to any
  document, whiteboards as database rows, the "an empty whiteboard isn't
  kept" rule, the animations between a page and a board.

### In the desktop app

- "New whiteboard" in the sidebar, and `/whiteboard` in a page.
- On a whiteboard, a toolbar at the bottom ("Page", "Database",
  "Whiteboard") adds a card for a new sub-document at the centre of the
  view, and opens it, ready for its title; Back returns to the board.
  (Built this way rather than "where the board was clicked": no menu to
  open on the canvas, and the same three buttons are always in sight.)
- A whiteboard is listed, moved, renamed, copied, sent to the Bin and
  restored like a page.
- A board lies right on the app's background (its colour, grain and dots,
  the dots following the zoom), not in the page's white sheet. It fills
  the whole window: a pinned sidebar is transparent and lets the board
  show through, a floating one covers it. The board's title, its toolbar
  and the top bar (with the path) stay right of a pinned sidebar
  (Alexandre, 2026-11-29).
- On a board, undo and redo come back to the board: the undo step
  records the board, not the page shown before it.
- Its icon sits before its title, top left: a click opens the icon picker.
- Opening it shows the dot grid with its title and its cards; scrolling
  moves around, pinching zooms (from the phase 0 prototype,
  `examples/whiteboard.rs`). Cards can be dragged; double-clicking one
  opens its document. Where the board was left is remembered in memory
  for the session.

### Steps

1. ✅ Core: `Whiteboard`, its format, `DocumentKind::Whiteboard`, saving and
   loading, `validate`, and undo snapshots of whiteboards
   (`DocumentVersion`), so creating a whiteboard can be undone
   (2026-11-29).
2. ✅ Core: the tree operations handle whiteboards (2026-11-29). Every
   operation asks the parent's kind how it lists a child (the `links`
   module: a page block, a database row, a card); `create_on_whiteboard`
   (a page, a database or a whiteboard, at a place on the canvas),
   `create_sub_whiteboard` (`/whiteboard`), `move_whiteboard_card`
   (dragging a card keeps the sidebar's order); move, copy, Bin, restore
   and delete work on whiteboards and on documents placed on them. A
   document moved onto a board, or restored there, goes to the board's
   free position (right of the frontmost card); a card moved between two
   boards gets one too. The workspace property tests now create boards and
   cards; they found that `create_sub_page` and `create_sub_database`
   accepted a database as parent, which broke the tree (fixed: only a page
   takes page blocks).
3. ✅ Desktop: create, list and open a whiteboard (2026-11-29). The
   window's history holds documents; the page code works on
   `Editor::shown_page`, the last page shown, which stays loaded while a
   board is shown. The page's keys are muted on a board (unless a field or
   the sidebar's tree has the keyboard). The title is renamed in place
   (`Workspace::rename_whiteboard`); icons are set through
   `Workspace::set_document_icon`, whatever the document.
4. ✅ Desktop: cards for sub-documents, created from the toolbar, dragged
   (one undo step per drop, the sidebar's order kept), opened by a
   double click; `/whiteboard` in a page (2026-11-29). Module
   `editor/whiteboard_view.rs`.

## Consequences

- Every feature built before the v0 (export, search, metadata) must say
  what it does with a whiteboard. Export, for example: a Markdown file with
  the title and links to its sub-documents.
- The page format and the database layout don't change: a whiteboard is a
  new value of the `kind` column. Older workspaces still open; an older
  app refuses a workspace holding a whiteboard ("unknown kind of
  document"), which is what we want.
- When strokes come (with the iPad), the `Whiteboard` grows: the cards stay
  loaded whole, the strokes are loaded by tile.

## Choices made (2026-11-29)

1. **The model**: option C, a `Whiteboard` type of its own (Alexandre).
2. **The skeleton's contents**: sub-document cards, for pages, databases
   and whiteboards; no text cards yet (Alexandre).
3. **Where to create one**: the sidebar and `/whiteboard` (Alexandre).
