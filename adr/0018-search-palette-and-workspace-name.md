# ADR 0018: A first search palette, and the workspace's name

- **Status**: accepted (2026-11-25)
- **Revised by**: [ADR 0027](0027-searching-content.md) (the palette searches content too, with filters), [ADR 0033](0033-command-registry-and-keyboard-layouts.md) (commands in the palette), [ADR 0042](0042-the-window-on-the-dot-grid.md) (the favourites row shown as a placeholder), [ADR 0061](0061-favourite-documents.md) (favourites exist; "Private" becomes "Documents").
- **Deciders**: Alexandre, Claude
- **Implementation**: `editor/page_palette.rs`, `editor/workspace_name.rs`
  and `editor/page_menu.rs` in the desktop app; `workspace/name.rs` and the
  `workspace_name` row of `meta` in the core.

## Context

Getting to a first beta (V0.1) needs the parts of the sidebar that were
only drawn (ADR 0015) to work or to go: search, favorites, notifications,
the workspace's name, and the faded entries of the page menu.

Cmd+K already edited links (ADR 0013). The full search of phase 3 (an index
of the pages' content, ADR 0003) is a larger project. The workspace's name
must be saved, but a new field in the workspace settings raises their
format version, and existing workspaces would stop opening (ADR 0009, see
ADR 0016).

## Options

**Cmd+K**

1. **Contextual, as in Notion**: the link field when text is selected or
   the cursor is on a link, the search otherwise.
2. **Search only**, links on another shortcut: simpler, but against habit.

**What the search looks at**

1. **Titles only**, with the core's existing `documents_matching`: no new
   index, ready now.
2. **Content too**, with an FTS5 index: a new table, its upkeep on every
   save, and its encryption to think through.

**Where the workspace's name is saved**

1. **In `WorkspaceSettings`**: one place for choices, but a new format
   version and every existing workspace refused.
2. **Its own `meta` row**, `workspace_name`, its UTF-8 text: the tables
   don't change, a workspace never named has no row and opens as before.

## Decision

- Cmd+K is **contextual** (option 1). A second Cmd+K closes the search.
- The search looks at **titles only** for now. The same palette serves
  **"Move to"** in the page menu: it lists only the places the core allows
  (`can_move_page`), plus "Private" for the top level.
- The workspace's name is **its own `meta` row** (option 2). It is saved
  like a setting and is not a step of undo. An empty name is refused; the
  app shows "Workspace" until the user names it.
- **Hidden until they work**: the favorites row and "Add to favourites",
  the notifications bell, "Open in new tab" and "Open in new window".
  "Rename" selects the page's whole title, so typing replaces it.

## Consequences

- No new dependency and no change of saved format: existing workspaces
  open as they are.
- Searching the content (FTS5, phase 3) and favorites in the core remain to
  do; the palette is the place where content results will show. The
  search was done in [ADR 0027](0027-searching-content.md).
- Destructive menu entries ("Move to Bin") turn red under the mouse
  (`menu::destructive_button`), for every future "Delete".
