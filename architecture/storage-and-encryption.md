# Storage and encryption

> [Home](../README.md) › [Architecture](README.md)

One encrypted SQLite database (SQLCipher) per workspace, with page metadata,
page content, change logs and the search index; media stored next to it as
encrypted files. Full reasoning: [ADR 0003](../adr/0003-encrypted-local-database.md).

## Key hierarchy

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

## Per-device log

```
device/<device_id>/ops/<seq>.bin        # encrypted + signed operations
device/<device_id>/snapshots/<doc>.bin  # periodic snapshots
blobs/<hash>.bin                        # encrypted attachments
```

These packets are what transports exchange. Locally, the same change log is
stored in the workspace database (ADR 0003); a transport just copies packets.
