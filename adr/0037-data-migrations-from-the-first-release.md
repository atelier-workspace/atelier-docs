# ADR 0037: Data migrations from the first release

- **Status**: accepted (2026-11-30)
- **Revised by**: [ADR 0039](0039-several-versions-of-atelier-and-one-workspace.md)
  (a short, quiet screen instead of "Upgrading your workspace…"; a
  major release reads only the previous major's last format, older ones
  through bridges; an older app may open a newer workspace read-only),
  [ADR 0092](0092-0-1-0-without-a-freeze.md) (the first golden workspace
  is made at `0.1.0`) and
  [ADR 0111](0111-releases-through-a-pull-request.md) (a patch without a new
  core needs no golden workspace).
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0009](0009-no-migrations-before-first-release.md)
  (no migrations before the first release: this ADR says how they work
  from then on) and [ADR 0007](0007-saving-pages.md) ("the app reads the
  old version and converts it": converted once, when the workspace opens).
- **Builds on**: [ADR 0026](0026-crash-safety.md) (one transaction, the
  write-ahead log), [ADR 0032](0032-never-lose-anything.md) (backups),
  [ADR 0036](0036-release-cycle-open-window-and-freeze.md) (the release
  cycle).
- **Implementation**: a skeleton in `atelier-core` before the freeze of
  `release/v0.1`; the first golden workspace at `v0.1.0-rc.1`; the first
  real step with the first format change after the release.
  - 2026-12-02: `storage/migrations/` (`MigrationStep`, `STEPS`, empty,
    `upgrade` in one transaction with every document read back,
    `written_by_version`, `FIRST_RELEASED_SCHEMA_VERSION`), tested with
    test-only steps; the layout version is now read before any pragma, so
    a refused newer database is left byte for byte (it was not: its
    first page was rewritten).
  - 2026-12-02: `BackupKind::BeforeUpgrade { from_layout }` (never
    pruned, "· before upgrade" in Settings › Backups); `inspect_backup`
    accepts every layout from `FIRST_RELEASED_SCHEMA_VERSION` and gives
    it in `BackupSummary::layout_version`.
  - 2026-12-03: opening finds the upgrade (`OpenedFolder::NeedsUpgrade`,
    and `OpenedWorkspace` from `LockedFolder::unlock` and
    `MissingDatabase::restore_backup`); `PendingUpgrade::upgrade` makes
    (or reuses, if the database didn't change since) the before-upgrade
    backup, runs the transaction, then opens; nothing is written before
    the backup. `StoreError::NewerDatabase` gives `written_by`. The
    desktop upgrades at launch, with no screen yet. Left: the short
    upgrade screen and the failure screen (as revised by ADR 0039), the
    crash test.
  - 2026-12-03: `PendingUpgrade::upgrade` takes the pending upgrade and
    gives an `UpgradedWorkspace` (opened by `open`, quick) or a
    `FailedUpgrade` (the error, and the pending upgrade back to try
    again): the slow part runs on another thread, while a `Workspace`
    can't move between threads. The desktop's `upgrade_screen` shows the
    short screen, then the editor, or the failure screen.
  - 2026-12-03: the crash test (`storage/migrations/crash_tests.rs`,
    inside the crate: only test steps make an upgrade happen before the
    first release). A child process is killed at twelve moments, from the
    start of the backup to after the commit: the workspace is always
    entirely old or entirely new, whole, with every page; every backup
    left is whole; opening again finishes the upgrade.
  - 2026-12-03: the golden workspaces' test (`tests/golden.rs`): each
    folder of `tests/fixtures/workspaces/` is copied, opened with its
    `phrase.txt` alone, upgraded, and its transcript compared with
    `expected.txt` (`ATELIER_BLESS=1` writes them again). The transcript
    writes every document in order, then the Bin, as `{:#?}` prints it
    (every field), and files as size and checksum. None is kept yet: the
    first comes at `v0.1.0-rc.1`.
  - 2026-12-03: the generator, `cargo run --example
    make_golden_workspace -- 0.1.0-rc.1` then `ATELIER_BLESS=1 cargo
    test --test golden`. Its content (`tests/support/golden_content.rs`,
    shared with the test) holds every block kind, text style and font,
    mentions, an equation and a date in a line, a database with each
    property type, values, a sort, a filter, a hidden property and each
    view layout, view blocks, a sub-database, a whiteboard with a card of
    each kind, an image, a file, two covers, icons, the Bin, the
    workspace's name and settings. It refuses a folder that exists.
    Left: `scripts/release.sh` checking that the golden workspace of the
    version exists.
  - 2026-12-03: `scripts/release.sh` (atelier-desktop) stops a release
    whose golden workspace isn't committed in the core: from
    `0.1.0-rc.1` on (alphas, betas and `0.0.x` need none), the four
    files of `tests/fixtures/workspaces/v<version>/` must be in git, or
    it prints the two commands that make them. Every version gets its
    own, the final release and patch releases too. The check is
    `scripts/check-golden-workspace.sh`, tested against a throwaway git
    repository by `scripts/test-check-golden-workspace.sh`, which
    `scripts/check.sh` runs.
  - Changed during implementation (2026-12-03, with Alexandre): **no
    free-space check before starting** (Rust's standard library can't
    read it, and the core has no dependency that can): a full disk makes
    the transaction fail and roll back, with nothing changed, and the
    error says so. **No document count** on the upgrading screen until
    the first real step exists.

## Context

Every saved shape of Atelier carries a version number:

| What | Where it lives | Version | In the code |
|---|---|---|---|
| Database layout (tables, columns) | `workspace.db` | 10 | `SCHEMA_VERSION`, `storage/sqlite.rs` |
| Page | `page_content` rows | 14 | `PAGE_FORMAT_VERSION`, `storage/format.rs` |
| Whiteboard | `page_content` rows | 1 | `WHITEBOARD_FORMAT_VERSION` |
| Property values | `page_properties_values` rows | 2 | `PROPERTY_VALUES_FORMAT_VERSION` |
| Settings | `meta` row `settings` | 1 | `SETTINGS_FORMAT_VERSION` |
| Keys file | `keys`, next to the database | 1 | `KEYS_FORMAT_VERSION`, `crypto/keys_file.rs` |

Until the first release, ADR 0009 lets the core read only the current
version of each: an older workspace is refused ("create a new one"). Once
people keep real notes in Atelier, that is no longer possible. A new
version of the app must open every workspace an older released version
saved, and never lose or damage anything on the way.

Facts checked in the code on 2026-11-30:

- The encoded shapes (page, whiteboard, property values, settings) are
  only written and read by the storage (`storage/format.rs`,
  `storage/sqlite.rs`, `workspace/store.rs`). The clipboard and the
  exports never carry them. Converting them in the database is enough:
  no other place keeps old bytes.
- Opening reads the layout version (`PRAGMA user_version`) before
  writing anything. A newer database is refused before any change.
- `inspect_backup` refuses a backup of any other layout version: a
  backup made by an older release can't be restored yet.

In Unreal Engine terms: each saved shape has its "custom version", like
the ones a `FArchive` checks in `Serialize` to read older assets. The
question is whether we convert when an asset is loaded, or resave
everything once, like the "Resave Packages" commandlet.

## Options

### When the encoded shapes are converted

- **A. Lazily**: `decode_page` reads any older version and converts it
  in memory; the page is written in the current version the next time
  it is saved. Opening is instant. But the old decoders stay on the
  read path forever, a database holds a mix of versions forever, its
  derived columns (mentions, images, the search index) were computed
  from old content, and sync would one day send that mix to other
  devices.
- **B. Eagerly, when the workspace opens** (chosen): every older
  document is read, converted and written back in the current version,
  in the same transaction as the layout change. Afterwards, the database
  holds only current versions, and the old decoders live only in the
  migration code. It costs one pass over the documents at the first
  opening after an upgrade (pages are decoded and encoded, about a
  millisecond each; images are not touched).
- C. With a separate tool ("upgrade your workspace"): one more thing
  for the user to understand, for nothing B doesn't do.

### How many version numbers

- A. Each shape keeps its own number, and the database may hold any
  combination of them. Every combination has to be tested.
- **B. One version for the whole workspace** (chosen): the layout
  version (`SCHEMA_VERSION`) becomes the workspace's version. **Any
  change to an encoded shape raises its own version and the layout
  version too.** A database at layout N holds only the shapes of
  layout N. The shapes keep their own numbers in front of their bytes,
  as a check: a page whose number doesn't match its database is
  damaged.

### The keys file

The keys file lives outside the database and is read before the key is
known, so it can't share the database's transaction. It changes rarely
(its version is 1 and has never moved). Its reader reads every released
version; it is written again, whole then renamed, only after the
database's upgrade succeeded, and only if its own format changed.

## Decision

### The first supported version

The versions on `release/v0.1` when `v0.1.0-rc.1` is tagged are the first
supported ones. They are written down as
`FIRST_RELEASED_SCHEMA_VERSION` in the core. A layout older than that
is still refused as a prototype (`StoreError::OlderPrototypeDatabase`):
those workspaces were never released.

### A migration, step by step

- **One step per layout version**: `11 -> 12`, `12 -> 13`… Each step is
  a function that gets the open transaction and changes the tables and
  the encoded rows it must. Steps are listed in order in a registry
  (`storage/migrations/`), and chained: a workspace at layout 11 opened
  by an app at layout 14 runs 11->12, 12->13 and 13->14.
- **Old types are frozen**: a step that converts pages keeps a copy of
  the types it reads (`PageVersion14`…) in its own module, the way ADR
  0009 removed `PageVersion1` and `PageVersion2`. They are never changed
  again and are used nowhere else.
- Derived columns and the search index are recomputed from the converted
  content by the step that needs it.

### What happens when the workspace opens

1. The key is found and the database is opened, as today.
2. The layout version is read. Current: the workspace opens. Newer:
   refused, nothing written (below). Older than the first release:
   refused as a prototype. Older but supported: an upgrade.
3. **A backup first.** `BackupFolder::back_up` copies the database (ADR
   0032), as a new kind of backup, `BackupKind::BeforeUpgrade`, named
   after the layout it holds (`Atelier 2026-12-14 09-30-12 before
   upgrade from layout 11.atelierbackup`). Like the "before restore"
   backups, it is **never pruned** by the app; it shows in Settings ›
   Backups, where the user can delete it.
4. **Enough room**: before starting, the app checks that the disk has at
   least twice the database's size free (the backup, then the
   write-ahead log). If not, it says how much is needed, and changes
   nothing.
5. **One transaction**: every step, from the workspace's layout to the
   app's, then the new `user_version`, then a `meta` row
   `written_by_version` with the app's version (`0.2.0`), all in one
   `BEGIN IMMEDIATE … COMMIT`.
6. **Read everything before committing**: still inside the
   transaction, every encoded row is decoded with the current decoders
   and checked against its rules. One that fails cancels the whole
   upgrade.
7. The keys file is written again if its format changed.

The app shows "Upgrading your workspace…" with the number of documents
done, while the upgrade runs off the interface's thread.

### When something goes wrong

- **A crash halfway**: SQLite rolls the transaction back when the
  database is next opened (ADR 0026). The workspace is as it was before
  the upgrade, and the next launch starts it again (a new backup is
  made only if the workspace changed since the last one).
- **A step fails** (a bug, a damaged document, a full disk): the
  transaction is rolled back, **nothing changed**. A screen says the
  upgrade failed, why, and where the log is; the app doesn't open the
  workspace. The previous version of Atelier still opens it.
- There is never a half-upgraded workspace.

### A newer workspace in an older app

- Refused with `StoreError::NewerDatabase`, **never written**: not one
  byte of the folder changes (a test checks it). Restoring a newer
  backup is refused the same way.
- The screen names the version that upgraded it (from
  `written_by_version`) and offers two ways back: **update Atelier**,
  or **restore the backup made before the upgrade** (the changes made
  since are lost, and the screen says so).
- The app never converts a workspace back to an older layout.

### Backups and exports from older versions

- **Backups** are copies of the database: restoring one made by an older
  release puts it back as it was, and the next opening upgrades it
  (`inspect_backup` accepts every supported layout up to the app's).
- **Exports** (Markdown, CSV, HTML) are not Atelier's own format: any
  version reads them like any other file.

### The release cycle

A freeze takes no saved format change (ADR 0036). So **a patch release
(`vX.Y.1`) never upgrades a workspace**: only a minor or major release
can, and its release notes say so ("this version upgrades your
workspace; older versions can't open it afterwards").

### Tests

- **A golden workspace for every release**: at each release candidate,
  `examples/make_golden_workspace.rs` in the core makes a small
  workspace with every kind of content (each block kind and text style,
  a database with each property type and view, a whiteboard with cards,
  an image and a file, a document in the Bin, settings), with a test
  recovery phrase. It goes into `tests/fixtures/workspaces/vX.Y.Z/`
  (`workspace.db`, `keys`, `phrase.txt`), with `expected.txt`, a
  readable transcript of its content. These folders are **never
  deleted**: every new version opens every one of them, upgrades it,
  and compares the transcript. A migration that adds something changes
  `expected.txt` on purpose, in the same commit, where the diff shows
  it.
- **Pinned bytes** of every released version of every encoded shape
  (`KNOWN_PAGE_BYTES_V14`…), kept forever and read through the
  migration.
- **Properties** (`proptest`): for any document in an older version,
  upgrading gives a valid document with the same titles, texts, tree
  and values; running an upgrade that was rolled back again gives the
  same result.
- **Crash tests** (the harness of ADR 0026): a process killed while
  upgrading leaves the workspace entirely old or entirely new.
- **A newer workspace is left byte for byte** after an open was refused.
- **A benchmark**: upgrading 10,000 pages.
- Until the first real step exists, the skeleton is tested with a step
  that exists only in the tests.

### Sync, later

Not designed here ([sync](../architecture/sync.md), phase 4). What this
decision means for it: every change sent between devices will carry the
workspace version it was written in. A device that receives a change in
a newer version stops syncing and asks to update Atelier on it; it
never applies what it can't read. A device on a newer version converts
older changes with the same steps as a migration.

## Consequences

- The core gets `storage/migrations/` (the registry, the steps, the
  frozen types) and `FIRST_RELEASED_SCHEMA_VERSION`; `with_connection`
  runs the upgrade instead of refusing an older supported layout.
- `BackupKind::BeforeUpgrade` and `inspect_backup` accepting older
  layouts; the desktop gets the "Upgrading your workspace…" screen and
  the two error screens.
- A format change during an open window now costs a step, its frozen
  types, its pinned bytes and an updated transcript. That is the price
  of never losing a note.
- The first opening after an upgrade is slower (about a second for a few
  thousand pages); later openings are not.
- Before-upgrade backups add up (one per upgrade, the size of the
  workspace): to watch, maybe pruned after the next upgrade succeeds.
- `scripts/release.sh` checks that a golden workspace is committed for
  the version being released (done, 2026-12-03).
