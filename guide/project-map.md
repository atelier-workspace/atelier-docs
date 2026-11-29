# Map of the project

> [Home](../README.md) › [Guide](README.md)

Atelier is split into several git repositories, cloned side by side in one
folder ([ADR 0002](../adr/0002-multiple-repositories.md)):

```
Atelier/                    A plain folder (not a repository)
├── CLAUDE.md               One line: imports docs/CLAUDE.md
│
├── core/                   Repository atelier-core: the logic, no user interface
│   ├── Cargo.toml          Name, version, dependencies
│   ├── Cargo.lock          Exact versions of every dependency (generated)
│   ├── src/
│   │   ├── lib.rs          Entry point: module list and public API
│   │   ├── ids.rs          BlockId, DocumentId, WorkspaceId, PropertyId, SelectOptionId
│   │   ├── caret.rs        Caret (cursor position)
│   │   ├── text.rs         Moving through text (graphemes, words)
│   │   ├── block/          Block (mod.rs) and BlockKind (kind.rs)
│   │   ├── page/           Page (mod.rs), editing.rs, tree.rs (nested blocks), groups.rs (selected blocks, paste), styles.rs (text styles, links, fonts), inline_objects.rs, mentions.rs (@Page), equations.rs, dates.rs (@tomorrow), invariants.rs; dates.rs (CalendarDate, reading typed dates); markdown.rs and clipboard.rs (copying blocks)
│   │   ├── whiteboard/     Whiteboard, its cards and their rules (mod.rs, ADR 0025)
│   │   ├── database/       Database (mod.rs), property.rs, value.rs, page_properties_values.rs, editing.rs, input.rs, adoption.rs, conversion.rs, names.rs, invariants.rs
│   │   ├── workspace/      Workspace and its index (mod.rs), history.rs (undo), moving.rs (moving and copying pages), assets.rs (images), trash.rs (the trash), whiteboards.rs (creating, opening and changing whiteboards), links.rs (how a parent lists a child: page block, row, card), importing.rs (writing an import), settings.rs (WorkspaceSettings), store.rs, invariants.rs
│   │   ├── storage/        Saving documents: format.rs (versioned bytes of pages and whiteboards), sqlite.rs (the database), folder.rs (a workspace on disk)
│   │   ├── import/         Importing other apps' exports (ADR 0024): ImportedTree (mod.rs), archive.rs (the .zip files), page_export.rs (the tree of documents), page_content.rs (a page's HTML into blocks), database_content.rs (a database's properties and rows), icons.rs (other apps' symbols matched to Atelier's)
│   │   └── crypto/         Encryption: the key, the recovery phrase, the keys file, the keychain
│   ├── tests/              Integration and property tests (see section 5)
│   └── scripts/check.sh    All checks to run before a commit
│
├── desktop/                Repository atelier-desktop: the app people run
│   ├── Cargo.toml          Depends on GPUI and on ../atelier-core
│   ├── src/
│   │   ├── main.rs         Entry point: window, menu, shortcuts
│   │   ├── assets.rs       Files loaded by path (the interface icons)
│   │   ├── editor/         The window: block editor (mod.rs), sidebar and top bar (sidebar.rs), how the sidebar hides, floats and pins (sidebar_motion.rs), the two-beat unfolding of its tree (sidebar_folds.rs), the app's background and the sidebar's material (material.rs), the main color of emoji for that material (emoji_colors.rs), database table and row properties (table.rs), cell editing (cell_editing.rs), property menu (property_menu.rs), single-line text field (text_field.rs), selecting whole blocks (block_selection.rs), the block menu (block_menu.rs), dragging blocks (block_drag.rs), the notice bar for errors (notice.rs), the trash panel, bar and confirmation (trash.rs), a whiteboard shown in the window: canvas, cards, title, toolbar (whiteboard_view.rs), text styles (text_styles.rs), web links (link_editor.rs), how mentions, equations and dates are drawn and clicked (inline_objects.rs), the `@` menu (pages and dates) and backlinks (mentions.rs), the equation field (equation_editor.rs), the date panel (date_editor.rs), the Settings panel (settings.rs), the look shared by menus (menu.rs), the page menu (page_menu.rs), the menu over selected text (text_menu.rs), dragging pages in the tree (sidebar_drag.rs), carrying a document between the tree and the open document (document_drop.rs), fading hover highlights (hover_trail.rs), the keyboard in the tree (sidebar_keyboard.rs), a page's cover (page_cover.rs), the cover picker (cover_picker.rs) and pattern covers (cover_pattern.rs), the icon picker (icon_picker.rs; its catalog and search are page_icons.rs and icon_search.rs, next to main.rs), UI test helpers (test_support.rs)
│   │   ├── navigation.rs   Back and forward between pages
│   │   ├── preferences.rs  This device's preferences (the paper color)
│   │   ├── theme.rs        Colors and typography (design tokens)
│   │   └── sample.rs       The demo pages shown at launch
│   └── scripts/check.sh
│
└── docs/                   Repository atelier-docs: this documentation
    ├── README.md           Home: map of the documentation
    ├── product/            Product spec (French), one page per topic
    ├── roadmap/            Phases and schedule
    ├── architecture/       Technical design
    ├── guide/              This guide
    ├── research/           Studies of other projects
    ├── CLAUDE.md           Shared working rules
    └── adr/                Architecture decisions, one file each
```

Each code repository also has a `target/` folder: build output, ignored by
git, safe to delete.

The split between `core` and `desktop` is the most important idea of the
project:

- **`core` is the brain.** It knows what a page is and how editing works. It
  has no window, no GPU, no mouse. It can be tested on its own, and the future
  mobile apps will reuse it unchanged.
- **`desktop` is the shell.** It turns keyboard and mouse events into calls to
  the core, and draws the result.
