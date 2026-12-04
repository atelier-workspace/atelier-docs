# ADR 0039: Several versions of Atelier and one workspace

- **Status**: accepted (2026-12-03)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0037](0037-data-migrations-from-the-first-release.md)
  (what the app shows while it upgrades a workspace; which older
  workspaces a major release reads) and
  [ADR 0038](0038-updating-the-app.md) (when the updater is off: outside
  an official build, not only outside a bundle).
- **Revised by**: [ADR 0043](0043-official-versions-and-local-release-candidates.md) (a third kind of
  build, the local release candidate; no update channel to switch).
- **Builds on**: [ADR 0036](0036-release-cycle-open-window-and-freeze.md)
  (a patch release never changes a format).
- **Implementation**: in order, the separate data folder for builds that
  aren't official; the short upgrade screen and the failure screen; the
  newer-workspace screen; the read-only mode before the first step that
  keeps older readers; the bridges with the first major release (2.0).
  - 2026-12-03: `OFFICIAL_BUILD` in `atelier-desktop/src/startup.rs`,
    set by `ATELIER_OFFICIAL_BUILD` in the release workflow; the data
    folder and the log folder are "Atelier Dev" (`atelier-dev` on Linux)
    for every other build.
  - Changed during implementation (2026-12-03, with Alexandre): **the
    marker is set by the release workflow** (`.github/workflows/release.yml`),
    which builds the app, not by `scripts/release.sh`, which only tags:
    a disk image made on a laptop with `bundle-macos.sh` is not official.
    **The keychain is shared**: entries are named after the workspace's
    id, so a dev workspace never meets a real one, and a copy of the real
    workspace opened by a dev build (`--workspace`) finds its key instead
    of asking for the recovery phrase. **The log** is kept apart too, so
    a dev build's crash never makes the installed app say it crashed.
  - 2026-12-03: the short screen and the failure screen
    (`atelier-desktop/src/upgrade_screen.rs`), also after the recovery
    phrase or a restored backup. "Try again" is offered while the
    workspace is untouched; once it was made ready but can't be shown,
    only "Quit". Left: the line in Settings › Backups.
  - Changed on 2026-12-03, with Alexandre: the line in Settings becomes
    an **"About" section**: "Atelier 0.2.0" (or "· development build"),
    "Workspace format 11", "Updated by Atelier 0.2.0 on 14 December 2026,
    from 0.1.0", "Created by Atelier 0.1.0". The database keeps them in
    `meta` rows: `created_by_version` (written when it is created, so
    the workspaces of `v0.1` say it too), and, in the upgrade's
    transaction, `upgraded_from_version` and `upgraded_at` next to
    `written_by_version`; `Workspace::versions()` reads them. The
    before-upgrade backup's label says "· before updating Atelier" (not
    "before upgrade"). The word shown for the layout version is
    "format". After an update, a notification card also says it (ADR
    0038).
  - 2026-12-03: the newer-workspace screen
    (`atelier-desktop/src/newer_workspace_screen.rs`): "This workspace
    was updated by a newer Atelier", naming both versions, with "Update
    Atelier" (the newest GitHub Release until the updater exists),
    "Restore the backup from before the update…" (after a confirmation;
    only if this computer has one) and "Quit". In the core, opening gives
    `OpenedFolder::Newer` / `OpenedWorkspace::Newer` (a `NewerWorkspace`,
    folder still locked, nothing written) instead of an error;
    `NewerWorkspace::restore_backup` keeps the newer database whole in a
    "before restore" backup first. That backup is copied without reading
    its documents (a quick integrity check, the same format, the
    workspace's id): this relies on every format keeping the `meta`
    table and its `workspace_id` row. `--simulate-newer-workspace` shows
    the screen in a development build.
  - 2026-12-03: the read-only mode. In the core, `MigrationStep` has
    `keeps_older_readers`, and the `meta` row `readable_from_layout` is
    written when a database is created and in each upgrade's
    transaction; a test checks every step that claims to keep older
    readers on the golden workspaces (every table, column and row still
    there). `NewerWorkspace::can_be_read` and `open_read_only` open it
    with a read-only store: the file is opened as immutable (not a byte
    written, not even SQLite's lock files), or read-only when a newer
    Atelier stopped and left its write-ahead log (the database and the
    log stay as they are; only SQLite's index of the log is rebuilt).
    `Workspace::is_read_only`: every method that would change it refuses
    first (`None`, `false`, or a `ReadOnly` error); `create_page` and the
    other top-level creations return an id that belongs to no document;
    saving and closing write nothing. `Workspace::into_read_only` makes
    any workspace read-only, for the apps' tests and
    `--simulate-read-only-workspace`. In the desktop, a readable newer
    workspace opens in the editor with the bar ("This workspace was
    updated by Atelier 0.3. This copy of Atelier (0.2) can only read it."
    and "Update Atelier"); typing and the page part of every shortcut
    that edits are refused, Cut only copies, the palette lists no
    command that edits, and an edit that slips through runs on a copy
    of the page, thrown away.
  - 2026-12-03: the controls that edit are hidden in a read-only
    workspace: the blocks' handles, "Add icon" and "Add cover", the
    cover's buttons, files dropped on the page, the block menu and the
    text menu; the page menu keeps only "Copy" and "Export…"; no "New
    page" in the sidebar, no dragging in the tree, no "Restore", "Delete
    forever" or "Empty Bin"; in databases no "New", no "+" for a view or
    a property, no view settings or property menu, no row handles, no
    column resizing, no cell editing; on whiteboards no tools and no
    cards' menu, and a pressed card stays a click (it opens). The
    pickers, renaming the workspace or a whiteboard, and importing from
    Settings are refused too. Then, after a first try in the app: no
    "New whiteboard" nor "New database" in the sidebar either, a click
    under the page only moves the cursor, equations, dates and to-dos
    can't be changed, and toggles open and close for the session only
    (the editor keeps its own copy of the page, never saved).
  - 2026-12-04: "Update Atelier" (the newer-workspace screen and the
    read-only bar) goes through the updater
    (`atelier-desktop/src/update_atelier_button.rs`): a click checks the
    channel and downloads, the button shows "Checking…" then
    "Downloading… 40%", then "Restart to update" installs and relaunches.
    A version older than the one that updated the workspace isn't
    offered to open it: a line says so ("Atelier 0.2.0 is ready, but this
    workspace needs Atelier 0.3.0 or newer.") and the button opens the
    download page, as it does when the updater is off, can't replace the
    app, finds nothing newer or fails (with a line saying why).

## Context

ADR 0037 says how a newer app upgrades an older workspace, and that an
older app refuses a newer one. Talking it through with Alexandre on
2026-12-03 brought up the cases around it:

- **The upgrade is an internal detail.** "Upgrading your workspace…"
  with a count of documents is jargon. People don't need to know about
  it, unless it takes long or fails.
- **Two copies of Atelier on one computer**: an old AppImage left in
  `~/Documents` and the Flathub build, or the installed app and a test
  build. One gets updated and upgrades the workspace; the other opens it
  next.
- **A workspace copied by hand** (a USB stick, a cloud folder) between
  two computers with different versions. Sync, later, makes it common.
- **Alexandre's own builds**: `cargo run` writes today into the real
  data folder (`~/Library/Application Support/Atelier`), the one that
  holds his daily notes. A build of `proto` that changed a format would
  upgrade them, and the installed app would then refuse them.
- **A release with a bad bug**, once it has upgraded workspaces.
- **Skipping many versions**: a workspace saved by 1.2, opened by 3.4.
  Keeping every step since the first release forever means keeping every
  frozen old type forever.

Facts checked in the code on 2026-12-03:

- The workspace carries its id, its layout version (`PRAGMA
  user_version`) and, since ADR 0037, the version of Atelier that last
  upgraded it (`meta` row `written_by_version`). An older app knows that
  a workspace is newer and which version upgraded it; it doesn't know on
  which computer.
- A folder lock already stops two apps from opening the same workspace
  at the same time.
- A Flatpak app's `XDG_DATA_HOME` is `~/.var/app/<id>/data`, which
  `app_data_folder` (`atelier-desktop/src/startup.rs`) follows: a
  Flathub build and an AppImage keep separate workspaces by default.
  They share one only if both are pointed at the same folder.
- An upgrade runs while the workspace opens: the app can't read a
  workspace in an older format, so it can't open it first and upgrade it
  in the background.
- Rust has no stable binary interface between two compiler versions:
  code compiled apart can't be loaded into a running app safely. A
  separate program can be run.

## Decision

### The upgrade is quiet

- When an upgrade runs, the window shows a **short screen**: "Getting
  your workspace ready for Atelier 0.2…", with a progress bar that moves
  but counts nothing. It goes away by itself once the workspace is open.
  Most people won't see it for long; it is there for big workspaces.
- **Settings › Backups keeps a line**: "Workspace updated from Atelier
  0.1 to 0.2 on 14 December 2026 · backup kept", next to the
  before-upgrade backup.
- **A screen only when it fails**: it says nothing was changed, why, and
  where the log is, and offers "Try again" and "Quit".
- The words shown never say "upgrade", "layout" or "migration": the
  user's word is "update" for the app; the workspace is "made ready".

### An older app and a newer workspace

An older app never writes a byte to a newer workspace (ADR 0037). What
it can still do depends on the upgrade:

- **Read-only, when the upgrade allows it.** Each migration step says
  whether a workspace it upgraded **keeps older readers**: a step that
  only adds tables or columns (for a new feature) keeps them; a step
  that changes an encoded shape (a page, a property value) or removes
  anything doesn't. The database keeps a `meta` row
  `readable_from_layout`: the oldest layout whose app can still read it.
  An app whose layout is at least that number opens the workspace **read
  only**, with a banner: "This workspace was updated by Atelier 0.3.
  This copy of Atelier (0.2) can only read it." and an "Update Atelier"
  button. Nothing can be edited; nothing is written.
- **Otherwise, refused**: a screen names the version that updated it
  and offers "Update Atelier", or "Restore the backup from before the
  update" (the changes made since are lost, and the screen says so).
- A newer backup restored by an older app is refused the same way, and
  the screen explains why.

Like SQLite's file header, which has a version to read and a version to
write, this separates "can read" from "can write". Nothing is needed in
`v0.1` for it: the newer app writes the number and the older app reads
it, so the read-only mode must exist in an app before a later release
adds the first step that keeps older readers.

A test checks every step that claims to keep older readers: after it,
every table and column that existed is still there and every row that
existed is unchanged, byte for byte.

### Two copies of Atelier on one computer

- At the same time: the folder lock lets only one open the workspace.
- One after the other: the newer one upgrades; the older one then opens
  it read-only or refuses it, as above, and never writes. Going back and
  forth damages nothing. Its "Update Atelier" button uses its own
  updater (an AppImage, ADR 0038) or names its package manager
  (Flathub).
- Switching the update channel from "Release candidates" to "Stable"
  can mean going back to an older version: Settings warns before the
  switch.

### Builds that aren't official use their own data folder

- Only an **official build**, made by `scripts/release.sh` (which sets a
  marker at compile time), uses the data folder "Atelier" and the
  keychain entries named "Atelier".
- **Every other build** (`cargo run`, `cargo run --release`,
  `scripts/run.sh`, the tests) uses **"Atelier Dev"**, with its own
  keychain entries. Nothing launched from a project folder can change
  the workspace of the installed app.
- To try a build on real notes, copy the workspace folder and open the
  copy with `--workspace <folder>`.
- The same marker turns the updater off outside official builds (ADR
  0038 said "outside a bundle").

### A release with a bad bug

The answer is a **quick patch release** (`vX.Y.1`): it changes no format
(ADR 0036), so it installs over the bad one and opens the upgraded
workspace. Going back to the previous release (reinstall it, restore
the before-upgrade backup, lose the changes made since) stays a last
resort, done by hand.

### Major releases are stepping stones, crossed by bridges

- **A major release reads only the last format of the previous major.**
  Once 2.0 is out, 1.x gets only patch releases, which change no format
  (ADR 0036): every 1.11.z has the same layout, and 2.0's steps start
  there. Each major drops the older steps and their frozen types.
- **A bridge** crosses the older ones: at each major release, the
  upgrade code of the last release of the previous major (its
  `storage/migrations/`, with the core) is built into a small program
  with no interface, `atelier-bridge-1`. It does one thing: upgrade a
  1.anything workspace to the format of the last 1.x, with its
  before-upgrade backup.
- **Bridges ship inside the app**: a 3.4 that opens a workspace saved by
  1.2 runs `atelier-bridge-1` (1.2 → last 1.x), then `atelier-bridge-2`
  (→ last 2.x), then its own steps. The user sees the same short screen
  as for any upgrade. The app hands the workspace key to the bridge
  directly (never on its command line), so the bridge doesn't ask the
  keychain itself.
- Bridges are signed and notarised with the app. They cost a few
  megabytes each; if they ever weigh too much, the oldest ones can be
  downloaded instead, checked with the same signature as updates.
- The golden workspaces of 1.x (ADR 0037) are tested through the bridge
  by every later major.
- **Nothing is built before 2.0.** What it asks of the code now: the
  upgrade code stays alone in `storage/migrations/`, which the core can
  build without any interface.

### Sync, later

Not designed here ([sync](../architecture/sync.md), phase 4; an [open
question](../architecture/open-questions.md)). Ideas kept for that
design: a device on an older version shows the newer workspace
read-only; a "fallback preview" (titles, tree, plain text, in a shape
that never changes) that any version can show; changes written by an
older device in its own format, kept until it is updated, then upgraded
and merged by the newer one.

## Options not taken

- **"Upgrading your workspace…" with a count** (ADR 0037): jargon for
  something most people don't need to see.
- **Upgrading in the background while the app is used**: the app can't
  read the workspace before it is upgraded.
- **Opening a newer workspace in the older app's format, writing
  anyway**: the old app can't skip what it doesn't know in the encoded
  shapes; it would damage them.
- **A fallback preview stored now**: more disk and more writing at each
  save for a case that is rare without sync; kept for the sync design.
- **Keeping every step since the first release forever**: frozen types
  pile up with each format change, and so do their tests.
- **"Open it with Atelier 1.11 first", with a link**: correct, but the
  user has to find, install and run an old version.
- **Bridges as plugins loaded into the app**: no stable binary interface
  in Rust; it would need `unsafe` code for no gain.
- **Bridges downloaded when needed**: fails offline (often when someone
  restores an old backup), package managers like Flathub refuse apps
  that download and run code, and it adds a path to protect. Kept only
  for the oldest bridges, if their size grows.
- **`debug_assertions` to tell dev builds apart**: `cargo run --release`
  would then write into the real folder.

## Consequences

- `atelier-desktop`: an "official build" marker set by
  `scripts/release.sh`; `app_data_folder` and the keychain names follow
  it; the updater too. The short upgrade screen, the failure screen, the
  newer-workspace screen; later, the read-only mode (a workspace that
  refuses every edit, an editor that offers none) and the banner.
- `atelier-core`: `MigrationStep` gets "keeps older readers" and the
  `readable_from_layout` row, with their test; opening says "readable,
  read-only" instead of refusing; later, the bridge program.
- The release workflow: from 2.0, build and sign the bridges.
- The read-only mode must be released before the first step that keeps
  older readers; until then every newer workspace is refused.
