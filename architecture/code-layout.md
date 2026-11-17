# Code layout

> [Home](../README.md) › [Architecture](README.md)

Several repositories, cloned side by side
([ADR 0002](../adr/0002-multiple-repositories.md)):

| Repository | Folder | Role |
|---|---|---|
| `atelier-core` | `core/` | The Rust library: all the logic, no UI |
| `atelier-desktop` | `desktop/` | GPUI app for macOS, Linux, Windows |
| `atelier-docs` | `docs/` | Specs, roadmap, architecture, ADRs, guide |
| *later* `atelier-mailbox` | `mailbox/` | Self-hosted sync server ("mailbox") |
| *later* `atelier-ios`, `atelier-android` | | Mobile apps, through UniFFI bindings of the core |

Inside `atelier-core`, one module (file) per object, plus modules for shared
logic, interactions, the public API, storage and sync. Current layout, with
what comes next:

```
core/src/
├── lib.rs              # entry point: declares modules, re-exports the public API
├── ids.rs              # BlockId, DocumentId (later WorkspaceId)
├── caret.rs            # Caret, a cursor position
├── text.rs             # moving through text (graphemes, words)
├── block/
│   ├── mod.rs          # the Block object
│   └── kind.rs         # block types, their labels and Markdown shortcuts
├── page/
│   ├── mod.rs          # the Page object
│   ├── editing.rs      # interactions between blocks: split, merge, turn into
│   └── invariants.rs   # page rules and their check (validate)
├── workspace/
│   ├── mod.rs          # the Workspace: index of documents, loaded pages, edit_page
│   ├── store.rs        # PageStore trait, MemoryPageStore
│   ├── history.rs      # undo and redo (page snapshots, ADR 0005)
│   └── invariants.rs   # workspace rules and their check (validate)
├── storage/
│   ├── mod.rs          # how pages are saved (ADR 0003, ADR 0007)
│   └── format.rs       # a page as bytes: format version + postcard
└── test_support.rs     # helpers for unit tests

next: storage/ SQLCipher PageStore and key envelopes (ADR 0007), api.rs (commands), sync/, ffi/
```
