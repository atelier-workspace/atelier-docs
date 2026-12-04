# ADR 0010: Selecting, moving and dragging whole blocks

- **Status**: accepted (2026-11-19)
- **Extended by**: [ADR 0031](0031-selecting-cards-on-a-whiteboard.md) (the same rectangle selects cards on a whiteboard); 2026-11-30: Shift+Up and Shift+Down judged enough for selecting several blocks.
- **Deciders**: Alexandre, Claude
- **Implementation**: all three steps done on 2026-11-19: core rules
  (`atelier-core/src/page/groups.rs`, `Page::depths_for_move` in `tree.rs`),
  selection in the editor (`atelier-desktop/src/editor/block_selection.rs`), drag
  and drop (`atelier-desktop/src/editor/block_drag.rs`).

## Context

Until now a selection stays inside one block (`selection_anchor` in the
editor). Alexandre wants to select several blocks with the mouse or the
keyboard, then delete, indent, duplicate or reorder them, by drag and drop
in particular. Blocks now form a tree (ADR 0004, option C: a flat list with
depths), so moving a block must move its children with it.

## Options

1. **Text selection across blocks** (Google Docs, Craft): from the middle of
   block 2 to the middle of block 5. Precise, but the cursor, the text input
   (IME) and every deletion rule would have to handle several blocks: a
   rewrite of the editor's core.
2. **Block selection** (Notion): whole blocks are highlighted, and acted on
   as a group. A text drag that leaves its block switches to it. The cursor
   and text editing stay as they are.

## Decision

Option 2, in three steps:

1. **Core rules** (`Page` in `atelier-core/src/page/groups.rs`). A selection is two
   block indexes; `group_between` turns them into a **group**: a contiguous
   range that covers whole branches (a selected block brings its children)
   and never the title. On a group: `delete_blocks`, `duplicate_blocks`,
   `move_blocks` (to a `BlockPlace`: before which block, at which depth),
   `indent_blocks`, `outdent_blocks`, `turn_blocks_into`.
   - A move keeps the group's shape; its shallowest block goes to the asked
     depth, brought within what the tree allows there (no deeper than the
     block above allows, never adopting the block below). Closed toggles
     around the new place open.
   - Page blocks (sub-pages) can be moved, but deleting or duplicating a
     group leaves them: only the workspace creates and deletes pages (ADR
     0004). Moving a page block reorders the sub-pages.
2. **Selection in the editor**: Escape selects the cursor's block,
   Shift+Up/Down selects it with the block above or below, then extends, a text drag leaving its block switches to block
   selection, Shift+click selects up to a block, a second Cmd+A selects
   every block. On it: Up/Down move it, Delete, Tab, Shift+Tab, Cmd+D
   (which selects the copies), "Turn into" shortcuts, Cmd+C and Cmd+X (the
   text, one line per block, indented with tabs), Cmd+Shift+Up/Down (also
   on the cursor's block without a selection: the blocks jump over the
   whole branch of their previous or next sibling; a first or last child
   leaves its parent, going right above or after it; added on 2026-11-20). Enter goes back to editing at its end; Escape or a click leaves
   it; typing does nothing. Each action is one undo step (ADR 0005).
3. **Drag and drop**: a ⋮⋮ handle on hover; pressing it selects the block
   (or keeps the selection it belongs to), dragging moves the selection. A
   blue line shows where the blocks will land (above or below the row under
   the mouse) and how deep: moving the mouse right or left by one
   indentation step asks for one level deeper or shallower, brought within
   what the tree allows there (`Page::depths_for_move`, which `move_blocks`
   follows, checked by a property test). Like Tab, only list items and
   toggles can become the child of the block above by dragging; other
   blocks go at most beside it, unless dropped between a block and its
   first child (`Page::depths_for_drag`, decided on 2026-11-20). The dragged blocks fade, the page
   scrolls near its edges, Escape cancels, and a drop is one undo step.
   - Revised while building it: plain mouse events (like the text
     selection) rather than GPUI's drag and drop (`on_drag`/`on_drop`). The
     drop place needs the rows' positions anyway (`ListState::bounds_for_item`),
     GPUI's version needs a separate view for the dragged preview, and plain
     events let the UI tests drive a whole drag.

Added on 2026-11-19: a selection rectangle, drawn by pressing in the page
margin (beside the text column) and dragging; the blocks whose rows it
crosses are selected, and a click in the margin leaves the selection.
Tab on selected blocks nests only their list items and toggles, like Tab on
one block (ADR 0004).

Later: copy and paste of blocks (Markdown and our own format).

## Consequences

- No change to the saved format: a selection is not saved.
- Text selection across blocks stays possible later, on top of this.
- Property tests run the group operations among random edits, and check
  that a move never loses a block, a deletion removes exactly its blocks and
  a duplicate copies exactly their text.
