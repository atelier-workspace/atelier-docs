# ADR 0047: Moving rows in a sorted view

- **Status**: accepted (2026-12-05)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0008](0008-databases.md) (no drag handles while a
  view is sorted).
- **Implementation**: 2026-12-05, `DataSource::take_shown_order` and
  `ViewsEditor::remove_all_sorts` in the core; `editor/row_selection.rs`
  and `editor/table.rs` in the desktop app.

## Context

Since the sorts (ADR 0008), a sorted view hid the rows' ⋮⋮ handles: the
view decides the order, so a row moved in the manual order would not
move on screen. Alexandre wants to move rows whenever he sees them, and
to grab a row by any of its cells, not only by its handle. Two things
must then be decided: what a move means in a sorted view, and how a
press on a cell is told apart from a click.

The manual order belongs to the data source: every view without a sort
shows it, in full page and in every view block. A view's sorts belong
to the view.

## Options

1. **Keep the handles hidden in a sorted view** (as before). Simple,
   but the user must find and remove the sort before moving anything.
2. **Remove the sort, then move the row next to its new neighbour in
   the manual order.** Other views don't change, but every other row of
   this view jumps from the sorted order to the manual order when the
   row is dropped: what the user saw is lost.
3. **Freeze, then move**: the manual order first takes the order the
   view showed (the rows it hides keep their places), the view loses its
   sorts, then the row moves. Only the moved row changes place on
   screen. Other unsorted views of the data source show the new manual
   order.

## Decision

Option 3, chosen by Alexandre.

- The handles show in sorted views too.
- A drop in a sorted view: `DataSource::take_shown_order` (the shown
  rows, in the order shown, take the places the shown rows held), then
  `ViewsEditor::remove_all_sorts` on the shown view, then
  `DataSource::move_rows`. All of it is **one undo step**, which brings
  the sort and the order back. A view block's sorts live in its page and
  the rows in the database: the step covers both.
- A notification card says "Sort removed", with the undo shortcut. A
  drop that changes nothing among the shown rows keeps the sort and
  shows no card.
- The drop places are counted among the **shown** rows (sorted and
  filtered), then turned into a place in the manual order. This also
  draws the blue line at the right row in a filtered view, which counted
  in the manual order before.
- **Grabbing a row by a cell**: a press on any cell gets a drag ready;
  once the mouse moves 4 px, it is a drag, and the click that ends it is
  ignored. A click without moving keeps its effect (editing the cell,
  ticking the box, opening the page). The cell being edited keeps its
  presses, for the caret and text selection.

## Consequences

- Moving a row in a sorted view reorders the other unsorted views of
  the data source: they share its manual order. Accepted: it is what
  "manual order" means.
- The card's text names the undo shortcut but has no "Undo" button: a
  button would undo whatever was done last, maybe not the move.
- A press on a cell now starts a drag state: the cells' clicks check
  `Editor::press_became_row_drag` first.
