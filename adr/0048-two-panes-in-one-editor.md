# ADR 0048: Two panes in one editor

- **Status**: accepted (2026-12-05)
- **Deciders**: Alexandre, Claude
- **Implementation**: step 1 on 2026-12-05 (`editor/pane.rs`, branch
  `refactor/pane` of the desktop app); step 2 on 2026-12-05
  (`editor/side_panel.rs`, branch `feat/side-panel`); its motion on
  2026-12-05 (`editor/panel_motion.rs`, branch `feat/panel-motion`);
  step 3 on 2026-12-05 (`editor/panel_resize.rs`, branch
  `feat/panel-resize`).

## Context

A database page opened from a view should open in a **side panel** on the
right, over half of the window at first, as editable as the main page
(its properties, its blocks), with a button and ⌘O to open it in full
page. The panel is resized in steps the size of the background's dot
grid, with a haptic tick at each step, and its width is kept for the
whole app. Later, each view chooses how it opens its pages: the panel, a
centred overlay, or full page (a view setting, with the batched saved
format change). Until then, every view opens its pages in the panel.

The editor (`atelier-desktop/src/editor/`) shows one document at a
time. Its `Editor` holds about 146 fields. They fall into three kinds:

- **the state of the page on screen**: the page shown, the caret and the
  text selection, the selected blocks, the block list and its layouts, the
  block and row drags, the marquee, the cover being moved, the tables'
  sideways scroll, the selected rows, the card lifts, the gallery's width…
- **the state of the window**: the workspace, the history, the sidebar,
  the settings, import, export and backups, the notices, the caches, the
  saving;
- **the floating editors and menus**: the cell editor, the property and
  view menus, the icon picker, the link, date and equation editors, the
  block menu, the slash and mention menus. Only one is open at a time,
  for the whole window.

About 230 places read or change `self.workspace`, about 100 call
`self.page()`, and every listener made with `cx.listener` acts on the
`Editor` itself.

## Options

1. **Two editors.** The workspace becomes a shared GPUI entity; the panel
   is a second `Editor`, complete. Each editor keeps its own state.
   - For: the panel gets every behaviour at once, and the centred overlay
     the same way.
   - Against: every one of the ~230 workspace accesses goes through the
     entity (`read`/`update`), and GPUI refuses to read an entity while it
     is being updated: many places interleave the workspace and the
     editor's own state. Two editors also mean two sidebars to switch
     off, two sets of menus, two save loops to keep from fighting.
2. **One editor, two panes.** The state of the page on screen moves into
   a `Pane` struct; the editor has the main pane and, while the panel is
   open, the side pane. The window's state and the floating menus stay
   in the editor, shared.
   - For: one workspace, one undo history, one save loop, one set of
     menus, already "one at a time". The split follows a line that
     already exists in the fields.
   - Against: the largest refactor of the editor so far, and events must
     reach the right pane.
3. **Not now.** Keep full page; move on.

## Decision

Option 2, chosen by Alexandre: **one editor, two panes**.

**The active pane is in place, the other is parked.** The editor keeps
the active pane's state where the code reads it today (`self.pane`), and
the other pane, when there is one, in a parked slot. Switching panes
swaps the two. Nearly all of the editor's code keeps working on "the
page on screen" without knowing there are two:

- **drawing** draws the main pane, swaps, draws the side pane, swaps
  back;
- **the keyboard** goes to the active pane: the one last clicked;
- **the mouse**: each pane's root element listens in the capture phase,
  before every handler inside it. A press in the parked pane swaps it in
  first, so the handlers inside act on it, and it stays active. While a
  floating menu is open, no swap happens: the menu belongs to the pane
  that opened it, wherever it is drawn. How hover and moves over the
  parked pane reach it is settled during implementation, with UI tests
  for each case (hover on cards, row drags, the marquee).

**Steps**, each one passing `scripts/check.sh` and committed alone:

1. **`Pane`**: move the state of the page on screen into a `Pane` struct
   (`self.caret` becomes `self.pane.caret`…). No visible change; every
   test still passes. A large but mechanical diff, on its own branch.
2. **The side pane**: the parked slot, the swaps for drawing and for
   events, opening a database page in it, closing it (Escape, a close
   button), ⌘O to open it in full page.
3. **The panel**: half of the window at first, its edge dragged in steps
   of the dot grid's spacing with a haptic tick at each step, its width
   kept in the app's preferences (not in the workspace: no saved format
   change).
4. **The choice per view** (panel, centre, full page), with the batched
   saved format change, and the centred overlay drawn the same way.

## Consequences

- The history stays the main pane's: opening a page in the panel doesn't
  add to it; ⌘O, opening the panel's page in full page, does.
- One undo history for both panes: undo acts on the workspace, as today.
- A page open in both panes shows the same blocks; each pane has its own
  caret.
- Step 1 touches nearly every file of the editor. It is split from the
  rest so its review is only "nothing changed", and it lands in an open
  window, never during a freeze.
- If the swap approach fails on events (step 2), the fallback is to pass
  the pane explicitly to the drawing functions and to wrap the panel's
  listeners; step 1 is needed either way.
