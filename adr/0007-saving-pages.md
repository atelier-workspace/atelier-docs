# ADR 0007: Saving pages automatically to the encrypted database, and its keys

- **Status**: accepted (2026-11-17)
- **Deciders**: Alexandre, Claude
- **Implementation**: steps 1 (format), 2 (database) and 3 (the app
  opens and saves its workspace) done on 2026-11-17; step 4 to come. Builds on
  [ADR 0003](0003-encrypted-local-database.md) (one SQLCipher database per
  workspace).

## Context

Pages live in memory until the app quits: Atelier can't be used for real
notes yet. ADR 0003 decided where data goes (one encrypted SQLite database
per workspace). This ADR decides how pages are written to it (their format,
when they are saved), how the encryption key is protected, and how a user
backs up, moves and restores a workspace without losing access to it.

## Decisions

### Format: serde + postcard, versioned

- Every saved type derives `Serialize` and `Deserialize` (serde):
  `BlockId`, `DocumentId`, `BlockKind`, `Block`, `Page`.
- A page's content is encoded with **postcard** (compact binary), preceded
  by a **format version**. When the block tree (ADR 0004, section 4) or the
  sync engine (CRDT) change the shape of a page, the app reads the old
  version and converts it.
- Rejected: JSON, readable but about twice as big; readability doesn't
  help once the file is encrypted.

### When pages are saved: 1 second after the last keystroke

- The workspace remembers which pages changed. The app asks it to save
  them **1 second after the last change**, when switching pages, and when
  quitting.
- Each save is one SQLite transaction: everything is written, or nothing.
- A crash loses at most the last second of typing.
- Rejected: saving on every keystroke. On a page of 50,000 blocks,
  rewriting the page for each letter would cost too much for no visible
  benefit.

### Encryption: one key, several locks (envelope encryption)

The design of Bitwarden, 1Password or disk encryption, decided with
Alexandre on 2026-11-17.

- **One workspace key**, 256 random bits, created with the workspace and
  never changed. SQLCipher uses it to encrypt the database file page by
  page, when SQLite writes it to disk, and to decrypt it when reading. The
  app works with plain pages in memory; nothing readable ever reaches the
  file.
- **The key is stored several times, each copy in its own "envelope"**,
  each envelope opened a different way:

| Lock | Opened with | Used for | When |
|---|---|---|---|
| This computer | **Touch ID or the Mac's password** (Keychain item protected by user presence); Secret Service on Linux, Windows Hello on Windows | Every day: open the app, Touch ID, done | Step 4 |
| Recovery phrase | **24 words** (BIP-39), shown once when the workspace is created, hardened with Argon2id | Another computer, a reinstalled Mac, opening a backup. The user keeps it in one or several password managers (Apple Passwords, Bitwarden, 1Password…) or on paper | Step 4 |
| Passkeys (optional) | A passkey with the **PRF extension**, which derives a secret without the key ever leaving the password manager. One envelope per passkey, so several managers can each open the workspace | Unlocking without typing the phrase | Later: needs a domain of ours, a signed app, and support in each manager (Apple Passwords and hardware keys today) |

- Envelopes are encrypted with **XChaCha20-Poly1305** and stored in a small
  file next to the database (`keys`): useless without their secret.
- **Adding or removing a lock** (a new passkey, a new password manager)
  only adds or removes an envelope: the database is never re-encrypted.
- **Touch ID needs a signed app** (Apple developer account). Until then,
  during development, the computer lock is a plain Keychain item.
- **Losing every lock (the computer, the phrase and the passkeys) means
  losing the data**: nobody can recover it, not even us. The screen that
  shows the phrase says so clearly.

### Backups and moving a workspace

- A workspace is **a plain folder** that can be copied, moved or backed up
  by hand, outside the app:

```
<app data>/workspaces/<workspace-id>/
├── workspace.db       # SQLCipher: every page, encrypted
├── workspace.db-wal   # only while the app is open (latest changes)
├── keys               # the envelopes of the workspace key
└── media/             # encrypted images and files (later)
```

  On macOS `<app data>` is `~/Library/Application Support/Atelier`. Time
  Machine backs it up. Copy it with the app closed (everything is then in
  `workspace.db`).
- **Opening a copied workspace** on another computer: the app asks for the
  recovery phrase (or a passkey), then adds a lock for this computer.
- **"Show in Finder"** (menu): opens the workspace folder, which is hidden
  in `~/Library` by default.
- **"Export a backup"** (later): one file, encrypted with the workspace
  key, that any computer can open with the phrase. Other exports (Markdown
  with images, HTML, PDF, JSON) come later, as their own feature.
- Not in a cloud folder (iCloud Drive, Dropbox) while the app uses it:
  they can copy a half-written database. Sync (phase 4) is made for that.
- **Choosing where the workspace lives** (like an Obsidian vault): to
  discuss later.

### First launch

- No workspace on disk: the app creates one, with the welcome pages, and
  saves it.
- Next launches: the app opens that workspace (its index is read for the
  sidebar, page contents are loaded when opened).
- `--stress` and `--bench` keep their generated workspaces in memory only,
  so they never mix with real notes.

### One app per workspace (decided 2026-11-17)

Two running copies of the app on the same workspace would each hold their
own pages in memory: the last one to save would silently overwrite the
other's changes. SQLite keeps the file safe, not the changes.

- **One instance per workspace, enforced by a lock.** When it opens a
  workspace, the app takes an exclusive lock on a small file of its folder
  (`workspace.lock`, with `std::fs::File::try_lock`: no new dependency). A
  second instance finds the lock and says "This workspace is already open
  in another window" instead of opening it. The OS releases the lock when
  the app quits or crashes: no stale lock to clean up.
- On macOS, launching the app again from the Dock or the Finder already
  brings the running one forward; the lock covers the other cases
  (`cargo run` twice, Linux, Windows, two copies of the app).
- **The normal way to see several pages is tabs** (and later several
  windows), all inside one instance sharing the same workspace in memory:
  always up to date, nothing to synchronize.
- **Several devices** (a Mac and an iPhone) are the job of sync (phase 4),
  which merges changes (CRDT). It could also let two instances share a
  workspace, but nothing needs that.

### Other documents: whiteboards and databases

The database is ready for other kinds of documents:

- The index (`pages` table) has a `kind` column (`"page"` today,
  `"whiteboard"` and `"database"` later), and every document shares the same
  kind of id (`DocumentId`, ADR 0004): a whiteboard is listed, nested,
  ordered, deleted and undone like a page.
- Content is stored as **bytes** (a `BLOB`), in a versioned format per kind
  of document. Text in plain columns is only for the index (titles, for the
  sidebar and sorting) and, later, the search index.
- **A page is saved whole**: it is rewritten at each save. That is fine for
  pages, not for a whiteboard of 20,000 strokes. **A whiteboard is saved in
  tiles** (squares of the canvas): one row per tile (`whiteboard_tiles`:
  whiteboard id, tile coordinates, the strokes of the tile as versioned
  bytes). Adding a stroke rewrites only its tile, and the app loads only the
  tiles on screen, like the editor draws only visible blocks.
- Images and files on a whiteboard (or in a page) go to the encrypted
  `media/` folder (ADR 0003), not into the database.
- A database's rows are pages (phase 2): they reuse `pages` and
  `page_content`, with their properties stored alongside, to design with
  the database feature.

## Steps

1. serde derives and the versioned page format (postcard), with a property
   test: any page saved then read back is identical.
2. `SqlitePageStore` behind the `PageStore` trait; tables `pages` (index:
   id, kind, parent, position, title, icon) and `page_content` (blocks);
   `Workspace::open`. ✅ Done. As built:
   - the layout version is SQLite's own `user_version` instead of a `meta`
     table (one number, read before anything else);
   - the `PageStore` trait reads the index, reads a page, and saves a batch
     of changes in **one transaction**; every call can fail and says why
     (`StoreError`): a damaged file is reported, never half opened;
   - the workspace tracks unsaved documents and never releases one from
     memory before it is saved (`Workspace::save_changes`);
   - the database uses SQLite's write-ahead log (`journal_mode = WAL`,
     `synchronous = NORMAL`): a crash never damages the file;
   - SQLCipher 4.19 is compiled in and uses Apple's CommonCrypto on macOS
     (checked: without the key the file shows no text and no SQLite header,
     a wrong key is refused). The key itself comes with step 4.
3. The app opens the workspace from its folder (creating it with the
   welcome pages on first launch), takes the workspace lock (one instance
   per workspace), and saves automatically: 1 s after the last change, on
   page switch, on quit. ✅ Done. As built:
   - the workspace lives in `<app data>/workspaces/<id>/` (macOS:
     `~/Library/Application Support/Atelier`, Linux: `$XDG_DATA_HOME/atelier`
     or `~/.local/share/atelier`, Windows: `%APPDATA%\Atelier`);
     `--workspace <folder>` opens another folder, to try things without
     touching one's notes;
   - the lock is `SqlitePageStore::open_folder`: a second app opening the
     same folder gets `StoreError::AlreadyOpen` and shows a small window
     ("Atelier is already open") with a Quit button;
   - the app compares the workspace's `revision()` at every frame and
     restarts its timer when it changed, so every change is caught whatever
     the action; typing without a pause still saves **at least every 5
     seconds**, so a long burst of typing is never at risk;
   - saving or loading errors are printed in the terminal for now; a
     message in the window comes with the app's notifications.
4. SQLCipher, the workspace key and its envelopes: this computer (Keychain,
   with Touch ID once the app is signed) and the recovery phrase, with the
   screen that shows it; opening a copied workspace with the phrase; "Show
   in Finder". Tests: the file on disk holds no readable text; a copy opens
   with the phrase and not without it.

Later: passkeys (PRF), "Export a backup", other export formats.

## New dependencies

| Crate | Purpose | License |
|---|---|---|
| `serde` (derive) | Serialization framework | MIT / Apache-2.0 |
| `postcard` | Compact binary format | MIT / Apache-2.0 |
| `rusqlite` (bundled SQLCipher) | SQLite with encryption, compiled into the app | MIT; SQLCipher BSD; crypto from Apple or OpenSSL (Apache-2.0) |
| `keyring` (or `security-framework` for Touch ID) | OS keychain | MIT / Apache-2.0 |
| `argon2`, `chacha20poly1305` (RustCrypto) | Hardening the phrase, encrypting the envelopes | MIT / Apache-2.0 |
| `bip39` | The 24-word recovery phrase | MIT / CC0 |
| `tempfile` (tests only) | Temporary databases in tests | MIT / Apache-2.0 |

Each dependency is approved again, with its exact version, when its step
starts.
