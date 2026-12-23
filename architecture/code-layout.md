# Code layout

> [Home](../README.md) › [Architecture](README.md)

Every module of the code, as it is on 2026-11-30. Each file starts with a
module doc (`//!`) that says more; `cargo doc --no-deps --open` shows them
all. How the parts work together: [how the core works](core.md) and
[desktop interface](desktop-interface.md).

## Repositories

Cloned side by side ([ADR 0002](../adr/0002-multiple-repositories.md)):

| Repository | Folder | Role |
|---|---|---|
| `atelier-core` | `atelier-core/` | The Rust library: all the logic and the data, no UI |
| `atelier-desktop` | `atelier-desktop/` | The GPUI app for macOS and Linux |
| `atelier-ipad` | `atelier-ipad/` | The native Swift app for the iPad (prototype), over the core through `atelier-ffi` ([ADR 0093](../adr/0093-the-ipad-app.md)) |
| `atelier-docs` | `atelier-docs/` | Product spec, roadmap, architecture, ADRs, guide |
| *later* `atelier-mailbox` | | Self-hosted sync server ("mailbox") |
| *later* `atelier-android` | | Android app, through bindings of the core |

## atelier-core

```
atelier-core/
├── src/
│   ├── lib.rs              entry point: module list, the public API (re-exports)
│   ├── ids.rs              BlockId, DocumentId, WorkspaceId, PropertyId, AssetId, ViewId…
│   ├── caret.rs            Caret: the cursor position in a page
│   ├── text.rs             cursor movement inside text (graphemes, words)
│   ├── text_table.rs       TextTable: the cells of a simple table, in a page or on a whiteboard (ADR 0074)
│   ├── dates.rs            CalendarDate, TimeOfDay: dates in the text, reading typed dates
│   ├── markdown.rs         blocks as Markdown, and back (clipboard, export)
│   ├── clipboard.rs        copied blocks: Markdown for other apps, exact blocks for Atelier
│   ├── block/
│   │   ├── mod.rs          Block
│   │   ├── kind.rs         BlockKind: block types and the rules that depend only on the type
│   │   └── marks.rs        text styles as marks (bold…, links, mentions, dates, equations)
│   ├── page/
│   │   ├── mod.rs          Page: a title followed by blocks
│   │   ├── editing.rs      what the keyboard does: split, merge, Markdown shortcuts, turn into
│   │   ├── tree.rs         nested blocks: depths, toggles, Tab and Shift+Tab (ADR 0004)
│   │   ├── groups.rs       selected blocks: delete, duplicate, move, indent, paste (ADR 0010)
│   │   ├── styles.rs       text styles on a selection, shortcuts while typing, fonts
│   │   ├── inline_objects.rs  a mention, an equation or a date: one character and its mark
│   │   ├── mentions.rs     page mentions (@Page)
│   │   ├── equations.rs    inline equations
│   │   ├── dates.rs        dates in the text (@tomorrow)
│   │   ├── images.rs       image and file blocks
│   │   ├── tables.rs       simple tables: placing one, changing its cells
│   │   ├── appearance.rs   PageIcon, PageCover
│   │   ├── database_views.rs  the databases a page shows through view blocks
│   │   └── invariants.rs   the rules every page respects (validate)
│   ├── database/           databases (ADR 0008, ADR 0023)
│   │   ├── mod.rs          Database
│   │   ├── data_source.rs  DataSource: properties and rows
│   │   ├── property.rs     Property, PropertyType, options, status groups
│   │   ├── value.rs        PropertyValue
│   │   ├── date_value.rs   date values (a day, or a period)
│   │   ├── page_properties_values.rs  the values a page holds, wherever it is
│   │   ├── editing.rs      changing properties, options and values
│   │   ├── adoption.rs     a page entering a database: matching its values
│   │   ├── conversion.rs   turning a value into another type
│   │   ├── input.rs        typed text in a cell ↔ value
│   │   ├── names.rs        comparing names without case or accents
│   │   ├── view.rs         View, ViewLayout (table, gallery, board)
│   │   ├── sort.rs, filter.rs, date_filter.rs  which rows a view shows, in which order
│   │   ├── board.rs        a board's columns
│   │   ├── rows.rs         the manual order of rows
│   │   ├── invariants.rs   DatabaseError and validate
│   │   └── merged.rs       a database from its sync copy's parts, repaired after a merge
│   ├── whiteboard/
│   │   ├── mod.rs          Whiteboard, its centre (ADR 0025)
│   │   ├── element.rs      WhiteboardElement and its kinds (ADR 0067)
│   │   ├── connector.rs    arrows, and the path they take
│   │   ├── siblings.rs     what a click on a connection point adds (ADR 0102)
│   │   ├── holding.rs      what holds arrows, and what becomes of them (ADR 0095)
│   │   ├── outline.rs      the lines shapes and arrowheads are drawn with
│   │   ├── editing.rs      moving, resizing, layers, copies, scenes
│   │   ├── strokes.rs      what is drawn by hand, in tiles (ADR 0068)
│   │   └── geometry.rs     points, sizes and rectangles of the canvas
│   ├── workspace/
│   │   ├── mod.rs          Workspace: the index, loaded documents, edit_page, save_changes
│   │   ├── store.rs        PageStore trait, StoreError, MemoryPageStore
│   │   ├── sync_copies.rs  check_sync_copies: saved documents compared with their Loro copies
│   │   ├── sync_devices.rs  the workspace's list of devices: names, removals (ADR 0087)
│   │   ├── sync_exchange.rs  changes with another device: versions, changes_for, receive_changes
│   │   ├── keyring.rs      what an atelier's keyring holds, and its changes (ADR 0110)
│   │   ├── new_key.rs      NewKey: what a device with a former key is given (ADR 0110 §10)
│   │   ├── sync_packet.rs  SyncMessage sealed into a packet, and opened (ADR 0083 §4)
│   │   ├── history.rs      undo and redo (ADR 0005)
│   │   ├── links.rs        how a parent lists a child: page block, card, row, top level
│   │   ├── moving.rs       moving and copying documents in the tree
│   │   ├── row_copies.rs   copying database rows after a row (Duplicate, Paste)
│   │   ├── placing.rs      placing a document at a spot (page, whiteboard, database)
│   │   ├── collapsing.rs   "Collapse to page" (ADR 0028)
│   │   ├── trash.rs        the Bin (ADR 0011)
│   │   ├── whiteboards.rs  creating, opening and changing whiteboards
│   │   ├── board_elements.rs  links, removing and pasting cards, linked pages
│   │   ├── databases.rs    databases in the workspace: rows, cells, open_database
│   │   ├── database_views.rs  view blocks (ADR 0023)
│   │   ├── assets.rs       images and files; closing and tidying up (ADR 0022)
│   │   ├── search.rs       Workspace::search, the omnisearch (ADR 0027)
│   │   ├── importing.rs    writing an import into the workspace (ImportJob)
│   │   ├── settings.rs     WorkspaceSettings
│   │   ├── name.rs         the workspace's name
│   │   └── invariants.rs   the rules every workspace respects (validate)
│   ├── storage/
│   │   ├── mod.rs          how documents are written and read back
│   │   ├── format.rs       versioned bytes of pages, whiteboards and values (postcard)
│   │   ├── sqlite.rs       SqlitePageStore: the encrypted database, the FTS5 index
│   │   ├── atelier.rs      Atelier: the keyring and the workspaces on this device (ADR 0110)
│   │   ├── folder.rs       a workspace on disk: lock, keys file, every state of the folder
│   │   ├── backup.rs       BackupFolder, restore_backup (ADR 0032)
│   │   ├── page_versions.rs the history of a page (ADR 0079)
│   │   ├── crdt_copies.rs  the Loro copy of each document, written at each save (ADR 0082)
│   │   ├── sync_exchange.rs the copies' versions, the changes another device lacks, merging
│   │   └── migrations/     upgrading an older workspace, one file per layout (ADR 0037)
│   ├── crdt/               documents as Loro documents, for sync (ADR 0082)
│   │   ├── mod.rs
│   │   ├── shared.rs       the Loro document, ordered ids, versioned values, errors
│   │   ├── page.rs         PageCrdt: a page written as changes, merged by block, read back
│   │   ├── whiteboard.rs   WhiteboardCrdt: merged by element and stroke, repaired when read
│   │   └── workspace.rs    WorkspaceCrdt: the tree of documents, names, favourites, settings
│   ├── crypto/
│   │   ├── key.rs          WorkspaceKey
│   │   ├── phrase.rs       RecoveryPhrase: 24 words, the key is computed from them
│   │   ├── keys_file.rs    KeysFile: workspace id, key check, the key wrapped with the atelier's
│   │   ├── sync_keys.rs    SyncKeys: the keys of the packets and of the proof, derived from the key
│   │   └── vault.rs        KeyVault: the system keychain, or memory/files for tests
│   ├── search/
│   │   └── mod.rs          search words, filters, excerpts (ADR 0027)
│   ├── export/             ExportJob: Markdown, CSV, HTML (ADR 0032, 0090), `.base` files (ADR 0064)
│   │   ├── plan.rs         where each document goes, relative links
│   │   ├── markdown_files.rs, html_files.rs, values.rs
│   │   ├── html_files/     blocks as a tree, property values, views, style.css (ADR 0090)
│   │   └── tests.rs
│   ├── import/             reading other apps' exports (ADR 0024)
│   │   ├── reader.rs       ImportReader: what a format's reader provides
│   │   ├── archive.rs      the .zip files, or a folder
│   │   ├── html_export.rs  the reader of HTML exports
│   │   ├── page_export.rs  the tree of documents
│   │   ├── page_content.rs, database_content.rs
│   │   ├── icons.rs        other apps' symbols matched to Atelier's
│   │   ├── markdown_folder/  the reader of folders of notes (ADR 0057):
│   │   │                   index, frontmatter, blocks, inline, board, canvas
│   │   └── workspace_backup/  the reader of workspace backups (ADR 0059):
│   │                       blocks, text, database
│   └── test_support.rs     helpers for unit tests
├── tests/                  integration, property and crash tests (see the testing guide)
│   ├── golden.rs           every golden workspace opens with all it held (ADR 0037)
│   ├── support/            content shared with the examples (golden_content.rs)
│   └── fixtures/workspaces/  one golden workspace per release, never deleted
├── examples/               make_golden_workspace.rs, run at each release candidate
├── benches/                criterion benchmarks
├── atelier-sync/           the second crate: the network (ADR 0083 §2), never in the core
│   ├── src/lib.rs          SyncService, SyncEvent, SyncRequest
│   ├── src/service.rs      the service's thread, finding devices (mDNS), what the app hears
│   ├── src/atelier_sync.rs  AtelierSync: the keyring, the open workspace and the others (ADR 0110)
│   ├── src/background.rs   the workspaces not open, on a thread of their own
│   ├── src/connection.rs   one connection: hello, proof, then the exchange of packets
│   ├── src/frames.rs       the bytes on a connection, cut into frames
│   ├── tests/ateliers.rs   two devices of one atelier: offload, deletion, removal, new phrase
│   └── tests/two_devices.rs  two devices over a real connection on this computer
├── atelier-ffi/            the third crate (branch `feat/ipad-ffi`, not merged yet): UniFFI
│   │                       bindings for the iPad app, the core's own thread, the sample workspace (ADR 0093)
│   └── src/                workspace.rs (the calls), records.rs, stroke_bytes.rs, sample.rs, vault.rs…
├── tools/uniffi-bindgen/   generates the Swift bindings (same branch)
└── scripts/check.sh        every check before a commit (both crates)
```

## atelier-desktop

```
atelier-desktop/
├── src/
│   ├── main.rs             entry point: log, startup, fonts, shortcuts, the window
│   ├── startup.rs          which workspace opens, where it lives on disk
│   ├── key_screens.rs      the recovery phrase screens, restoring a missing database
│   ├── join_screen.rs      joining an atelier with its phrase: looking for a device (ADR 0086)
│   ├── joining.rs          what joins: a new computer, or the open atelier (ADR 0110)
│   ├── new_phrase_screen.rs  the window that changes the recovery phrase (ADR 0110 §10)
│   ├── arrival_screen.rs   an atelier with no workspace here yet
│   ├── held_atelier.rs     the open atelier, handed to the editor's window
│   ├── system_authentication.rs  Touch ID or the password, before the phrase is shown
│   ├── commands/           the command registry (ADR 0033)
│   │   ├── mod.rs          COMMANDS, bind_keys, shortcut labels
│   │   ├── keyboard.rs     KeyboardLayout: adapting shortcuts to the layout
│   │   └── linux_layouts.rs  French, Belgian and German tables on Linux
│   ├── editor/             the window (one Editor, one module per feature)
│   │   ├── mod.rs          Editor: input, the page's blocks, saving, render()
│   │   ├── card_heights.rs the height of a gallery's cards, measured without drawing them
│   │   ├── motion.rs       the sidebar's spring, the easing curves of the side panel
│   │   ├── pane.rs         Pane: the page on screen (caret, selections, block list, drags; ADR 0048)
│   │   ├── panel_motion.rs the side panel sliding in and out, growing into the page on ⌘O
│   │   ├── panel_resize.rs the side panel's edge dragged in dot-grid steps, its width kept
│   │   ├── row_menu.rs     the row menu: Copy, Paste, Duplicate, Delete on rows and cards
│   │   ├── scroll_anchor.rs  places in a page: the anchor at the top, scrolling back to it (ADR 0049)
│   │   ├── scroll_axis.rs  one scroll gesture moves pages and databases along one axis
│   │   ├── side_panel.rs   the side panel: the parked pane, opening, closing, drawing it (ADR 0048)
│   │   ├── text and blocks: caret_motion, code_edges, text_styles, link_editor,
│   │   │   inline_objects, mentions, equation_editor, equation_render,
│   │   │   equation_blocks, date_editor, image_blocks, file_blocks, decoded_images,
│   │   │   table_blocks
│   │   ├── selecting and moving: block_selection, block_drag, block_flash,
│   │   │   block_menu, text_menu, drag_label, edge_scroll
│   │   ├── databases: table, cell_editing, property_menu, column_resize,
│   │   │   row_selection, view_menu, view_sorts, view_filters, view_cache,
│   │   │   gallery, board, card_drag, inline_database
│   │   ├── whiteboard_view  a whiteboard: its state, its camera, its layers on screen
│   │   ├── whiteboard_*    gestures, tools, elements, documents, text, strokes,
│   │   │   menu, style_bar, clipboard, scenes (ADR 0067, ADR 0068)
│   │   ├── linked_pages    "Linked pages" under a page
│   │   ├── whiteboard_zoom  a whiteboard's zoom menu, board centre and its cross
│   │   ├── sidebar, sidebar_motion, sidebar_folds, sidebar_drag,
│   │   │   sidebar_keyboard, document_drop, workspace_name, material, emoji_colors
│   │   ├── menus and panels: menu, page_menu, page_palette, omnisearch,
│   │   │   settings, shortcuts_screen, tooltip, notice, trash (the Bin),
│   │   │   icon_picker, cover_picker, cover_pattern, page_cover, hover_trail, growth,
│   │   │   text_field
│   │   ├── backups, export_screen, import_screen, import_dialog
│   │   ├── sync            the sync service started, answered, told of saves; this device named (ADR 0083, 0087)
│   │   ├── sync_settings   Settings › Sync: the switch, this device's name, the devices, "Remove"
│   │   ├── atelier         the atelier's workspaces, joining another one, its phrase (ADR 0110)
│   │   ├── atelier_settings  Settings › Workspaces and Settings › Encryption
│   │   ├── workspace_switcher  the menu on the workspace's name (ADR 0109)
│   │   ├── sync_panel      the sync's icon in the sidebar's footer and its panel (ADR 0088)
│   │   ├── navigation_gestures  the two-finger swipe and the mouse's back and forward buttons (ADR 0034)
│   │   └── test_support    UI tests in GPUI's test window
│   ├── workspaces.rs       which workspace of the atelier opens (ADR 0109, 0110)
│   ├── pairing_join.rs     the window that asks a nearby device for its atelier (ADR 0105)
│   ├── navigation.rs       back and forward between documents, the place each step returns to (ADR 0049)
│   ├── haptics.rs          the trackpad's haptic clicks (ADR 0034)
│   ├── tablet_input/       a tablet's pen and fingers, on each system (ADR 0103)
│   ├── system_accent.rs    the system's accent colour, for the "System" tint (ADR 0046)
│   ├── theme/              design tokens (ADR 0044)
│   │   ├── colour          OKLCH to Hsla, mixing, contrast
│   │   ├── tint, appearance  what the user picks: the tint, light/dark/system
│   │   ├── tint_choice     a tint or "System", the tint nearest to the system's accent
│   │   ├── palette/        the colour tokens, the rules of each mode, derived roles
│   │   ├── active          the palette in use, as GPUI global state
│   │   ├── paper           how the sheet and the Paper are drawn
│   │   └── fonts, layout, blocks, menus, whiteboard  the sizes
│   ├── fonts.rs            the fonts shipped with the app
│   ├── preferences.rs      this device's preferences (tint, appearance, window buttons, auto snap, sync)
│   ├── page_icons.rs, icon_search.rs  the icon catalogue and its search
│   ├── window_frame.rs     the window's frame on Linux
│   ├── app_log.rs          the log file and the crash mark (ADR 0020)
│   ├── assets.rs           files GPUI loads by path (icons)
│   ├── sample.rs           the welcome pages, generated workspaces
│   ├── stress_databases.rs `--stress-databases`
│   └── perf.rs             timings printed with --timings
├── assets/                 fonts, icons, the app's icon, search keywords
├── examples/               prototypes: motion, whiteboard, fonts
├── scripts/                check.sh, run.sh, bundle-macos.sh, bundle-linux.sh, release.sh,
│                           check-golden-workspace.sh (and its test)
└── .github/workflows/      CI (checks on macOS and Linux) and release builds
```

Next: "Show in Finder", an `api.rs` of commands for the mobile apps,
`sync/`, `ffi/`.
