# Code layout

> [Home](../README.md) › [Architecture](README.md)

Several repositories, cloned side by side
([ADR 0002](../adr/0002-multiple-repositories.md)):

| Repository | Folder | Role |
|---|---|---|
| `atelier-core` | `atelier-core/` | The Rust library: all the logic, no UI |
| `atelier-desktop` | `atelier-desktop/` | GPUI app for macOS and Linux (Windows later) |
| `atelier-docs` | `atelier-docs/` | Specs, roadmap, architecture, ADRs, guide |
| *later* `atelier-mailbox` | `mailbox/` | Self-hosted sync server ("mailbox") |
| *later* `atelier-ios`, `atelier-android` | | Mobile apps, through UniFFI bindings of the core |

Inside `atelier-core`, one module (file) per object, plus modules for shared
logic, interactions, the public API, storage and sync. Current layout, with
what comes next:

```
atelier-core/src/
├── lib.rs              # entry point: declares modules, re-exports the public API
├── ids.rs              # BlockId, DocumentId, WorkspaceId, PropertyId, SelectOptionId
├── caret.rs            # Caret, a cursor position
├── markdown.rs         # blocks as Markdown, and Markdown read as blocks
├── clipboard.rs        # copied blocks as clipboard text (encode_blocks, decode_blocks)
├── text.rs             # moving through text (graphemes, words)
├── dates.rs            # CalendarDate, TimeOfDay: dates in the text, what typed text means, labels
├── block/
│   ├── mod.rs          # the Block object
│   ├── kind.rs         # block types, their labels and Markdown shortcuts
│   └── marks.rs        # text styles (bold…) as marks, and how they follow edits
├── page/
│   ├── mod.rs          # the Page object
│   ├── editing.rs      # interactions between blocks: split, merge, turn into
│   ├── tree.rs         # nested blocks: depths, toggles, Tab and Shift+Tab
│   ├── groups.rs       # selected blocks: delete, duplicate, move, indent, paste
│   ├── styles.rs       # text styles on a selection, shortcuts while typing, links, fonts
│   ├── inline_objects.rs # inline objects (a mention, an equation, a date): one character and its mark
│   ├── appearance.rs   # PageIcon (emoji or symbol), PageCover (image or pattern), CoverPattern
│   ├── mentions.rs     # page mentions (@Page): insert_mention, mentioned_pages
│   ├── equations.rs    # inline equations: insert, turn into, change, the $$ shortcut
│   ├── dates.rs        # dates in the text: insert_date, date_at, set_date
│   └── invariants.rs   # page rules and their check (validate)
├── database/           # databases (ADR 0008)
│   ├── mod.rs          # Database (property definitions), is_visible
│   ├── property.rs     # Property, PropertyType, NumberFormat, options, status groups
│   ├── value.rs        # PropertyValue, the value of one property in one page
│   ├── page_properties_values.rs  # PagePropertiesValues: a page's property values, with snapshots and edit order
│   ├── editing.rs      # properties and options (applied to the pages inside), values
│   ├── adoption.rs     # a page entering a database: matching its values
│   ├── conversion.rs   # turning a value into another type
│   ├── names.rs        # comparing names without case or accents
│   ├── input.rs        # typed text in a cell ↔ value (forgiving number reading)
│   └── invariants.rs   # DatabaseError and validate
├── workspace/
│   ├── mod.rs          # the Workspace: index of documents, loaded pages, edit_page
│   ├── databases.rs    # databases in the workspace: rows, cells, open_database, edit_database
│   ├── store.rs        # PageStore trait, StoreError, MemoryPageStore
│   ├── history.rs      # undo and redo (page snapshots, ADR 0005)
│   ├── assets.rs       # images (covers): add_image, asset, ImageKind
│   ├── moving.rs       # moving and copying a page in the tree: PagePlace, move_page, copy_page
│   ├── placing.rs      # placing a document at a spot: in a page, on a whiteboard, as a database's row
│   ├── trash.rs        # the trash: move_to_trash, restore, empty_trash (ADR 0011)
│   ├── settings.rs     # WorkspaceSettings: the workspace's settings (default reminder time)
│   └── invariants.rs   # workspace rules and their check (validate)
├── storage/
│   ├── mod.rs          # how pages are saved (ADR 0003, ADR 0007)
│   ├── format.rs       # a page (and its property values) as bytes: format version + postcard
│   ├── sqlite.rs       # SqlitePageStore: the database of a workspace
│   └── folder.rs       # a workspace on disk: lock, keys file, every state of the folder
├── crypto/             # encryption (ADR 0007)
│   ├── key.rs          # WorkspaceKey: 32 random bytes, wiped when dropped
│   ├── phrase.rs       # RecoveryPhrase: 24 words, the key is derived from it
│   ├── keys_file.rs    # KeysFile: workspace id and key check (never the key)
│   └── vault.rs        # KeyVault: the OS keychain, or memory for tests
└── test_support.rs     # helpers for unit tests

next: "Show in Finder", api.rs (commands), sync/, ffi/
```
