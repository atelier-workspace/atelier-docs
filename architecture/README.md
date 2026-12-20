# Architecture

> [Home](../README.md)

How Atelier is built. A **shared Rust core** holds all the logic and the
data; the interfaces (the desktop app now, mobile apps later) are only
clients of that core. Decisions are recorded in the [ADRs](../adr/README.md),
words in the [glossary](../glossary.md).

```mermaid
flowchart TB
    subgraph UI["Interfaces"]
        D["Desktop: atelier-desktop<br/>GPUI · macOS, Linux"]
        M["Mobile (v2): Swift / Kotlin<br/>through UniFFI"]
    end

    subgraph CORE["Rust core: atelier-core"]
        WS["Workspace<br/>index · loaded documents · undo"]
        DOC["Documents<br/>pages · databases · whiteboards"]
        SRCH["Search (FTS5)"]
        IO["Export · import · backups"]
        STO["Storage<br/>SQLCipher database"]
        CRY["Crypto<br/>recovery phrase · keychain"]
        SYN["Sync<br/>CRDT · transports"]
        AI["Sandboxed AI"]
    end

    D --> WS
    M -.-> WS
    WS --> DOC
    WS --> SRCH
    WS --> IO
    WS --> STO
    STO --> CRY
    SYN -.-> STO
    AI -.-> DOC

    classDef later stroke-dasharray: 5 5
    class M,SYN,AI later
```

Dashed: not built yet (sync in the [v1](../roadmap/v1.md), the iPad in the
[v2](../roadmap/v2.md), AI not scheduled).

**Golden rule:** the UI never touches storage or the network directly.
Everything goes through the core's API; the app's own network needs
(updates, images from a web address) go through its network module
([ADR 0038](../adr/0038-updating-the-app.md)), never from a view. That's what makes mobile apps and
testing possible.

## Pages of this section

How it works today:

- [How the core works](core.md): `Workspace`, the index, loaded documents,
  the store, undo, the `links` module, search
- [Desktop interface](desktop-interface.md): the `Editor`, from a key to
  the disk, the sidebar, the whiteboard view, the command registry, the
  performance budget
- [Versions, migrations and updates](versions-and-updates.md): which
  versions are read, how a workspace is upgraded, how the app updates
  itself
- [Saving, backups and crashes](saving-and-crashes.md): the life of a
  save, quitting, backups, what a crash leaves
- [Data model](data-model.md): documents, blocks, databases, whiteboards
- [Storage and encryption](storage-and-encryption.md): the workspace
  folder, its tables, its keys
- [Code layout](code-layout.md): every module of both repositories
- [The iPad's core and the desktop](ipad-and-desktop.md): what the iPad work
  changed in the core, and what the desktop must change to follow
- [Performance](performance.md): every measurement and what it changed

Later:

- [Sync](sync.md) (phase 4)
- [Per-page sandboxed AI](sandboxed-ai.md) (v2)
- [Open questions](open-questions.md)
