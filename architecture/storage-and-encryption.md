# Storage and encryption

> [Home](../README.md) › [Architecture](README.md)

One encrypted SQLite database (SQLCipher) per workspace: the index of
documents, their content, their images and files, the settings and the
search index, all in `workspace.db`. Full reasoning:
[ADR 0003](../adr/0003-encrypted-local-database.md) and
[ADR 0007](../adr/0007-saving-pages.md); how it is used:
[how the core works](core.md) and
[saving, backups and crashes](saving-and-crashes.md).

## The workspace folder

```
workspace.db      everything, encrypted (SQLCipher)
workspace.db-wal  the write-ahead log, while the app runs or after a crash
keys              the workspace id, a check of its key, and the key wrapped with the atelier's
workspace.lock    only one app opens the workspace at a time
```

The lock on `workspace.lock` belongs to the open file, not to the app. A
process the app starts (to convert a cover image, for example) shares
every open file for a few milliseconds while it starts, so a workspace
that was just closed can stay locked for a moment. Opening it therefore
keeps trying for up to half a second before saying the workspace is
already open elsewhere.

| Table | Holds |
|---|---|
| `pages` | The index: one row per document (kind, parent, position, title, icon, mentions…) |
| `page_content` | Each document's content, as versioned bytes |
| `page_properties_values` | The property values of each database row |
| `assets` | Images and files, whole |
| `meta` | The workspace id, settings, the workspace's name (the layout version is SQLite's `user_version`) |
| `search`, `search_rows` | The FTS5 search index |
| `page_versions` | The history of each page ([ADR 0079](../adr/0079-page-history.md)) |
| `crdt_snapshots`, `crdt_updates` | The Loro copy of each document (pages and databases since layout 19, whiteboards since 20), and of the workspace's own document under the nil id (since 21), for sync: a snapshot, then the changes of each save ([ADR 0082](../adr/0082-storing-documents-in-loro.md)). Written, not read yet |

In the app's data folder ([ADR 0110](../adr/0110-one-atelier-across-devices.md)):

```
atelier/          the keyring: a folder like the one above, without documents
workspaces/<id>/  one folder per workspace on this device
backups/<id>/     its backups, with a copy of its keys file
```

## Keys, today

```mermaid
flowchart LR
    PH["Recovery phrase<br/>24 words (BIP-39)"] -->|"Argon2id"| A["Atelier key<br/>(32 bytes)"]
    A -->|"kept in"| KC["System keychain<br/>(macOS Keychain, Secret Service)"]
    A -->|"opens"| KR[("keyring")]
    KR -->|"holds"| K["Each workspace's key<br/>(32 bytes, its own)"]
    A -->|"unwraps, from the keys file"| K
    K -->|"opens"| DB[("workspace.db<br/>SQLCipher")]
    K -->|"opens"| BK[("backups")]
    KF["keys file"] -->|"checks"| K
```

The phrase is shown when the atelier is made, and again from Settings ›
Encryption once the system recognised the person. After the keychain was
reset, the app asks for it and computes the key again. A new phrase makes a
new atelier key: the keyring is encrypted again and the workspaces' keys
wrapped again, never the pages ([sync](sync.md)).

## Keys, later (with sync)

```
Recovery phrase
        │  Argon2id / HKDF
        ▼
Root key ── never stored in plain text, rebuilt when needed
        │
        ├── Workspace key ──► the database, sync packets
        └── Device key (Ed25519 signature) ──► signs the operations it sends
```

- **At rest**: the whole database file is encrypted by SQLCipher,
  images and files included.
- **Search index**: SQLite FTS5 inside the same encrypted database, written
  in the same transaction as each save
  ([ADR 0027](../adr/0027-searching-content.md); Tantivy only if FTS5
  proves too slow).
- **Backups**: a backup is a copy of `workspace.db` made with
  `sqlcipher_export`, encrypted with the same key, so the recovery phrase
  alone opens it; kept in `<app data>/backups/<workspace id>/`
  ([ADR 0032](../adr/0032-never-lose-anything.md)). Exports (Markdown,
  CSV, HTML) are the only data that leaves encrypted storage, and the app
  says so first.
- **[Later]** Per-page keys will allow selective sharing without revealing the
  rest of the workspace.

## Per-device log (later, with sync)

```
device/<device_id>/ops/<seq>.bin        # encrypted + signed operations
device/<device_id>/snapshots/<doc>.bin  # periodic snapshots
blobs/<hash>.bin                        # encrypted attachments
```

These packets are what transports will exchange; a transport just copies
packets ([sync](sync.md)).
