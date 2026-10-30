# Architecture

> [Home](../README.md)

> A first draft, challenged during phase 0. Choices marked **[to validate]**
> are settled by [ADRs](../adr/).

A **shared Rust core** holds all the logic. The interfaces (desktop now,
mobile later) are only clients of that core.

```mermaid
flowchart TB
    subgraph UI["Interfaces"]
        D["Desktop — GPUI [to validate]<br/>macOS · Linux · Windows"]
        M["Mobile (v2) — Swift / Kotlin<br/>through UniFFI"]
    end

    subgraph CORE["Rust core (atelier-core)"]
        API["Application API<br/>(commands, queries, events)"]
        DOC["Document model<br/>pages · blocks · databases<br/>CRDT (Loro) [to validate]"]
        IDX["Local index<br/>search · backlinks · reminders"]
        AI["Sandboxed AI<br/>Scope · tools · providers"]
        CRY["Crypto<br/>keys · encryption"]
        STO["Encrypted local storage<br/>log + snapshots"]
        SYN["Sync<br/>engine + transports"]
    end

    D --> API
    M --> API
    API --> DOC
    API --> IDX
    API --> AI
    AI -->|reads limited to the scope| DOC
    DOC --> STO
    STO --> CRY
    SYN --> STO
    DOC -.events.-> IDX

    SYN --> T1["Cloud folder"]
    SYN --> T2["S3 / WebDAV"]
    SYN --> T3["Mailbox"]
    SYN --> T4["P2P (iroh)"]
```

**Golden rule:** the UI never touches storage or the network directly.
Everything goes through the core's API. That's what makes mobile apps and
testing possible.

## Pages of this section

- [Code layout](code-layout.md): repositories and core modules
- [Data model](data-model.md): workspace, pages, blocks
- [Storage and encryption](storage-and-encryption.md)
- [Sync](sync.md)
- [Per-page sandboxed AI](sandboxed-ai.md) (v2)
- [Desktop interface](desktop-interface.md): commands, design tokens, performance budget
- [Open questions](open-questions.md)
