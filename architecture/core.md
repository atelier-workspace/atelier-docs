# How the core works

> [Home](../README.md) › [Architecture](README.md)

`atelier-core` holds every rule and all the data; the apps only draw
(see [desktop interface](desktop-interface.md)). This page shows how its
parts fit together, as the code is on 2026-11-30. File names are in
`atelier-core/src/`; the full list is in [code layout](code-layout.md),
the words in the [glossary](../glossary.md).

## The big picture

```mermaid
flowchart TB
    APP["Desktop app<br/>(Editor)"]

    subgraph WS["Workspace (workspace/mod.rs)"]
        IDX["index: DocumentInfo of every document<br/>(title, kind, parent, children, icon,<br/>mentions, view blocks…)"]
        LOADED["loaded documents<br/>loaded_pages · loaded_whiteboards<br/>(16 most recent + the ones on screen)"]
        UNSAVED["unsaved_documents · deleted_documents<br/>unsaved_assets · revision"]
        HIST["history: UndoHistory<br/>(snapshots, 100 steps)"]
    end

    subgraph MODEL["Documents (pure data and rules)"]
        PAGE["Page (page/)<br/>blocks, editing rules"]
        DB["Database + DataSource (database/)<br/>properties, views, values"]
        WB["Whiteboard (whiteboard/)<br/>elements and strokes on a canvas"]
    end

    STORE["PageStore trait (workspace/store.rs)"]
    SQL["SqlitePageStore (storage/sqlite.rs)"]
    MEM["MemoryPageStore<br/>(tests, generated workspaces)"]
    FILE[("workspace.db<br/>SQLCipher, encrypted")]
    FOLDER["open_workspace_folder (storage/folder.rs)<br/>lock · keys file · KeyVault (crypto/)"]

    APP -->|"edit_page, edit_whiteboard,<br/>move_page, search, undo…"| WS
    APP -->|"opens"| FOLDER
    FOLDER -->|"Workspace with its store"| WS
    LOADED --- PAGE
    LOADED --- WB
    PAGE --- DB
    WS -->|"load_page, save_changes,<br/>search_content…"| STORE
    STORE --> SQL
    STORE --> MEM
    SQL --> FILE
```

- **The `Workspace` is the only door.** The app never reads the store,
  and never changes a `Page` except through `Workspace::edit_page` (or
  `edit_whiteboard`), which keeps the index, the undo history and the
  list of unsaved documents in step.
- **The index is always in memory, contents are not.** The sidebar,
  backlinks, the Bin and title search read only the index. A page's
  blocks are read from the store when the page is opened.
- **`PageStore` is a trait**, so the same workspace runs on the encrypted
  database (the app) or in memory (tests, `--bench`, `--stress`).

## Opening and loading a document

```mermaid
sequenceDiagram
    participant App as Desktop app
    participant W as Workspace
    participant S as SqlitePageStore
    participant F as storage/format.rs

    App->>W: open_page(id)
    alt already loaded
        W-->>App: &Page (marked as just used)
    else not loaded
        W->>S: load_page(id)
        S->>S: SELECT content FROM page_content
        S->>F: decode_page(bytes)
        F-->>S: Page (or OlderPrototype error, ADR 0009)
        S-->>W: Page
        W->>W: keep it in loaded_pages, release the least<br/>recently used saved page past 16
        W-->>App: &Page
    end
```

A page that is unsaved, or shown on screen (`set_pages_in_view`), is never
released. Images are read apart, off the interface thread, through an
`AssetReader` with its own read-only connection
([ADR 0021](../adr/0021-reading-images-off-the-interface-thread.md)).

## Editing and undo

Every user action is one **undo step**. The first time a step changes a
document, the workspace keeps a copy of it as it was
([ADR 0005](../adr/0005-undo-with-page-snapshots.md)).

```mermaid
sequenceDiagram
    participant App as Desktop app
    participant W as Workspace
    participant H as UndoHistory (history.rs)
    participant P as Page

    App->>W: start_undo_step(caret, EditKind::Typing)
    Note over H: Typing joins the previous step<br/>until the word ends
    App->>W: edit_page(id, closure: page.replace_text(…))
    W->>H: remember_before_change(id)<br/>(a copy of the page, once per step)
    W->>P: the closure runs the core's rule
    P-->>W: new caret
    W->>W: update the index entry (title, children,<br/>mentions, view blocks…)
    W->>W: mark_unsaved(id), revision += 1
    W-->>App: new caret
    Note over App,W: Cmd+Z: undo() puts the copies back<br/>and keeps the current ones for redo
```

The `revision` number is what the app watches to know that something
changed and must be saved (see [saving and crashes](saving-and-crashes.md)).

## Where documents live in the tree: the `links` module

A document's parent can be a page, a database, a whiteboard, or the top
level, and each lists its children in its own way. `workspace/links.rs`
is the one place that knows all four, so moving, copying, the Bin and
"Collapse to page" handle every kind the same way
([ADR 0025](../adr/0025-whiteboard-skeleton.md)).

```mermaid
flowchart LR
    DOC["A document<br/>(page, database or whiteboard)"]
    PAGE["Parent page"] -->|"a page block<br/>(BlockKind::Page)"| DOC
    BOARD["Parent whiteboard"] -->|"a card<br/>(ElementKind::Document)"| DOC
    DBASE["Parent database"] -->|"a row<br/>(its parent is the database)"| DOC
    TOP["Top level"] -->|"root_documents list"| DOC

    MOVE["moving.rs · placing.rs<br/>trash.rs · collapsing.rs"] -->|"take the ParentLink out,<br/>put it back elsewhere"| LINKS["links.rs"]
```

A **view block** (`BlockKind::DatabaseView`) is not a link: it shows a
database that lives elsewhere, so deleting it never touches the database
([ADR 0023](../adr/0023-data-sources-and-view-blocks.md)).

## Saving to the encrypted database

`Workspace::save_changes` gathers what changed into one `StoreChanges`,
and `SqlitePageStore` writes it **in one transaction**: everything or
nothing ([ADR 0007](../adr/0007-saving-pages.md),
[ADR 0026](../adr/0026-crash-safety.md)).

```mermaid
flowchart LR
    W["Workspace::save_changes"] --> C["StoreChanges<br/>saved pages and whiteboards,<br/>removed documents, orders,<br/>settings, name, new assets"]
    C --> T{{"one SQLite transaction"}}
    T --> P["pages<br/>(index row per document)"]
    T --> PC["page_content<br/>(postcard bytes, versioned)"]
    T --> PV["page_properties_values"]
    T --> A["assets<br/>(images, files)"]
    T --> M["meta<br/>(settings, name)"]
    T --> S["search + search_rows<br/>(FTS5 index)"]
```

Every table is inside the same SQLCipher file, encrypted with the
workspace key ([storage and encryption](storage-and-encryption.md)). If
the save fails, nothing was written and the changes stay in memory: the
next save tries again.

## Searching (omnisearch)

```mermaid
flowchart TB
    Q["Workspace::search(query, filter)"] --> T1["Titles, from the index<br/>start · inside · all words"]
    Q --> C{"query long enough?"}
    C -->|yes| U["Unsaved documents,<br/>read in memory"]
    C -->|yes| F["store.search_content(words)<br/>FTS5 table 'search'"]
    T1 --> R["Ranked results with excerpts<br/>(titles first, then content)"]
    U --> R
    F --> R
```

The FTS5 index is written in the same transaction as each save, so it is
never behind the saved data, and it is encrypted like the rest
([ADR 0027](../adr/0027-searching-content.md)). Documents in the Bin are
found only with the `bin` filter.

## Backups, export and import

- **Backups** (`storage/backup.rs`): a `BackupSource` (where the database
  is, and its key) is taken from the open workspace and sent to a
  background thread, which copies the database with `sqlcipher_export`
  into a `.partial` file, checks it, then renames it. The life of a backup
  is drawn in [saving and crashes](saving-and-crashes.md).
- **Export** (`export/`): an `ExportJob` writes chosen documents as
  Markdown (databases also as CSV) or HTML, with images and files
  decrypted, and links between documents made relative
  ([ADR 0032](../adr/0032-never-lose-anything.md)).
- **Import** (`import/`, `workspace/importing.rs`): an `ImportJob` reads
  another app's export into an `ImportedTree`, then writes it into the
  workspace step by step ([ADR 0024](../adr/0024-importing-from-notion.md)).
  Each format has its own `ImportReader` (HTML exports; folders of
  Markdown notes, [ADR 0057](../adr/0057-importing-a-folder-of-markdown-notes.md);
  workspace backups, [ADR 0059](../adr/0059-importing-a-workspace-backup.md);
  bundles of objects, [ADR 0060](../adr/0060-importing-a-bundle-of-objects.md));
  the writer alone changes the workspace.

## Opening a workspace folder

```mermaid
stateDiagram-v2
    [*] --> Lock: open_workspace_folder(folder, vault)
    Lock --> AlreadyOpen: another app holds workspace.lock
    Lock --> Keys: lock taken
    Keys --> Created: empty folder<br/>(new workspace + recovery phrase)
    Keys --> Unlocked: key found in the keychain
    Keys --> Locked: key not on this computer,<br/>keychain refused, or keys file missing
    Keys --> DatabaseMissing: keys file but no workspace.db
    Locked --> Unlocked: the user types the recovery phrase
    DatabaseMissing --> Unlocked: restore a backup
    Unlocked --> [*]
    Created --> [*]
```

The key is computed from the 24-word recovery phrase (Argon2id) and kept
in the system keychain; the `keys` file holds only the workspace id and a
check of the key ([ADR 0007](../adr/0007-saving-pages.md)).
