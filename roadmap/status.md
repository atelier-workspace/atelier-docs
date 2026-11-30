# Where we are

> [Home](../README.md) › [Roadmap](README.md)

Last updated **2026-11-29**. Read this first to pick the work up again, in a
new conversation or on another computer.

## Resuming

- **Repositories**: `atelier-core`, `atelier-desktop` and `atelier-docs`,
  cloned side by side, all on branch **`proto`**. The working rules are in
  [`CLAUDE.md`](../CLAUDE.md).
- **Not pushed yet** on 2026-11-27: the commits made since 2026-11-26
  (cover picker, database views, row selection, column resize). Check with
  `git status -sb` in each repository, and push before working on another
  computer.
- **Checks**: `scripts/check.sh` in each repository, before every commit.
- **Running the app** on a throwaway workspace:
  `cargo run -- --workspace /tmp/atelier-test --insecure-dev-keys` in
  `atelier-desktop`.
- **Saved formats**: page format **13**, property values **2**, database
  layout **8**. Workspaces
  made by earlier versions are refused (ADR 0009, no migrations before the
  first release): create a new one.

## Done recently

| Date | What | Where |
|---|---|---|
| 2026-11-20 | Text styles, Markdown shortcuts, web links, a font per block, page mentions and backlinks, inline equations | [ADR 0013](../adr/0013-text-styles-mentions.md) |
| 2026-11-22 | Inter's italics; dates in the text (`@tomorrow`, `@dec 25 at 5pm`) and the date panel | [ADR 0014](../adr/0014-dates-and-reminders.md) |
| 2026-11-22 | Settings panel (Cmd+,), workspace settings, default reminder time | ADR 0014 |
| 2026-11-23 | Sidebar hidden, floating or pinned, with the paper material; paper color per device; new fonts | [ADR 0015](../adr/0015-sidebar-hidden-floating-pinned.md), [ADR 0016](../adr/0016-device-preferences.md) |
| 2026-11-23 | Page icons: emoji or Ionicons symbol, picker with categories and a forgiving English and French search, one picker for the whole app | [ADR 0017](../adr/0017-page-icons-and-covers.md) |
| 2026-11-23 | Sidebar tree: drag and drop (before, inside, after); keyboard (arrows, Enter, Cmd+C, Cmd+V, Cmd+D); copying a page with its sub-pages | ADR 0015 |
| 2026-11-24 | Covers: file dialog or dropped file (HEIC through `sips`), repositioning, never cropped, shown through the floating sidebar | ADR 0017 |
| 2026-11-26 | Cover picker with tabs (Pattern, Local, Link to come); dot grid and graph paper covers drawn by the app; page format 8 | ADR 0017 |
| 2026-11-24 | Image memory: only unsaved images in memory, one decoded cover, unused images removed at startup | ADR 0017 |
| 2026-11-24 | Hover trail on sidebar rows and links to sub-pages; top bar back above the page, without the fade | ADR 0015 |
| 2026-11-25 | Shift+Enter: a line break inside a block (every text block but the title may hold line breaks; pasting and code turned into text work as before); pages reordered in the floating sidebar too (it passes the mouse moves on) | `Page::insert_line_break` (core), `sidebar.rs` |
| 2026-11-25 | "Mono" block font, drawn in Lilex (already shipped for code); `BlockFont::Mono` added last, so saved pages still read | `BlockFont` (core), `theme::block_font_family` |
| 2026-11-25 | Polish: the cursor blinks with fades and glides to another block; inline code has an inside and an outside at its edges (Left/Right cross them, the cursor takes the code's color inside); the equation field keeps what was typed when left and reopens when the arrows reach an equation; the ⋮⋮ handle covers its block, dots centered; "Delete" and "Move to Bin" turn red; macOS window buttons on whole points | `caret_motion.rs`, `code_edges.rs`, `equation_editor.rs` |
| 2026-11-25 | Toward V0.1: Cmd+K search of page titles (Cmd+K still edits links on selected text), "Move to" and "Rename" in the page menu, the workspace's name renamed in place; favorites, notifications and the unbuilt menu entries hidden; "Move to Bin" red under the mouse | [ADR 0018](../adr/0018-search-palette-and-workspace-name.md) |
| 2026-11-26 | Database views as tabs (add, rename, delete, reorder), hidden properties, view and property menus, icons for properties and views | [ADR 0008](../adr/0008-databases.md) |
| 2026-11-27 | Table rows: selection boxes, drag and drop of the selection, inline title for "New page"; resizable columns (80 to 800 px, per view); Lucide "file" icon for pages; "Add cover" lights up while files are dragged in | ADR 0008, ADR 0017 |
| 2026-11-29 | Linux: the window buttons go left by default (close first), or right, or where the desktop puts them ("Window buttons" in Settings, followed live) | ADR 0016, `window_frame.rs` |
| 2026-11-29 | Crash safety: the app killed while saving, writing files, closing or importing always reopens on its last save (crash tests); closing never drops unsaved changes (`CloseError`); quitting leaves only `workspace.db`, `keys` and `workspace.lock`; power cuts: `synchronous = NORMAL` kept | [ADR 0026](../adr/0026-crash-safety.md) |
| 2026-11-29 | Omnisearch (Cmd+K): titles and content of pages, databases and whiteboards, through an FTS5 index inside the encrypted database, kept in each save's transaction; excerpts with the matched words; Enter goes to the matched word and flashes its block; filters typed then Tab (`db`, `page`, `wb`, `title`, `bin`, Tab on a result to search inside it, the result itself first); layout 10 (older workspaces refused) | [ADR 0027](../adr/0027-searching-content.md) |
| 2026-11-29 | "Collapse to page": selected blocks (block menu) or cards (Shift+click, then right-click) go into a new page that takes the first one's place, keeping their nesting and taking their sub-documents along; the new page opens, ready for its title; one undo step | [ADR 0028](../adr/0028-collapse-to-page.md) |
| 2026-11-29 | Never lose anything: automatic encrypted backups (a copy of `workspace.db` the phrase opens anywhere; daily, kept 7 days / 4 weeks / 6 months, in `<app data>/backups/<id>/`), "Back up now" and restore in Settings (the app restarts; the state before is kept); exports to Markdown (databases also as CSV, Obsidian-friendly) and static HTML, attachments decrypted, relative links, from a document's menu, the cards' menu and Settings | [ADR 0032](../adr/0032-never-lose-anything.md) |
| 2026-11-30 | Command registry: every shortcut in one table, adapted to the keyboard layout (GPUI's tables on macOS; French, Belgian and German on Linux) and shown as typed (⌘: on AZERTY, digits keep their label); tooltips on the sidebar's buttons; commands in Cmd+K with "cmd" then Tab; "Keyboard shortcuts" list from Settings | [ADR 0033](../adr/0033-command-registry-and-keyboard-layouts.md) |
| 2026-11-24 | Links to sub-pages: Duplicate copies the sub-page, Delete or Backspace sends it to the trash; selected blocks come before the sidebar for Cmd+C/V/D | [ADR 0011](../adr/0011-trash.md) |

## Toward a usable v0

The v0 is the [phase 3](phase-3-mvp.md) milestone: a local, single-device
alpha used every day, with every "essential" feature. Sync
([phase 4](phase-4-sync.md)) comes after it. The big projects left, as
reviewed on 2026-11-27 and revised on 2026-11-29; Alexandre picks the
order.

1. **Databases: finish the views** ([phase 2](phase-2-databases.md)):
   sorts and filters (D3, D6; the "Filter" entry is there, disabled), the
   Date property, a database view inside a page (D8, 🔥), gallery then
   board (D7), conditional colours.
2. **Media blocks**: images in a page (the encrypted image storage of
   covers is ready), attached files (local link or encrypted copy: to
   decide), equations rendered as formulas (a renderer to choose).
   ✅ Done on 2026-11-27: image and file blocks (ADR 0017), equations
   rendered with latex-rust as SVG (ADR 0019).
3. ~~Page metadata~~: moved out of the v0 on 2026-11-29, to the "big
   pluses" (Alexandre adds it to his interface prototypes first).
4. **Searching the pages' content** (FTS5) in the Cmd+K palette, which only
   searches titles; then favorites in the core (their row is hidden until
   then). Search ✅ done on 2026-11-29 ([ADR 0027](../adr/0027-searching-content.md));
   favorites remain.
5. **Reminders and tasks**: `@remind me…`, the "Upcoming" view (ADR 0014,
   paused since 2026-11-23). Decided on 2026-11-29: **a task is a page**,
   with no object of its own; **a reminder is a notification the app
   sends**.
6. **Never lose anything**: export to Markdown (databases as CSV) and HTML,
   automatic backups, crash recovery. Crash safety tested on 2026-11-29
   ([ADR 0026](../adr/0026-crash-safety.md)); power cuts: `NORMAL` kept
   (the last saves may be lost). ✅ Backups and exports done on 2026-11-29
   ([ADR 0032](../adr/0032-never-lose-anything.md)); left for later:
   opening a backup at the first launch on a new computer, choosing the
   backups' folder, PDF.
7. **Comfort**: the command registry (shortcuts with labels, tooltips,
   commands in Cmd+K), multi-line text selection with Shift+Up and
   Shift+Down. ✅ Command registry done on 2026-11-30
   ([ADR 0033](../adr/0033-command-registry-and-keyboard-layouts.md)):
   shortcuts adapted to the keyboard layout on macOS and Linux, shown as
   typed in menus, tooltips, the palette ("cmd" then Tab) and a list of
   shortcuts in Settings. Multi-line selection: ✅ enough as it is
   (Alexandre, 2026-11-30): Shift+Up and Shift+Down select whole blocks,
   one more at each press (ADR 0010). Left: the Linux tables tried on a
   real keyboard. Dark mode moved to the "big pluses" on 2026-11-29 (colours
   are already tokens in `theme.rs`).
8. **Shipping the v0**: a signed, packaged macOS app (which opens the way to
   Touch ID), a check of the Linux build, version numbers and a changelog.
   The app's icon (not final) is ready for it (item 13). Targets: macOS
   and Linux; Windows moved to the "big pluses" on 2026-11-29.
   Data migrations start with this first release (ADR 0009), so the saved
   formats must be settled before.

9. **Whiteboard skeleton** ([ADR 0025](../adr/0025-whiteboard-skeleton.md)):
   a third kind of document holding cards for its sub-pages,
   sub-databases and sub-whiteboards, so every next feature handles it and
   the formats are settled before the v0. ✅ Done on 2026-11-29, in the core
   and the desktop app.

Added by Alexandre on 2026-11-29:

10. **"Collapse to"**: several selected blocks or pages, in a page or on a
    whiteboard, go into a new page, which takes the place of the
    selection's first block (or card). ✅ Done on 2026-11-29
    ([ADR 0028](../adr/0028-collapse-to-page.md)): "Collapse to page" in
    the block menu; on a whiteboard, Shift+click or a rectangle (item 14)
    selects cards and a right-click opens their menu.
11. **Dragging a document to the sidebar**: a sub-page (its page block)
    or a card dragged from a page or a board onto the sidebar's tree, to
    move it there, whether the sidebar is floating or pinned. ✅ Done on
    2026-11-29 ([ADR 0029](../adr/0029-dragging-documents-to-and-from-the-tree.md)),
    with the other way too: a row of the tree dropped on the open page (a
    page block where the line is), whiteboard (a card where it is dropped)
    or database (the page becomes its last row). Revised the same day:
    several page blocks or cards go to the tree in one drag, and a page
    block dropped on the middle of another page block goes inside it.
12. **The block menu from the keyboard**: selecting the block being typed
    in and opening its menu with one shortcut. ✅ Done on 2026-11-29
    ([ADR 0030](../adr/0030-block-menu-from-the-keyboard.md)): Cmd+/ in
    the code, which the layout turns into Cmd+: on AZERTY (Ctrl+/ outside
    macOS). Escape puts the cursor back where it was; on selected blocks
    the menu acts on all of them, and on a whiteboard it opens the
    selected cards' menu.
13. **The app's icon** (not final), with the packaging of item 8. ✅ Added
    on 2026-11-29: `assets/app-icon/` in `atelier-desktop`
    (`icon-1024.png`, exported from Figma on Apple's icon grid, and the
    drawing as SVG; see the README there); `bundle-macos.sh` turns it into
    an `.icns`, `bundle-linux.sh` puts it in the AppImage. Windows is no longer a target (a "big plus" for later).
14. **Selecting on a whiteboard by dragging**: a rectangle selects cards,
    then "Collapse to" (item 10), "Move to", delete… ✅ Done on 2026-11-29
    ([ADR 0031](../adr/0031-selecting-cards-on-a-whiteboard.md)): dragging
    on the empty canvas selects the cards the rectangle touches (Shift adds
    them to the selection); a selected card drags every selected card, in
    one undo step; Delete or Backspace moves them to the Bin; the cards'
    menu has "Collapse to page", "Move to" and "Move to Bin".

Proposed outside the v0: page metadata and dark mode (moved there on
2026-11-29), full whiteboards (strokes, tiles; a large project
that makes sense with the iPad), the cover picker's "Link" tab, compressing images in the app,
importing and exporting settings.

Proposed order: sorts and filters, then the Date property, then image
blocks, then export.

## Set aside

- A paper top bar (tried, then dropped on 2026-11-24).
- Covers through the paper on systems other than macOS (needs a way to
  shrink an image without `sips`).
- Tables showing through the floating sidebar.

## To watch

- Backups take the workspace's size each (images included), up to 17 of
  them: watch the space they take (ADR 0032).
- A restore that fails while the app quits leaves the workspace as it
  was; the error is only in the log.
- Found on 2026-11-29 by the property tests (not caused by the backups):
  "Collapse to page" after dragging pasted blocks can leave a block at a
  depth the tree refuses (`MisplacedDepth`). Seen in
  `a_page_moved_to_the_trash_and_restored_keeps_its_place_and_its_family`
  and `any_workspace_saved_and_reopened_is_identical`; reproduce with
  `PROPTEST_CASES=5000 cargo test --release --test properties` in the core.

- Line breaks of Shift+Enter are written to Markdown as plain line
  breaks: read back, each line becomes its own block.

- A jump of the page on Enter was seen once a cover was added; it is fixed,
  but no test reproduces it: watch for it.
- An image replaced or removed stays in the database until the next launch.
- The page re-lays out during the sidebar's pin animation: not measured on
  very long pages yet.
