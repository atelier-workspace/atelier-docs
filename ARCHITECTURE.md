# Atelier — Architecture (v0, draft)

> A first draft to challenge during phase 0 (prototypes). Choices marked
> **[to validate]** will be settled by ADRs in [adr/](adr/).
> Roadmap: [ROADMAP.md](ROADMAP.md). Beginner-friendly tour: [GUIDE.md](GUIDE.md).

---

## 1. Overview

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

---

## 2. Code layout

Several repositories, cloned side by side
([ADR 0002](adr/0002-multiple-repositories.md)):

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
├── ids.rs              # BlockId (later PageId, WorkspaceId)
├── caret.rs            # Caret, a cursor position
├── text.rs             # moving through text (graphemes, words)
├── block/
│   ├── mod.rs          # the Block object
│   └── kind.rs         # block types, their labels and Markdown shortcuts
├── page/
│   ├── mod.rs          # the Page object
│   ├── editing.rs      # interactions between blocks: split, merge, turn into
│   └── invariants.rs   # page rules and their check (validate)
└── test_support.rs     # helpers for unit tests

next: api.rs (commands), workspace.rs, history.rs, storage/, sync/, crypto/, ffi/
```

---

## 3. Data model

```mermaid
erDiagram
    WORKSPACE ||--o{ PAGE : contains
    PAGE ||--o{ PAGE : "sub-pages"
    PAGE ||--o{ BLOCK : contains
    BLOCK ||--o| PAGE : "page block / link"
    PAGE ||--o| DATABASE : "can be"
    DATABASE ||--o{ PROPERTY : schema
    DATABASE ||--o{ VIEW : views
    DATABASE ||--o{ PAGE : "rows"
```

- **Identifiers**: UUIDv7 (time-sortable, generated offline without
  collisions).
- **One CRDT document per page.** It holds the page's blocks (an ordered
  tree) and, if the page is a database row, its property values.
- **Database = page + schema + views.** Each row is a real page, as in Notion:
  you can open it and write in it.
- **View**: type (table, grid, cards…), filters, sorts, grouping, visible
  columns. Stored in the database's document.
- **The page tree** (parent, order) lives in a separate "workspace" document.
  Moving a page only touches that document.
- **Attachments**: encrypted blobs addressed by their hash, outside the CRDT,
  synced separately.

**Why one document per page:** we only load what we display. We sync and
encrypt page by page. And the AI sandbox naturally works at the document
level.

---

## 4. Storage and encryption

One encrypted SQLite database (SQLCipher) per workspace, with page metadata,
page content, change logs and the search index; media stored next to it as
encrypted files. Full reasoning: [ADR 0003](adr/0003-encrypted-local-database.md).

### Key hierarchy

```
Recovery phrase (BIP-39, 12/24 words)
        │  Argon2id / HKDF
        ▼
Root key ── never stored in plain text, rebuilt when needed
        │
        ├── Workspace key ──► unlocks the workspace database (SQLCipher),
        │        encrypts media files and sync packets
        │        (stored in the OS keychain of each device)
        │
        └── Device key (Ed25519 signature) ──► signs the operations it sends
```

- **At rest**: the whole database file is encrypted by SQLCipher; media are
  encrypted files named by the hash of their content.
- **Search index**: SQLite FTS5 inside the same encrypted database (Tantivy
  only if FTS5 proves too slow).
- **[Later]** Per-page keys will allow selective sharing without revealing the
  rest of the workspace.

### Per-device log

```
device/<device_id>/ops/<seq>.bin        # encrypted + signed operations
device/<device_id>/snapshots/<doc>.bin  # periodic snapshots
blobs/<hash>.bin                        # encrypted attachments
```

These packets are what transports exchange. Locally, the same change log is
stored in the workspace database (ADR 0003); a transport just copies packets.

---

## 5. Sync

```rust
/// A transport moves opaque packets. It knows nothing about their content.
trait Transport {
    async fn push(&self, packets: &[Packet]) -> Result<()>;
    async fn pull(&self, since: &Cursor) -> Result<(Vec<Packet>, Cursor)>;
}
```

- **The sync engine** compares cursors ("how far I am with each device"),
  pushes missing packets, applies received ones to the CRDT, then updates the
  index.
- **Several transports can run at the same time.** Applying a packet is
  idempotent, so duplicates are harmless.
- **Mailbox** (`atelier-mailbox` repository): a single binary offering `push` and `pull`
  over HTTP or QUIC, storing to disk, holding no decryption key. It can also
  act as an iroh relay.
- **Pairing**: the new device scans a QR code, an encrypted channel is set up,
  and the workspace key + the list of transports are sent over it.

---

## 6. Per-page sandboxed AI

### The security principle

**The model has no access: it has a `Scope`.** Every piece of data sent to the
model goes through the scope, and the app checks every read. Even a
"malicious" model, or one hit by a prompt injection, cannot read beyond it,
because that data is simply never handed to it.

```mermaid
sequenceDiagram
    actor U as User
    participant P as AI panel (page X)
    participant S as Scope (page X)
    participant T as Sandboxed tools
    participant L as Model (local or API)

    U->>P: "Summarize this page"
    P->>S: initial context
    S-->>P: content of page X only
    P->>L: prompt + context + available tools
    L->>T: search_in_scope("budget")
    T->>S: page X ∈ scope? → yes
    T-->>L: results limited to page X
    L->>T: read_page(page Y)
    T->>S: page Y ∈ scope? → no
    T-->>L: refused (out of scope)
    L-->>P: answer + propose_edit (diff)
    P->>U: suggestion to accept / reject
```

### Components (core `ai` module, v2)

```rust
struct Scope {
    pages: BTreeSet<PageId>,       // current page by default
    include_subpages: bool,        // explicit widening
    databases: BTreeSet<DatabaseId>,
}

trait Provider {                   // Ollama, llama.cpp, Anthropic, OpenAI, Mistral…
    fn is_local(&self) -> bool;    // drives the 🔒 local / ☁️ cloud badge
    async fn chat(&self, req: ChatRequest) -> Result<ChatStream>;
}
```

- **Tools exposed to the model**: `read_page`, `search_in_scope`, `list_scope`,
  `propose_edit`. No network, file or global search tool.
- **`propose_edit`** changes nothing: it produces a suggestion that the user
  approves. Once accepted, it becomes a normal CRDT operation, present in the
  history.
- **Send log**: the history of every piece of content sent to the model can
  be viewed from the page.
- **API keys**: in the OS keychain, never in the synced workspace.
- **MCP server (exploratory)**: exposes the same tools, with a `Scope` chosen
  by the user when connecting.

---

## 7. Desktop interface

- **"Commands" layer**: each action (create a page, convert a block…) is a
  command registered with an id, a label, a shortcut and an icon. Menus, the
  Cmd+K palette and shortcut tooltips are all generated from this single
  registry.
- **Design tokens** from the start (colors, spacing, type, radii, animation
  durations), in light and dark variants. Today: `desktop/src/theme.rs`.
- **Performance budget**, measured continuously:

| Measure | Target |
|---|---|
| Cold start → page displayed | < 300 ms |
| Keystroke → display | < 16 ms (60 fps), ideally 8 ms (120 Hz) |
| Opening a page | < 50 ms |
| Memory at rest (average workspace) | < 150 MB |
| Cmd+K search | < 30 ms |

---

## 8. Open questions

- [ ] Does GPUI handle IME, accessibility and spellcheck correctly on Linux
      and macOS? (criterion #1 of phase 0)
- [ ] Loro: performance of rich text and of moving blocks between pages.
- [ ] Index encrypted at rest vs. rebuilt in memory.
- [ ] Sync granularity: per operation, or batched every N seconds?
- [ ] Markdown export format for databases (front-matter + CSV?).
- [ ] Sharing pages between people (beyond read-only): out of scope for now.
