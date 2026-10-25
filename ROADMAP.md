# Atelier — Roadmap

> Atelier was called "Brain2" until 2026-10-25.

> A living document: we update it together as the project moves forward.
> Last update: October 18, 2026 (phase 0 started).
> Detailed technical design: see [ARCHITECTURE.md](ARCHITECTURE.md).

---

## 1. Vision

A pages-and-databases tool **like Notion**, with **Craft's polish**, that
**belongs to its users**:

- **100% open source.**
- **Native**: no Electron, no webview. Instant startup, low memory use.
- **Local-first**: the app is complete without an account or a server. Sync is
  optional.
- **Encrypted**: everything is encrypted on the device, including during sync.
- **For individuals**, not companies. Sharing stays occasional (one or two
  read-only pages).
- **Optional, sandboxed AI (v2)**: plug in the model you want, and it only
  sees the page you are working on. Not an essential: it comes after the
  first public release.
- **Ships in English first**; French and other translations come later.

### Platforms

1. macOS
2. Linux (Wayland, GNOME, Arch…)
3. Windows
4. iOS / Android companion (v2)

### Design principles (between Notion and Craft)

- **Notion's density and structure**: lots of information on screen, serious
  tables, a sober hierarchy.
- **Craft's typography and materials**: beautiful fonts, generous spacing in
  text, great media rendering.
- **Purely functional animations**: they explain a change, last under about
  150 ms, no bounce, no decoration. Nothing "fluffy".
- **Keyboard first**: every button shows its shortcut on hover.
- **Performance is part of design**: a sluggish interaction is a UI bug.

---

## 2. Features

### Essentials (MVP)

1. Nested pages
2. Page databases: table, grid and cards views first, then more views over time
3. Essential blocks: basic blocks, media, database
4. Notion-style block functions: `/` and `@` commands, drag & drop,
   "Turn into…" menu
5. Reminders (Notion-style date mentions, `@Today`)
6. Keyboard shortcuts, shown when hovering each button
7. Omni search (local full-text search)
8. Markdown and HTML export
9. Encryption of every page stored locally
10. Backlinks

### Big pluses

1. Serverless, end-to-end encrypted (E2EE) sync between devices, with local
   indexing (see §4)
2. Page history (can be turned on or off)
3. Dark mode
4. Spellcheck
5. Multiple tabs
6. Page tags
7. Import from Notion
8. Read-only page sharing (first as a static HTML export)
9. Sync with an external calendar
10. Handwriting block for Apple Pencil (like Craft), extended to graphics
    tablets and touch screens with a stylus

### v2

1. Whiteboard as a page type, with links to regular pages (a Freeform)
2. Mobile companion app (iOS / Android)
3. Plugins: custom connections to other services, modeled on GNOME extensions
4. Web clipper
5. Zen Browser extension to bring the tool into the browser (like Arc's Easels)
6. **Connection to AI models, sandboxed per page** (moved to v2 on
   2026-10-25, see §5)

---

## 3. Landscape

Information as of mid-2026, to be re-checked from time to time.

| App | License | Desktop tech | Perf / weight | Local-first / self-host | E2EE | Databases | Whiteboard / stylus | Audience | UI polish |
|---|---|---|---|---|---|---|---|---|---|
| **Notion** | ❌ Proprietary | Electron | ⚠️ Heavy | ❌ Cloud only | ❌ | ✅✅ The reference | ❌ | Teams + individuals | ✅✅ |
| **Craft** | ❌ Proprietary | ✅ Native Apple | ✅✅ | ❌ Cloud | ⚠️ Partial | ⚠️ Collections, too limited | ✅ Whiteboards, Pencil | Individuals | ✅✅ (a bit too "fluffy") |
| **Anytype** | ⚠️ Source available | Electron (native mobile) | ⚠️ OK | ✅ Local-first, self-host any-sync (heavy) | ✅ | ✅ Sets / collections | ❌ | Individuals + communities | ✅ Pretty but complex |
| **AppFlowy** | ✅ AGPL | Flutter + Rust | ✅ OK | ✅ Self-host | ❌ | ✅ Grid, board, calendar | ❌ | Companies ("business first") | ⚠️ Average |
| **AFFiNE** | ✅ MIT (community) | Electron | ⚠️ Average | ✅ Local-first, self-host | ❌ | ⚠️ Basic | ✅ Edgeless | Teams + individuals | ✅ |
| **SiYuan** | ✅ AGPL | Electron + Go | ✅ Good | ✅ Local, S3/WebDAV sync | ✅ | ✅ Attribute view | ❌ | Power users / devs | ⚠️ Busy |
| **Logseq** | ✅ AGPL | Electron | ❌ Slow on big graphs | ✅ Local files | ✅ (paid sync) | ⚠️ DB version in progress | ⚠️ Uncertain | Outliner / PKM | ⚠️ Rough |
| **Obsidian** | ❌ Proprietary (free) | Electron | ✅ Good | ✅ Local Markdown | ✅ (paid sync) | ⚠️ Bases | ✅ Canvas | Individuals, PKM | ✅ |
| **Trilium (TriliumNext)** | ✅ AGPL | Electron | ✅ Good | ✅ Self-host | ⚠️ Protected notes | ⚠️ Collections | ✅ Excalidraw | Power users | ⚠️ Dated |
| **Joplin / Notesnook** | ✅ AGPL / GPL | Electron | ✅ Good | ✅ Self-hosted sync | ✅ | ❌ | ❌ | Private notes | ⚠️ Functional |
| **Capacities / Heptabase** | ❌ Proprietary | Web / Electron | ⚠️ Average | ❌ Cloud | ❌ | ⚠️ Typed objects | ✅ Canvas (Heptabase) | Individuals, PKM | ✅ |
| **Rnote** *(tech reference)* | ✅ GPL | ✅ GTK4 + Rust | ✅✅ | ✅ Files | — | ❌ | ✅ Stylus on Linux | Handwritten notes | ✅ |
| **➜ Atelier** | ✅ 100% free | ✅ Native, Rust core | ✅✅ Priority #1 | ✅ Local-first, P2P or self-host | ✅ | ✅ Table, grid, cards, then more | 🔜 Big plus / v2 | **Individuals** | ✅✅ Priority #1 |

**What sets us apart:** the only one combining *free + native + encrypted
local-first + Notion-style databases + Craft-level polish*, with per-page
sandboxed AI coming in v2. The bet is on execution (performance and polish), not on the number of
features.

---

## 4. Sync

### Principle

- **The app is complete without any sync.**
- **Everything is encrypted on the device.** Transports only move encrypted,
  opaque packets.
- **Each device only writes to its own log** of changes (CRDT). No file
  conflicts; merging happens inside the app.
- **Regular snapshots** compact the log.
- **Transports are interchangeable adapters, and can be combined.** Receiving
  the same packet twice is harmless.
- **A new device joins by pairing**: a QR code from a device already set up,
  or the recovery phrase.

### Planned transports

| # | Transport | For whom | Limits |
|---|---|---|---|
| 1 | **Cloud folder** (iCloud Drive, Google Drive, Dropbox, OneDrive, Syncthing) | Everyone | No iCloud on Linux. On mobile, go through the APIs (CloudKit, Drive). |
| 2 | **S3 / WebDAV storage** (B2, R2, Scaleway, Nextcloud, NAS) | Tech-savvy users | Manual setup (access keys). |
| 3 | **Home mailbox**: a single binary on a Raspberry Pi, NAS or VPS | Self-hosters | Has to be installed. Remote access by exposing it or through Tailscale. |
| 4 | **Peer-to-peer on the local network** (mDNS discovery) | Everyone, automatic | Devices must be on at the same time. iOS limits background work. |
| 5 | **⭐ Peer-to-peer over the Internet** (iroh: direct connection through home routers, encrypted relay as a last resort, self-hostable relay) | Everyone | Devices must be on at the same time. Relies on a public or personal relay. |
| (6) | Manual exchange: an encrypted file via AirDrop or USB stick | Backup, migration | Manual. |
| (7) | Mailbox hosted by the project, **optional and paid** (like Obsidian Sync) | Funding the project | To decide later. The architecture allows it for free. |

**Build order:** local only → cloud folder → S3/WebDAV → mailbox →
peer-to-peer (LAN, then Internet).

### Limits to accept and document

- **Mobile needs an always-available transport** (cloud folder, S3 or
  mailbox). Peer-to-peer alone is not enough.
- **Some metadata leaks**: the storage service sees how many files are
  written, when, and how big they are.
- **Losing every device + the recovery phrase = losing your data.** Key backup
  needs a very carefully designed flow.

---

## 5. Per-page sandboxed AI (v2)

> Moved to v2 on 2026-10-25: useful, but not an essential. The design below
> is kept for when we get there.

### Goal

Users plug in **any model they want**, quickly:

- **locally**: Ollama, llama.cpp, LM Studio, MLX;
- **with an API key**: Anthropic, OpenAI, Mistral…

And they have the **guarantee** that the model only reaches the page they are
working on, not their whole workspace.

### Principles

1. **The sandbox is enforced by the app, not requested from the model.** The
   model *never* receives data outside its scope. We don't rely on a prompt
   saying "don't look elsewhere".
2. **The default scope is the current page** (without its sub-pages). The user
   can widen it explicitly: add a page, a subtree, a database. The scope is
   always visible.
3. **The agent's tools are limited to the scope**: read the page, search
   *within the scope*, propose changes. No global search, no network, no file
   system.
4. **The agent proposes, the user decides.** Changes arrive as suggestions
   (a diff) to accept or reject.
5. **Transparency**: a clear "🔒 local" or "☁️ sent to <provider>" badge, and a
   log of what was sent to the model.
6. **API keys live in the system keychain** (macOS Keychain, Linux Secret
   Service), never in the synced workspace.
7. **(Exploratory) A sandboxed MCP server**: the app exposes an MCP server
   limited to the allowed pages. External agents (Claude Desktop, etc.) can
   then work on a page without seeing the rest.

---

## 6. Technologies to explore

| Area | Candidates | To validate |
|---|---|---|
| Core | **Rust** | — |
| Desktop UI | **GPUI** (Zed) · alternatives: GTK4 + libadwaita (Linux), SwiftUI/AppKit (Mac), Slint, Iced, Xilem | Block editor, IME, accessibility, spellcheck |
| Mobile UI (v2) | Native Swift / Kotlin on top of the core through **UniFFI** | — |
| CRDT / history | **Loro** · Automerge · Yrs | Performance on big pages, rich text, moving blocks |
| Local storage | **SQLCipher** (encrypted SQLite), decided in ADR 0003 | Builds on all 3 OSes, cost on the perf budget |
| Encryption | XChaCha20-Poly1305, Argon2id, BIP-39 phrase (RustCrypto, `age`) | Key management and rotation |
| Search | **SQLite FTS5** (in the encrypted DB) · Tantivy if needed | Speed on large workspaces |
| P2P | **iroh** (QUIC, hole punching, relays) · mDNS | Reliability behind home routers, battery use |
| Object storage | `object_store` (S3), WebDAV client | — |
| AI | OpenAI / Anthropic / Ollama-compatible HTTP clients, MCP protocol | Streaming, sandboxed tool calling |
| Spellcheck | Hunspell / nuspell, or the OS's native spellcheckers | Integration with the chosen UI |
| Stylus (big plus / v2) | Rnote as a reference, PencilKit on iPad | Shared vector format |

---

## 7. Schedule

Assumption: **solo development, part-time, deliberately slow pace.** Durations
are indicative; we'll adjust them after phase 0. Each phase ends with a usable
milestone.

```
Phase 0  Technical prototypes      ██░░░░░░░░░░░░░░░░░░  ~2-3 months
Phase 1  Local core + editor       ░░████░░░░░░░░░░░░░░  ~4-6 months
Phase 2  Databases                 ░░░░░░███░░░░░░░░░░░  ~3-4 months
Phase 3  Complete MVP (own alpha)  ░░░░░░░░░██░░░░░░░░░  ~2-3 months
Phase 4  Sync                      ░░░░░░░░░░░███░░░░░░  ~3-4 months
Phase 5  Big pluses + public beta  ░░░░░░░░░░░░░░███░░░  ~3 months
Phase 6  v2 (mobile, AI, whiteboard…) ░░░░░░░░░░░░░░░░░███  ongoing
```

### Phase 0: Technical prototypes (reduce risk)

> **In progress.** Split into repositories `atelier-core`, `atelier-desktop`
> and `atelier-docs` (ADR 0002). First GPUI block editor in `desktop/`, model
> in `core/`: basic blocks, `/` menu, Markdown shortcuts,
> "Turn into…", IME, mouse, keyboard navigation. Code and docs in English,
> working rules in `CLAUDE.md`, guide in `GUIDE.md`. Storage approach decided
> (ADR 0003). Core split into one module per object (`block/`, `page/`,
> `text`, `caret`, `ids`); new block types Heading 4, Toggle and Callout.
> Model test suite in place: unit, doc, integration and property tests
> (`proptest`), which already found and fixed two bugs.
> Still to do: multi-block selection, undo / redo, inline formatting, blinking
> cursor, virtualization, performance measurements, CRDT and storage
> prototypes, UI tests for the editor.

| Topic | Steps | Success criteria |
|---|---|---|
| UI | Mini rich-text editor in GPUI. Compare with a GTK4 prototype if in doubt. | Smooth typing, selection, IME (accents, Japanese), copy-paste, < 16 ms per frame |
| CRDT | Model a page of blocks in Loro. Benchmark with 10,000 blocks. | Correct merge between 2 devices, loading < 100 ms |
| Storage | Encrypted log + snapshots in SQLite. | Nothing readable in plain text on disk |
| Decision | Write the ADRs (architecture decisions) in `adr/`. | Stack frozen for phase 1 |

### Phase 1: Local core + block editor

| Feature | Steps |
|---|---|
| Data model | Workspace → pages (tree) → blocks. Stable ids. CRDT from day one. |
| Local encryption (E9) | Workspace key derived from the recovery phrase, stored in the keychain. Everything encrypted at rest. |
| Nested pages (E1) | Tree in the sidebar, create, move, delete with a trash. |
| Basic blocks (E3) | Text, headings, lists, to-do, quote, callout, code, divider, toggle. |
| Block functions (E4) | `/` menu, `@` mentions (pages, dates), drag & drop, "Turn into…". |
| Shortcuts (E6) | Central command registry (shortcut + label), automatic tooltips, command palette. |
| Media (E3) | Images, files, simple embeds. Encrypted storage of attachments. |
| **Milestone** | **I can write my daily notes in the app.** |

### Phase 2: Databases

| Feature | Steps |
|---|---|
| Model | A database = a page with a schema; each row = a page. |
| Properties | Text, number, select, multi-select, date, checkbox, URL, relation. Then rollups and formulas. |
| Views (E2) | Table → grid → cards. Each view has its own filters, sorts, grouping and visible columns. |
| Database block (E3) | Inline database in a page, and linked view of an existing database. |
| Performance | Virtualization: 10,000 smooth rows. |
| **Milestone** | **I replace my simple Notion databases.** |

### Phase 3: Complete MVP (own alpha)

| Feature | Steps |
|---|---|
| Omni search (E7) | Local, incremental Tantivy index, Cmd+K palette (pages, content, commands). |
| Backlinks (E10) | Link index, "Mentioned in" panel. |
| Reminders (E5) | Date mentions, system notifications, "Upcoming" view. |
| Export (E8) | Markdown (with databases as CSV) and static HTML. |
| Dark mode (B4) | Design tokens (colors, spacing, type) from phase 1, dark theme here. |
| **Milestone** | **Alpha I use every day. All "Essentials" are there.** |

### (v2) Per-page sandboxed AI

| Step | Details |
|---|---|
| Providers | Common interface. Ollama / llama.cpp locally, then Anthropic, OpenAI, Mistral APIs. Keys in the keychain. |
| Scope | `Scope` object (current page by default, explicit widening), shown in the UI. |
| Sandboxed tools | `read_page`, `search_in_scope`, `propose_edit`. Every call is checked against the scope. |
| UX | Side panel per page, suggestions as diffs, local / cloud badge, send log. |
| MCP (exploratory) | Local MCP server exposing only the allowed pages. |
| **Milestone** | **I work on a page with a local model, and it can't see anything else.** |

### Phase 4: Sync

| Step | Details |
|---|---|
| Pairing | QR code between devices + recovery phrase. |
| Folder transport | Per-device logs in a folder (iCloud, Drive, Syncthing). |
| S3 / WebDAV transport | Same format, another adapter. |
| Mailbox | Single `atelier-mailbox` binary (Raspberry Pi, Docker, VPS). |
| P2P LAN then Internet | mDNS, then iroh with a public or personal relay. |
| **Milestone** | **My Mac and my Linux PC stay in sync, encrypted, with no required third-party service.** |

### Phase 5: Big pluses + public beta

Page history (B3), tabs (B6), tags (B7), Notion import (B8), read-only sharing
through HTML export (B9), spellcheck (B5), calendar sync (B10), Windows. Then:
website, documentation, **public beta**.

### Phase 6: v2

Mobile companion, per-page sandboxed AI, handwriting block and whiteboard,
plugins, web clipper, Zen Browser extension.

---

## 8. Open decisions

- [ ] GPUI vs GTK4/SwiftUI: decided at the end of phase 0
- [ ] Loro vs Automerge: decided at the end of phase 0
- [x] Final project name → **Atelier** (2026-10-25)
- [ ] Technical prefix for our crates: "atelier" is heavily used on crates.io
      (`atelier_core`, `atelier-ws`…)
- [ ] License: AGPL (protects against closed forks) vs MPL / Apache (more permissive)
- [ ] Markdown export format: how compatible with Obsidian?
- [ ] Funding model: donations, paid hosted mailbox, nothing?
- [x] One repository or several? → **Several** (2026-10-25), like the Zen
      Browser organization: [ADR 0002](adr/0002-multiple-repositories.md).
