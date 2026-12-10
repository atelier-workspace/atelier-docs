# What was built, and when

> [Home](../README.md) › [Roadmap](README.md)

Everything Atelier can do, in the order it was built, with the decision
behind it. What comes next is in [where we are](status.md). Words are
defined in the [glossary](../glossary.md).

## Releases

| Date | Version | What |
|---|---|---|
| 2026-12-09 | `v0.0.6` | The date panel with end dates, reminders and macOS notifications, locking a database, pasting rows into another database, the side panel, scroll anchors, view settings (page format 15), Settings search, a new welcome page. Its release notes are the first kept in `atelier-desktop/release-notes/` ([ADR 0050](../adr/0050-release-notes.md)). |
| 2026-12-05 | `v0.0.5` | The flat visual system: tints, dark mode and the "System" tint ([ADR 0044](../adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md) to [ADR 0046](../adr/0046-the-system-tint-follows-the-accent-colour.md)). |
| 2026-12-04 | `v0.0.4` | First release with a plain version and one update channel ([ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md)): the installed 0.0.2 updated itself to it. `v0.0.2-alpha` and `v0.0.3-alpha` (2026-12-03) came before it; their updates were refused (the app said 0.0.3, the feed 0.0.3-alpha). |
| 2026-11-29 | `v0.0.1-alpha` | First test release: `proto` merged into `main` and tagged by `scripts/release.sh`; the GitHub workflow builds the macOS disk image and the Linux AppImage. Everything up to "Collapse to page" (below) is in it. |

## December 2026

| Date | What | Where |
|---|---|---|
| 2026-12-10 | The roadmap in three versions (v0, v1, v2) instead of seven phases; no tasks | [ADR 0058](../adr/0058-the-roadmap-in-three-versions.md) |
| 2026-12-10 | The website: a tagline, a favicon, link previews, a sitemap, and the site verified in Google Search Console | `atelier-website` |
| 2026-12-10 | 0.0.7 prepared on `proto`: version raised, its release notes written (tabs, the Obsidian import, the database menus); not released yet | `atelier-desktop/release-notes/0.0.7.md` |
| 2026-12-10 | Tabs: Cmd+T and a New tab page, Cmd+click, drag to reorder, found again at the next start; page, tabs and search field on the dot grid; the app moves its windows itself on macOS | [ADR 0056](../adr/0056-tabs.md) |
| 2026-12-10 | Importing an Obsidian vault (folder or `.zip`): notes, folders, links, attachments, properties, boards (as databases), task dates and reminders, canvases (as whiteboards). One import window, from Settings or `/import`, with a tab per app and an area to drop on. A click opens a link, mentions show their page's icon | [ADR 0057](../adr/0057-importing-a-folder-of-markdown-notes.md); `import/markdown_folder/` (core), `import_dialog.rs` (desktop) |
| 2026-12-10 | Rename a view from its tab; drag select, multi-select and status options into another order; the date panel and reminders on Date properties (first workspace upgrade, layout 12); a way back from "Edit properties" and from a view choice to the databases | [ADR 0055](../adr/0055-reminders-on-date-properties.md) |
| 2026-12-09 | The GitHub organisation renamed `atelier-workspace`: repositories, update feeds, the website's address and links | every repository |
| 2026-12-09 | The website's release notes page reads the notes from `atelier-desktop` when the site is built, with topics inside each section | [ADR 0050](../adr/0050-release-notes.md), `atelier-website` |
| 2026-12-09 | The page menu's "Import" (new icon) turns the menu into a list of services to import from (Notion for now), in the same panel: the list slides in from the right, the back line brings the menu back from the left (a slide any menu can reuse) | [ADR 0024](../adr/0024-importing-from-notion.md) |
| 2026-12-09 | A search field in Settings (each section is found by its name and other words: "dark", "notion", "remind"…) and in the list of keyboard shortcuts, with the palette's rule (every word typed starts a word of the name or the group's); the list gains "Typing shortcuts" (Markdown shortcuts, `/` and `@`) and "Mouse and trackpad" sections, and "Writing" is split into Writing, Moving, Selecting and Deleting. The search chip drops "In" ("Emma" instead of "In Emma") and takes the colour of the kind it searches: blue for pages, green for databases, purple for whiteboards. A new welcome page: what Atelier does, what is new, the shortcuts to start with | `settings.rs`, `shortcuts_screen.rs`, `omnisearch.rs`, `sample.rs` |
| 2026-12-08 | The date panel with its calendar, end dates, reminders, `@remind` and macOS notifications (on `feat/date-reminders`) | [ADR 0054](../adr/0054-date-panel-and-reminders.md) |
| 2026-12-08 | Importing from HTML exports keeps more of a database's table view: the sorts a whole-workspace export lists, the columns' order from the row pages when the columns come from a CSV, and approximate column widths from a page export. The report now says what is left out: filters (listed without their values), the database's description, and views and hidden columns (not in the export) | [ADR 0024](../adr/0024-importing-from-notion.md), step 6; `import/database_content.rs`, `workspace/importing.rs` (core) |
| 2026-12-06 | Paste rows into another database: rows copied in one database can be pasted into another, from the row menu or with ⌘V (after the selected rows, or at the end of the open database when none is selected). Their values are matched to the target's properties like a page entering a database (same id or name, same type first, then a type that converts, missing options created); what matches nothing stays hidden in the row, and a notice names it. Pasted titles are unchanged; one undo step; refused in a locked database. Also fixed: Duplicate and Paste inside a locked database were refused | [ADR 0053](../adr/0053-pasting-rows-into-another-database.md), `workspace/row_copies.rs`, `benches/row_copies.rs` (core), `row_menu.rs` (desktop) |
| 2026-12-06 | Lock database: a locked database keeps its properties, options, views (its own and its view blocks') and the order of its rows; pages can still be added, copied, deleted and edited in themselves. A lock button at the top right of a database's page and "Lock database" in the view menu (which then offers only "Unlock database"); undoable | [ADR 0052](../adr/0052-locking-a-database.md), `workspace/database_lock.rs` (core), `database_lock.rs`, `view_menu.rs`, `table.rs` (desktop) |
| 2026-12-05 | The row menu: a right-click on a row or card, or a click on a row's handle, offers Copy, Paste, Duplicate and Delete for the row or the selected rows; copies come right after, with their values, content and sub-pages. In a view block, a right-click no longer selects the whole block, and on a column header it opens the property's menu. Rows added with "+ New page" under a view block stay in view behind a "…" line, and a view block's table draws only the rows near the screen | `workspace/row_copies.rs` (core), `row_menu.rs`, `inline_database.rs`, `table.rs` (desktop) |
| 2026-12-05 | "Atelier can't open your workspace" says it plainly when the pages come from an older prototype, lists in a fixed width font the format they were saved in, the format this version reads, the versions of Atelier that created and last upgraded the workspace, this version and the last one run on this computer, and offers "Open in Finder" (its folder) | `startup.rs`, `main.rs`, `last_version.rs` (desktop) |
| 2026-12-05 | Release notes: one file per version in `atelier-desktop/release-notes/`, drafted from the commits by `scripts/release-notes.py` and rewritten for the people who use the app; `release.sh` refuses a version without it; the GitHub Release and a new release notes page on the website show it. The website also takes the app's flat look and downloads the right file directly | [ADR 0050](../adr/0050-release-notes.md) |
| 2026-12-05 | Page format 15: views gain their rows shown, their own column order, where their pages open, whether a view block shows its database's name, coloured board columns and a gallery card size; a database gains "locked". View blocks show 25 rows (or the "Rows shown" chosen in the view's settings: 10, 25, 50, 100), then as many more with "Load more" under the table or gallery, or under each board column; choosing the setting goes back to that number | [ADR 0051](../adr/0051-view-settings-in-page-format-15.md), `database/view.rs` (core), `inline_database.rs`, `view_menu.rs` (desktop) |
| 2026-12-05 | One scroll gesture moves pages and databases along one axis: its first move picks up-or-down or sideways, until it ends (not on whiteboards). In a view block, the view tabs, settings and "New" stay in place while the table scrolls sideways; "Data Source" in the view settings changes the block's database, and changing it asks which view to bring | `scroll_axis.rs`, `inline_database.rs`, `view_menu.rs`, `page_palette.rs` (desktop) |
| 2026-12-05 | View blocks: the database's icon and name above the views, the size of a level 2 heading (a click opens it); "Change source" in a block's tab menu plugs it into another database (one undo step) | `Workspace::change_view_block_source` (core), `inline_database.rs`, `page_palette.rs`, `view_menu.rs` (desktop) |
| 2026-12-05 | The side panel is resized: its left edge is dragged in steps of the dot grid, with a haptic tick at each step, between 360 px and 216 px of page left in view; its width is kept in the device's preferences for every panel. While the edge is held, the resize cursor stays over the whole window and the panel's cover keeps its width under a strong Gaussian blur, then fades back in, sharp, at the new width; the covers' buttons stay hidden | [ADR 0048](../adr/0048-two-panes-in-one-editor.md), `panel_resize.rs` (desktop) |
| 2026-12-05 | Covers fade between pages: going to another page (in full page or in the side panel), its cover fades in over the cover left (220 ms); the side panel keeps its cover's frame when it changes row | `page_cover.rs` (desktop) |
| 2026-12-05 | The side panel moves: it slides in from the page's right edge and out again (closed at once, out of reach while it leaves); on ⌘O it grows over the page it covers and becomes the page, keeping its caret and scroll, the page's content fading in | [ADR 0048](../adr/0048-two-panes-in-one-editor.md), `panel_motion.rs`, `motion.rs` (desktop) |
| 2026-12-05 | Back and forward return to where a page was left: the item at the top, named by what it shows (a block, a database row), and the tables' sideways scroll; ready for a table of contents | [ADR 0049](../adr/0049-scroll-anchors.md), `scroll_anchor.rs` (desktop) |
| 2026-12-05 | The side panel: a page opened from a database view opens in a panel on the right, half of the window, editable like the main page; its buttons on the left: × or Escape closes it, as does any page change, and ⌘O or its button (its tooltip gives the shortcut) opens it in full page; a press on either side gives that side the keyboard; a row page's options wrap onto more lines; fixed: a menu opened over a page with a cover crashed the app | [ADR 0048](../adr/0048-two-panes-in-one-editor.md), `side_panel.rs` (desktop) |
| 2026-12-05 | Database views, card values edited in place: a click on a card's value edits it as in the table, a click elsewhere opens the page; an empty value is filled in on the page | `gallery.rs`, `card_drag.rs` (desktop) |
| 2026-12-05 | Database views, editing in place: a row's icon changes from the table and the cards without opening the page; "+" after the view tabs asks the new view's name and layout | `icon_picker.rs`, `view_menu.rs` (desktop) |
| 2026-12-05 | Database views, cards: gallery and board cards resting in the menus' neutral colour with the Paper's grain, lifting under the pointer (150 ms, 3 px, a small shadow, a hint of tint); the gallery fills its width, cards stretched to line up with "New"; board groups on their option's colour | `card_lift.rs`, `gallery.rs`, `board.rs` (desktop) |
| 2026-12-05 | Database views, Shift in the table: Shift+click on the row boxes selects a range (previewed while Shift is held over a box), Shift+click on a checkbox cell gives its value to the range and to the selected rows | `row_selection.rs` (desktop) |
| 2026-12-05 | Database views, first batch: a second click on a column header closes its menu, which opens centred under the column; a row is dragged by any of its cells; moving a row in a sorted view takes the shown order, removes the sort and says so; a double click on a column's edge fits it to its content | [ADR 0047](../adr/0047-moving-rows-in-a-sorted-view.md) |
| 2026-12-05 | A "System" tint, the default: the tint nearest to the system's accent colour, read on macOS and through the Linux desktop portal (GNOME, KDE) when the window comes back to the front | [ADR 0046](../adr/0046-the-system-tint-follows-the-accent-colour.md) |
| 2026-12-04 | A flat visual system: a palette computed in OKLCH from the tint (Blue, Ink, Sage, Lilac, Blush, Sand, Carbon) and the mode; dark mode with an "Appearance" setting (System, Light, Dark); 1 px strokes instead of shadows, one overlay shadow, menus of tracing paper (light) or Paper (dark); `theme.rs` split into the `theme/` module | [ADR 0044](../adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md) |
| 2026-12-04 | Secondary text reads at body-text contrast (4.5:1) in light mode | [ADR 0045](../adr/0045-secondary-text-reads-at-body-text-contrast.md) |
| 2026-12-04 | Official versions are plain numbers, the app follows one update feed, release candidates are built and installed locally (`scripts/install-candidate.sh`, a third kind of build that keeps the real workspace and its updates) | [ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md) |
| 2026-12-04 | The window on the dot grid: the page as a sheet on the app's dotted background, the pinned sidebar's sizes on the grid, the favourites row shown as a placeholder | [ADR 0042](../adr/0042-the-window-on-the-dot-grid.md) |
| 2026-12-03 | The public website, in its own repository (`atelier-website`): a single page built by GitHub Actions and served by GitHub Pages; each release of the app opens a pull request that updates it | [ADR 0040](../adr/0040-public-website.md) |
| 2026-12-03 | Updating the app: the app's only HTTP client, a signed update feed (minisign, official keys in GitHub), the checked update put in place when the app quits, Settings › Updates, a card after an update | [ADR 0038](../adr/0038-updating-the-app.md) |
| 2026-12-03 | Several versions and one workspace: a workspace saved by an older release is upgraded as it opens (after a backup), a newer one opens read-only with an "Update Atelier" bar, or a screen offers the backup from before the update; builds that aren't official keep their data in "Atelier Dev"; Settings › About; `release.sh` refuses a version without its golden workspace | [ADR 0037](../adr/0037-data-migrations-from-the-first-release.md), [ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md) |
| 2026-12-03 | A page whose blocks are deeper than the tree allows is repaired as it opens, losing nothing; whiteboards gain a zoom menu and a board centre | [ADR 0041](../adr/0041-repairing-a-page-as-it-opens.md) |

## November 2026

| Date | What | Where |
|---|---|---|
| 2026-11-30 | A softer swipe: armed past 180 px (blue arrow, haptic click), it goes when the fingers leave; the arrow resists like a spring and slides back out | [ADR 0035](../adr/0035-a-softer-swipe.md) |
| 2026-11-30 | Trackpad gestures: a two-finger swipe goes back or forward (macOS), with an arrow at the page's edge; a mouse's back and forward buttons (macOS and Linux); haptic clicks on the trackpad each time a drag's drop line moves and when a swipe navigates; the end of a swipe and its momentum never scroll the document it opened | [ADR 0034](../adr/0034-trackpad-gestures-and-haptic-feedback.md) |
| 2026-11-30 | Command registry: every shortcut in one table, adapted to the keyboard layout (GPUI's tables on macOS; French, Belgian and German on Linux) and shown as typed (⌘: on AZERTY); tooltips on the sidebar's buttons; commands in Cmd+K with "cmd" then Tab; a "Keyboard shortcuts" list in Settings | [ADR 0033](../adr/0033-command-registry-and-keyboard-layouts.md) |
| 2026-11-30 | Multi-line selection judged enough as it is: Shift+Up and Shift+Down select whole blocks, one more at each press | [ADR 0010](../adr/0010-block-selection.md) |
| 2026-11-29 | Never lose anything: automatic encrypted backups (daily, kept 7 days / 4 weeks / 6 months), "Back up now" and restore in Settings; exports to Markdown (databases also as CSV) and static HTML | [ADR 0032](../adr/0032-never-lose-anything.md) |
| 2026-11-29 | Selecting cards on a whiteboard with a rectangle; dragging, moving or binning several cards at once | [ADR 0031](../adr/0031-selecting-cards-on-a-whiteboard.md) |
| 2026-11-29 | The block menu from the keyboard (Cmd+/, Cmd+: on AZERTY) | [ADR 0030](../adr/0030-block-menu-from-the-keyboard.md) |
| 2026-11-29 | Dragging documents between the sidebar's tree and the open document (page, whiteboard or database), several at once | [ADR 0029](../adr/0029-dragging-documents-to-and-from-the-tree.md) |
| 2026-11-29 | "Collapse to page": selected blocks or cards go into a new page that takes the first one's place, in one undo step | [ADR 0028](../adr/0028-collapse-to-page.md) |
| 2026-11-29 | The app's icon (not final), used by both bundle scripts | `atelier-desktop/assets/app-icon/` |
| 2026-11-29 | Omnisearch (Cmd+K): titles and content of every document through an FTS5 index inside the encrypted database; filters (`db`, `page`, `wb`, `title`, `bin`) typed then Tab; database layout 10 | [ADR 0027](../adr/0027-searching-content.md) |
| 2026-11-29 | Crash safety: the app killed while saving, writing files, closing or importing reopens on its last save; closing never drops unsaved changes | [ADR 0026](../adr/0026-crash-safety.md) |
| 2026-11-29 | Whiteboard skeleton: a third kind of document holding cards for its sub-documents, shown on the app's background | [ADR 0025](../adr/0025-whiteboard-skeleton.md) |
| 2026-11-29 | Importing from Notion: page and workspace exports, databases with their properties and rows, step by step with progress, cancelling and a report | [ADR 0024](../adr/0024-importing-from-notion.md) |
| 2026-11-29 | Data sources and view blocks: a database shown in any page through a view block with its own views; "Push" to the data source; rows in the sidebar | [ADR 0023](../adr/0023-data-sources-and-view-blocks.md) |
| 2026-11-29 | Toggle headings 1 to 4 | `BlockKind` (core) |
| 2026-11-29 | British English for every word the user sees | [CLAUDE.md](../CLAUDE.md) |
| 2026-11-29 | Linux: window buttons on the left by default, or on the right, or where the desktop puts them | [ADR 0016](../adr/0016-device-preferences.md) |
| 2026-11-28 | Speed of big databases and images: views kept between frames, big galleries and boards shown in parts ("Load more"), pages on screen never unloaded, images decoded into smaller copies off the interface thread, a few at a time | [Performance](../architecture/performance.md), [ADR 0021](../adr/0021-reading-images-off-the-interface-thread.md) |
| 2026-11-28 | Tidying the workspace up when quitting (unused files removed, space given back) | [ADR 0022](../adr/0022-tidying-up-when-the-app-quits.md) |
| 2026-11-27 | A log file, and a notice after a crash | [ADR 0020](../adr/0020-app-log.md) |
| 2026-11-27 | Equations drawn as formulas (inline and as blocks) | [ADR 0019](../adr/0019-rendering-equations.md) |
| 2026-11-27 | Image blocks and file blocks | [ADR 0017](../adr/0017-page-icons-and-covers.md) |
| 2026-11-27 | Databases: sorts and filters, the Date property, gallery and board views (cards dragged between columns), databases shown inside a page | [ADR 0008](../adr/0008-databases.md) |
| 2026-11-27 | Table rows: selection boxes, dragging the selection, inline title for "New page"; resizable columns | ADR 0008 |
| 2026-11-26 | Database views as tabs (add, rename, delete, reorder), hidden properties, view and property menus, icons for properties and views | ADR 0008 |
| 2026-11-26 | Cover picker with tabs (Pattern, Local); dot grid and graph paper covers drawn by the app | [ADR 0017](../adr/0017-page-icons-and-covers.md) |
| 2026-11-25 | Toward V0.1: Cmd+K search of titles, "Move to" and "Rename" in the page menu, the workspace's name renamed in place | [ADR 0018](../adr/0018-search-palette-and-workspace-name.md) |
| 2026-11-25 | Shift+Enter: a line break inside a block; the "Mono" block font | `Page::insert_line_break`, `BlockFont::Mono` (core) |
| 2026-11-25 | Polish: the cursor blinks with fades and glides; inline code has an inside and an outside; the ⋮⋮ handle covers its block; "Delete" and "Move to Bin" turn red | `caret_motion.rs`, `code_edges.rs` (desktop) |
| 2026-11-24 | Covers: file dialog or dropped file, repositioning, shown through the floating sidebar; only unsaved images in memory | ADR 0017 |
| 2026-11-24 | Block menu with search and sub-menus, menu over selected text, Lucide icons for the menus | [ADR 0012](../adr/0012-block-menu-clipboard-code.md) |
| 2026-11-24 | Links to sub-pages: Duplicate copies the sub-page, Delete sends it to the Bin | [ADR 0011](../adr/0011-trash.md) |
| 2026-11-24 | Hover trail on sidebar rows; top bar back above the page | [ADR 0015](../adr/0015-sidebar-hidden-floating-pinned.md) |
| 2026-11-23 | Sidebar hidden, floating or pinned, with the paper material; paper colour per device | ADR 0015, [ADR 0016](../adr/0016-device-preferences.md) |
| 2026-11-23 | Sidebar tree: drag and drop, keyboard, copying a page with its sub-pages | ADR 0015 |
| 2026-11-23 | Page icons: emoji or symbol, with a picker and a forgiving English and French search | ADR 0017 |
| 2026-11-23 | Fonts: San Francisco on macOS, Inter elsewhere; Lora and Lilex | [Design](../product/design.fr.md) |
| 2026-11-22 | Dates in the text (`@tomorrow`), the date panel; Settings panel (Cmd+,) | [ADR 0014](../adr/0014-dates-and-reminders.md) |
| 2026-11-20 | Text styles, Markdown shortcuts while typing, web links, a font per block, page mentions and backlinks, inline equations | [ADR 0013](../adr/0013-text-styles-mentions.md) |
| 2026-11-20 | The Bin: deleted pages can be restored | [ADR 0011](../adr/0011-trash.md) |
| 2026-11-20 | Block menu, copy and paste of blocks, code blocks; moving blocks with Cmd+Shift+Up/Down | ADR 0012 |
| 2026-11-20 | Linux: windows on Wayland and X11, the window frame drawn by the app | `window_frame.rs` (desktop) |
| 2026-11-19 | Nested blocks, folding toggles; selecting, dragging and moving whole blocks; the first UI tests | [ADR 0004](../adr/0004-pages-and-block-tree.md), [ADR 0010](../adr/0010-block-selection.md) |
| 2026-11-19 | Databases: properties, values and rows; the table with editable cells | ADR 0008 |
| 2026-11-19 | No data migrations before the first release | [ADR 0009](../adr/0009-no-migrations-before-first-release.md) |
| 2026-11-17 | Saving to disk (versioned format, SQLite), encryption with a key derived from the recovery phrase, one app per workspace | [ADR 0003](../adr/0003-encrypted-local-database.md), [ADR 0007](../adr/0007-saving-pages.md) |

## October 2026

| Date | What | Where |
|---|---|---|
| 2026-10-31 | GPUI from Zed's repository, Inter shipped; the editor draws only the visible blocks (`--stress`, `--scroll-test`); motion and whiteboard prototypes | [ADR 0006](../adr/0006-gpui-from-zed-repository.md) |
| 2026-10-30 | Pages and sub-pages, the sidebar, back and forward; undo and redo | ADR 0004, [ADR 0005](../adr/0005-undo-with-page-snapshots.md) |
| 2026-10-25 | Split into three repositories; the core split into one module per object; the project renamed Atelier (formerly "Brain2") | [ADR 0002](../adr/0002-multiple-repositories.md) |
