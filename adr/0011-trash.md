# ADR 0011: The trash

- **Status**: accepted (2026-11-20)
- **Words**: the app calls it the **Bin** ("Move to Bin"); the code keeps `trash`. Extended by [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards go to the Bin too).
- **Deciders**: Alexandre, Claude
- **Implementation**: done on 2026-11-20: `atelier-core/src/workspace/trash.rs`,
  `atelier-desktop/src/editor/trash.rs`. Revises ADR 0005 ("a trash comes with
  storage on disk").

## Context

Deleting a page ("Delete" in the sidebar's "…" menu) removed it and its
sub-pages from the index at once; only Cmd+Z brought it back, until the app
quit, and the next save erased it from the disk. Writing daily notes in the
app needs a safety net, as in Notion: deleted pages wait in a trash, can be
restored, and are deleted for good only on purpose.

## Options

1. **A date on the trashed page** (`Page::trashed_at`), copied into the index
   and into a new column of the `pages` table. The page leaves the tree (its
   page block or database row goes away) but keeps its `parent`, where it is
   restored to. Everything that follows pages (undo snapshots, saving, the
   index check) follows the trash for free.
2. A hidden "Trash" page holding trashed pages as its children: no new field,
   but where a page came from would have to be stored elsewhere, and the
   trash would show up wherever the tree is walked.
3. The list of the trash in the `meta` table, without changing the `pages`
   table: no new layout, but what a page is would be split in two places.

For the storage, Alexandre chose a new layout (option 1) over an exception
to ADR 0009: older workspaces are refused, and a new one is created.

## Decision

Option 1.

- `Page::trashed_at: Option<u64>` (seconds since 1970): page format 4,
  SQLite layout 3 (`pages.trashed_at`). Only the trashed page gets a date;
  its sub-pages are in the trash with it.
- A trashed page is listed neither at the top level nor among its parent's
  children; its parent may be deleted for good meanwhile. `Workspace::validate`
  checks it. Its ancestors (breadcrumb) stop at it.
- `Workspace::move_to_trash` (the app's "Move to trash", and a database
  row's delete button), `trash` (newest first), `is_in_trash`, `restore`
  (back at the end of its parent, a page block or a database row whose
  values are matched to the database again, as in ADR 0008; at the top
  level if the parent is gone or in the trash), `delete_page` (for good),
  `empty_trash`. Every one joins the undo history.
- In the app: a "Trash" entry at the bottom of the sidebar opens a panel
  (open, restore, delete forever, empty); a trashed page can be opened and
  edited, with a yellow bar to restore it or delete it; deleting for good
  asks for a confirmation first (Enter confirms, Escape cancels).
- No automatic emptying after 30 days yet: it comes when the trash is used
  for real.
- **Deleting a link to a sub-page** (2026-11-24): selecting it and pressing
  Backspace or Delete, or "Delete" in its block menu, sends the sub-page to
  the trash with its own sub-pages, as in Notion. `Workspace::delete_blocks`
  does it for any selection mixing text and links, in one undo step;
  `Page::delete_blocks` alone still leaves page blocks, which only the
  workspace may remove.

## Consequences

- Workspaces made before are refused (page format 3, layout 2), as ADR 0009
  says.
- Nothing is lost by a click: only "Delete forever" and "Empty trash" erase,
  after a confirmation, and Cmd+Z still undoes them until the app quits.
- Sync (phase 4) will have to carry the trash date like any other field.
