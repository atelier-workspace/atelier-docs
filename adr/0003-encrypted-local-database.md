# ADR 0003: One encrypted local database per workspace

- **Status**: accepted
- **Revised by**: [ADR 0017](0017-page-icons-and-covers.md) (images and files are kept in the database's `assets` table, not in a `media/` folder), [ADR 0027](0027-searching-content.md) (the FTS5 search index, built as planned here), [ADR 0032](0032-never-lose-anything.md) (backups).
- **Date**: 2026-10-25

## Context

A user may have thousands of pages. We need to:

- list them instantly (sidebar, tags, dates) without loading their content;
- open one page fast, loading only what it contains;
- search all of them;
- keep everything encrypted at rest (a stolen laptop or a copied file reveals
  nothing);
- survive crashes without losing a keystroke;
- feed the sync engine, which exchanges encrypted packets (see
  [architecture/sync.md](../architecture/sync.md)).

## Options

### A. One file per page on disk (like Obsidian)

- ✅ Simple to understand, easy to back up.
- ❌ Listing thousands of pages means opening thousands of files.
- ❌ Encrypting each file still reveals the structure (number of pages, sizes,
  dates).
- ❌ No transactions: a crash in the middle of a multi-page change leaves the
  data half-updated.

### B. Plain SQLite, with each value encrypted by the app

- ✅ One file, transactions, fast.
- ❌ Encrypted columns can't be queried: sorting by date or filtering by tag
  would require decrypting every row first.
- ❌ Easy to forget to encrypt one field.

### C. One SQLite database per workspace, entirely encrypted (SQLCipher)

- ✅ The whole file is encrypted, page by page, by SQLCipher (an open source
  extension of SQLite). Without the key it is unreadable; with the key the
  app queries it normally, including sorting and filtering.
- ✅ Transactions: every change is either fully saved or not at all.
- ✅ Full-text search can live in the same file (SQLite FTS5), encrypted too.
- ⚠️ Adds a native dependency (SQLCipher, with its crypto library), compiled
  into the app.

## Decision

**Option C.** For each workspace, one SQLCipher database file:

```
<app data>/workspaces/<workspace-id>/
├── workspace.db        # SQLCipher: everything below, encrypted
└── media/<hash>.bin    # images, videos, audio: encrypted files, named by content hash
```

Inside `workspace.db`, two levels of information:

| Table (draft) | Content | When it's read |
|---|---|---|
| `pages` | Metadata: id, parent, title, emoji, cover, tags, author, created/modified dates | Always: sidebar, tags, sorting, breadcrumbs |
| `page_content` | The page's CRDT document (its blocks) | Only when the page is opened |
| `page_changes` | The page's change log (per device), source of history and sync | History view, sync |
| `search` | FTS5 full-text index | Cmd+K search |

- **Key**: derived from the recovery phrase, stored in the OS keychain (macOS
  Keychain, Linux Secret Service). The database is unlocked when the app
  starts.
- **Memory**: only the metadata of all pages (a few hundred bytes each, so a
  few MB for 10,000 pages) and the content of open pages are in memory.
- **Media** stay outside the database, so a 200 MB video doesn't slow down
  queries. They are encrypted separately and named by the hash of their
  content, so the same image added twice is stored once.

## Consequences

- The core gets a `storage` module in charge of this database; the app never
  touches it directly (it goes through the core's API).
- Sync packets are encrypted separately (with the workspace key) before
  leaving the device: the database encryption only protects data at rest.
- A full backup of a workspace is a copy of its folder.
- We need to check that SQLCipher builds cleanly on macOS, Linux and Windows
  (to test during phase 0), and measure its cost on the performance budget.
- Exact table schemas will be designed together when we build the storage
  module; this ADR only fixes the approach.
