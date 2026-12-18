# ADR 0007: Saving pages automatically to the encrypted database, and its keys

- **Status**: accepted (2026-11-17)
- **Revised by**: [ADR 0009](0009-no-migrations-before-first-release.md) (no migrations before the first release), [ADR 0017](0017-page-icons-and-covers.md) (images and files in the database's `assets` table, not in `media/`), [ADR 0022](0022-tidying-up-when-the-app-quits.md) (tidying up when quitting), [ADR 0025](0025-whiteboard-skeleton.md) (whiteboards saved whole in their own format; tiles come with strokes), [ADR 0026](0026-crash-safety.md) (crash safety), [ADR 0032](0032-never-lose-anything.md) (backups), [ADR 0037](0037-data-migrations-from-the-first-release.md) (older versions converted once, when the workspace opens), [ADR 0065](0065-first-launch-onboarding.md) (a new workspace is written only once its phrase is confirmed), [ADR 0068](0068-strokes-on-a-whiteboard.md) (every tile is read when a whiteboard opens).
- **Deciders**: Alexandre, Claude
- **Implementation**: steps 1 to 4 done on 2026-11-17 (format, database,
  autosave, encryption); "Show in Finder", Touch ID and passkeys to come. Builds on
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

### Encryption: one key, opened several ways

Decided with Alexandre on 2026-11-17, revised the same day after his tests
(a deleted keys file made the workspace unrecoverable; a deleted database
was silently recreated).

- **One workspace key**, 256 bits, never changed. SQLCipher uses it to
  encrypt the database file page by page, when SQLite writes it to disk,
  and to decrypt it when reading. The app works with plain pages in memory;
  nothing readable ever reaches the file.
- **The key is computed from the recovery phrase**: Argon2id (64 MiB,
  3 passes, a fixed salt) over the phrase's 256 random bits. The same phrase
  always gives the same key, so **the phrase alone always opens the
  workspace**, even when every other file next to the database is lost.
  These settings never change; a stronger one would come as a new
  derivation version.
- The key can be opened several ways:

| Lock | Opened with | Used for | When |
|---|---|---|---|
| This computer | **Touch ID or the Mac's password** (Keychain item protected by user presence); Secret Service on Linux, Windows Hello on Windows. The keychain keeps a copy of the key | Every day: open the app, Touch ID, done | Step 4 (Touch ID once the app is signed) |
| Recovery phrase | **24 words** (BIP-39), shown once when the workspace is created | Another computer, a reinstalled Mac, a lost keys file, opening a backup. The user keeps it in one or several password managers (Apple Passwords, Bitwarden, 1Password…) or on paper | Step 4 |
| Passkeys (optional) | A passkey with the **PRF extension**, which derives a secret without the key ever leaving the password manager. Each passkey gets an "envelope" (the key encrypted with its secret, XChaCha20-Poly1305) in the keys file | Unlocking without typing the phrase | Later: needs a domain of ours, a signed app, and support in each manager |

- **The keys file** (`keys`, next to the database) never holds the key. It
  holds the workspace id and a **key check**: a 16-byte one-way fingerprint
  of the key (Argon2id), so a wrong phrase is recognized at once, even when
  the database is missing. If it is lost, the phrase writes it again.
- **The workspace id is also stored inside the encrypted database** (`meta`
  table), so the app recognizes a database that belongs to another
  workspace, and can write the keys file again from the database alone.
- **Touch ID needs a signed app** (Apple developer account). Until then,
  during development, the computer lock is a plain Keychain item.
- **Losing the phrase and the computer's copy (and later the passkeys)
  means losing the data**: nobody can recover it, not even us. The screen
  that shows the phrase says so clearly.

### What the app does with each state of the folder

The app never creates, replaces or deletes anything the user didn't ask
for. Each state gets its own screen:

| Folder holds | What the app does |
|---|---|
| Nothing (or a database saved before encryption) | Creates the workspace (or encrypts the old database in place), shows the phrase once |
| Keys file + database, key in the keychain | Opens directly |
| Keys file + database, no key here | "Enter your recovery phrase" (another computer) |
| Database without keys file | "This workspace's keys file is missing": the phrase opens it, and the keys file is written again |
| Keys file without database | "The pages of this workspace are missing": nothing changed. Show the folder in Finder, Quit, or start over with an empty workspace (asks to confirm; **keeps the same phrase**) |
| A database of another workspace | "This folder holds another workspace's pages": Show the folder in Finder, Quit. Nothing changed |
| Workspace open in another copy of the app | "Atelier is already open" |

### Backups and moving a workspace

- A workspace is **a plain folder** that can be copied, moved or backed up
  by hand, outside the app:

```
<app data>/workspaces/<workspace-id>/
├── workspace.db       # SQLCipher: every page, encrypted
├── workspace.db-wal   # only while the app is open, or after a crash (latest changes)
├── workspace.db-shm   # the log's index, same lifetime
├── keys               # workspace id and key check (never the key)
└── workspace.lock     # always there; locked while an app has the workspace open
```

  (Images and files ended up inside `workspace.db`, ADR 0017. What stays
  after quitting, and why the lock file is never deleted:
  [ADR 0026](0026-crash-safety.md).)

  On macOS `<app data>` is `~/Library/Application Support/Atelier`. Time
  Machine backs it up. Copy it with the app closed (everything is then in
  `workspace.db`).
- **Opening a copied workspace** on another computer: the app asks for the
  recovery phrase (or a passkey), then adds a lock for this computer.
- **"Show in Finder"** (menu): opens the workspace folder, which is hidden
  in `~/Library` by default.
- **"Export a backup"**: one file, encrypted with the workspace key, that
  any computer can open with the phrase. Done as automatic backups, with
  Markdown and HTML exports: [ADR 0032](0032-never-lose-anything.md).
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
   layout 2 adds `page_properties_values` (ADR 0008);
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
4. SQLCipher, the workspace key and the recovery phrase: this computer
   (Keychain, with Touch ID once the app is signed) and the phrase, with the
   screen that shows it; opening a copied workspace with the phrase; a
   screen for every state of the folder. Tests: the file on disk holds no
   readable text; a copy opens with the phrase and not without it. ✅ Done,
   except "Show in Finder" in the editor's menu (next) and Touch ID (needs
   a signed app). As built:
   - core `crypto` module: `WorkspaceKey` (32 bytes, wiped from memory when
     dropped, never printed), `RecoveryPhrase` (24 BIP-39 words; typing is
     lenient: case, commas, numbered lists; `workspace_key()` derives the
     key), `KeysFile` (magic `ATELIER-KEYS`, a version, the workspace id
     and the key check), `KeyVault` (`SystemKeyVault` for the keychain,
     `MemoryKeyVault` and `InsecureFileKeyVault` for tests);
   - a test pins the key of a known phrase: if the derivation ever changed,
     every workspace would become unreadable;
   - core `storage::folder::open_workspace_folder` returns one of
     `Unlocked`, `Created` (with the phrase to show), `Locked` (the phrase
     is needed: `LockedFolder::unlock`, which writes a missing keys file
     again) or `DatabaseMissing` (`MissingDatabase::start_over`, same key
     and id); another workspace's database is `StoreError::WrongDatabase`.
     A keychain that refuses stops the creation of a workspace, but never
     blocks opening one with its phrase;
   - the app shows the phrase once (Copy, "I have stored it somewhere
     safe", Continue), asks for it when needed (type or paste), and shows
     the screens of the table above;
   - `--insecure-dev-keys` keeps keys in a plain file of the workspace
     folder, **for scripts and automated tests only**: development builds
     are not signed, so the keychain asks for the Mac's password after
     every rebuild.

Later: passkeys (PRF), "Export a backup", other export formats.

## New dependencies

| Crate | Purpose | License |
|---|---|---|
| `serde` (derive) | Serialization framework | MIT / Apache-2.0 |
| `postcard` | Compact binary format | MIT / Apache-2.0 |
| `rusqlite` (bundled SQLCipher) | SQLite with encryption, compiled into the app | MIT; SQLCipher BSD; crypto from Apple or OpenSSL (Apache-2.0) |
| `keyring` (or `security-framework` for Touch ID) | OS keychain | MIT / Apache-2.0 |
| `argon2` (RustCrypto) | Deriving the key from the phrase, the key check | MIT / Apache-2.0 |
| `chacha20poly1305` (RustCrypto, later) | Passkey envelopes; not used until passkeys | MIT / Apache-2.0 |
| `zeroize`, `getrandom` | Wiping keys from memory, random bytes from the OS | MIT / Apache-2.0 |
| `bip39` | The 24-word recovery phrase | MIT / CC0 |
| `tempfile` (tests only) | Temporary databases in tests | MIT / Apache-2.0 |

Each dependency is approved again, with its exact version, when its step
starts.
