# Versions, migrations and updates

> [Home](../README.md) › [Architecture](README.md)

How a workspace saved by one version of Atelier stays readable by every
later one, and how the app itself gets newer. Decisions in
[ADR 0009](../adr/0009-no-migrations-before-first-release.md) (no
migrations before the first release),
[ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md) (the
release cycle),
[ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)
(migrations), [ADR 0038](../adr/0038-updating-the-app.md) (updates),
[ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md)
(several versions of Atelier and one workspace), and
[ADR 0066](../adr/0066-installing-from-a-terminal.md) (installing from a
terminal).

> **Partly built** (2026-12-03): the core has the registry of steps and
> the upgrade transaction (`storage/migrations/`), with no step yet, the
> before-upgrade backups (`BackupKind::BeforeUpgrade`), and opening that
> finds an upgrade (`OpenedFolder::NeedsUpgrade`, `PendingUpgrade`); the
> desktop upgrades at launch, off the interface's thread, behind a short
> screen (`upgrade_screen`). Until `v0.1.0-rc.1` no layout is upgraded
> (`FIRST_RELEASED_SCHEMA_VERSION` is the current one), so older
> workspaces are still refused (ADR 0009). Builds that aren't official
> keep their data in "Atelier Dev". The updater is built (2026-12-03),
> with its official signing keys. The read-only mode is built
> (2026-12-03): `NewerWorkspace::open_read_only`, `Workspace::is_read_only`
> and the desktop's bar (`read_only_banner.rs`); the controls that edit
> are hidden. Their "Update Atelier" goes through the updater
> (2026-12-04, `update_atelier_button.rs`).

## Two separate things

| | Update (the app) | Upgrade (the workspace) |
|---|---|---|
| What changes | `Atelier.app` or the AppImage | `workspace.db` (and maybe `keys`) |
| Who does it | The updater, in the app that runs | The core, when the new app opens the workspace |
| When | When the app quits, or "Restart to update" | At the first opening after an update that changed a format |
| Way back | Download the previous version | Restore the before-upgrade backup |

An update never touches the data; an upgrade never touches the app.

## Versions

- **The workspace's version is its layout version** (`SCHEMA_VERSION`,
  `PRAGMA user_version`). Any change to an encoded shape (page,
  whiteboard, property values, settings) raises its own version **and**
  the layout version: a database at layout N holds only the shapes of
  layout N.
- `FIRST_RELEASED_SCHEMA_VERSION` is the layout of `v0.1.0-rc.1`. Older
  layouts are prototypes, refused (`StoreError::OlderPrototypeDatabase`).
- The keys file has its own version: it lives outside the database and
  is read before the key is known.
- A patch release never changes a format (ADR 0036): only minor and
  major releases can upgrade a workspace.

## Opening an older workspace

```mermaid
flowchart TD
    open["Open the database<br/>(key found)"] --> read["Read the layout version"]
    read -->|current| ok["Open the workspace"]
    read -->|newer, readable| readonly["Open read-only, write nothing<br/>(banner: update Atelier)"]
    read -->|newer| newer["Refuse, write nothing<br/>(update Atelier, or restore<br/>the before-upgrade backup)"]
    read -->|older than the first release| proto["Refuse: a prototype"]
    read -->|older, supported| backup["Before-upgrade backup<br/>(never pruned; reused if<br/>the database didn't change)"]
    backup --> tx["BEGIN IMMEDIATE<br/>steps N→N+1→…→current<br/>decode and check every row<br/>user_version, written_by_version<br/>COMMIT"]
    tx -->|committed| keys["Rewrite the keys file<br/>if its format changed"] --> ok
    tx -->|a step fails,<br/>or the disk is full| rollback["Roll back: nothing changed<br/>show the error"]
```

- Each step (`storage/migrations/`) converts one layout to the next, with
  frozen copies of the old types it reads; derived columns and the
  search index are recomputed from the converted content.
- A crash during the transaction is rolled back by SQLite at the next
  opening (ADR 0026); the upgrade starts again.
- **What the user sees** (ADR 0039): a short screen, "Getting your
  workspace ready for Atelier 0.2…", that goes away by itself; a line in
  Settings › Backups; a screen only if it fails. Never "upgrade",
  "layout" or "migration".

## An older app and a newer workspace

An older app never writes to a newer workspace. Each step says whether
it **keeps older readers** (it only adds tables or columns); the
database keeps `readable_from_layout`, the oldest layout that can still
read it. An app at or above it opens the workspace **read-only**, with
an "Update Atelier" banner (built: every change refused by the core's
public API, the file opened as immutable); an older one refuses it and names the
version that updated it, with "Update Atelier" and "Restore the backup
from before the update…" (the newer workspace is kept whole in a backup
first; built: `newer_workspace_screen.rs`, `NewerWorkspace` in the
core). Every format keeps the `meta` table and its `workspace_id` row,
so an older app can still back a newer workspace up. Two copies of
Atelier on one computer (an
AppImage and the Flathub build) follow the same rules; the folder lock
keeps them from opening it at the same time.

Later, a bonus: a read-only workspace could look more clearly read-only
than a bar and missing controls (for example a quieter page, a lock
beside the workspace's name, a word on what "Update Atelier" will do).

## Major releases and bridges

A major release reads only the last format of the previous major (every
patch of it has the same one, ADR 0036) and drops the older steps. Older
workspaces cross through **bridges** shipped inside the app:
`atelier-bridge-1` is the upgrade code of the last 1.x, built as a small
program with no interface. A 3.4 opening a 1.2 workspace runs bridge 1,
bridge 2, then its own steps, behind the same short screen.

## Builds that aren't official

Only builds made by the release workflow (it sets `ATELIER_OFFICIAL_BUILD`
when it compiles) use the data folder "Atelier", and have the updater. Every other build
(`cargo run`, `scripts/run.sh`, the tests) uses "Atelier Dev": nothing
launched from a project folder touches the installed app's workspace.
The keychain is shared: entries are named after each workspace's id.
Built on 2026-12-03 (`OFFICIAL_BUILD`, `atelier-desktop/src/startup.rs`).

## Tests that keep old workspaces readable

- `tests/fixtures/workspaces/vX.Y.Z/`: a golden workspace made at each
  release candidate (`examples/make_golden_workspace.rs`), with its test
  phrase and `expected.txt`, a transcript of its content. Never deleted;
  every version upgrades every one of them and compares the transcript.
- Pinned bytes of every released version of every encoded shape.
- Properties: upgrading keeps titles, texts, tree and values; running an
  upgrade again after a rollback gives the same result.
- Crash tests: killed while upgrading, the workspace is entirely old or
  entirely new (built: `storage/migrations/crash_tests.rs`).
- A newer workspace is left byte for byte after being refused.

## The updater (desktop)

- `src/network/`: the app's only HTTP client (`ureq`, HTTPS only, the
  proxy from the environment, `Atelier/<version>` as user agent). Built;
  GPUI's `HttpClient` adapter (images from web addresses) comes later.
- `src/updates/` (built 2026-12-03):
  - `feed`: the signed JSON feed of the channel (Stable or Release
    candidates), at
    `…/atelier-desktop/releases/download/update-feeds/<stable|candidates>.json`;
    it gives the version, its notes, its **workspace format**, and per
    system a download (a path on the same server, a size, a minisign
    signature). A version not newer than the running one is ignored.
  - `signature`: minisign, against the official keys (the current one
    and a spare). Each signature's trusted comment says what it signs
    ("atelier feed stable", "atelier 0.2.0 macos-aarch64") and is checked.
  - `install`: the download is unpacked (`ditto`) and checked next to the
    app (`.Atelier-update.app`: `codesign --verify --deep --strict`, the
    same team, bundle id and version), then **swapped in one step** with
    the app when it quits (`renamex_np`, `RENAME_SWAP`). On Linux the
    AppImage is renamed over itself. Leftovers are removed at launch. An
    app it can't write to (the disk image, a translocated copy) offers the
    download page.
  - `check` does the work, blocking; the `Updater` (a GPUI global) runs
    it on background threads: 30 s after launch, every 6 hours, and
    "Check now"; Settings › Updates shows its state.
- When an update is ready, a notification card says so once, with
  "Restart to update".
- "Update Atelier", on the newer-workspace screen and the read-only bar
  (`src/update_atelier_button.rs`), asks the updater: "Checking…",
  "Downloading… 40%", then "Restart to update". It opens the download
  page when the updater is off or can't help, and when the version found
  is older than the one that updated the workspace (a line says why).

```mermaid
flowchart LR
    feed["Feed + .minisig<br/>(signature, channel)"] --> newer{"Newer than<br/>the running app?"}
    newer -->|no| done["Up to date"]
    newer -->|yes| download["Download into<br/>app data/updates"]
    download --> sig["minisign + trusted comment"]
    sig --> unpack["Unpack next to the app<br/>codesign, bundle id, version"]
    unpack --> ready["Ready"]
    ready -->|quit, or Restart to update| swap["Swap in one step"]
    sig -->|refused| kept["Old app kept,<br/>download removed"]
    unpack -->|refused| kept
```

- **Trying it without a release**: `scripts/serve-test-update.sh` builds
  the app, puts a copy in `target/update-test/Applications/`, makes a
  pretend newer version signed with the test key, and serves it on
  `127.0.0.1`; the copy, started with
  `--update-feed http://127.0.0.1:8765/feeds/`, updates itself. Only
  builds that aren't official accept `--update-feed`.
- **After an update** (however it happened), a notification card says
  "Atelier was updated", "0.1.0 → 0.2.0", with "What's new" (the
  release notes, below); it goes after 30 seconds unless the pointer came on
  it. The app compares its version with the last one that ran here
  (`last-version.txt`, `src/last_version.rs`). Built.
- **Settings › About** shows the app's version, the workspace's format,
  and which version created it and last updated it, when and from which
  (`Workspace::versions()`, from `meta` rows). Built.
- Automatic by default; "Update automatically" off means no request at
  all. Off outside an official build and in package-manager builds.

## Installing

Two ways in, both from the website: the `.dmg` (macOS) or the AppImage
(Linux), and a command for the terminal
([ADR 0066](../adr/0066-installing-from-a-terminal.md)):

```bash
curl -fsSL https://atelier-workspace.github.io/atelier-website/install.sh | sh
```

The script (`atelier-website/src/install.sh`) installs the version the
website shows, after comparing the file's SHA-256 with the one recorded in
`src/release.json`. A file fetched by `curl` carries no quarantine mark,
so macOS opens the app without "Open Anyway", though it isn't notarised.
From then on, the updater takes over.

## Release notes

Each release says what is new in a file written for the people who use
the app, `atelier-desktop/release-notes/X.Y.Z.md`
([ADR 0050](../adr/0050-release-notes.md)). One text, shown in three
places:

1. **Written during the freeze**: `scripts/release-notes.py draft X.Y.Z`
   drafts it from the commits of the core and the app since the last
   release (`feat` → Added, `perf` and `style` → Improved, `fix` →
   Fixed); each item is rewritten for users, then the draft's marker is
   removed. Its format is small and fixed: a title, an optional
   paragraph, then the sections Added, Improved, Fixed, Known issues,
   each a list of one-sentence items.
2. **Required by the release**: `scripts/release.sh` runs
   `release-notes.py check` and stops if the file is missing, still a
   draft, or outside the format.
3. **Shown everywhere**:
   - the release workflow puts the notes at the top of the **GitHub
     Release**, above the install instructions; the update feed's
     `notes` points to that release, so "What's new" in the app opens
     them;
   - the workflow's "app-released" signal makes the **website**'s "App
     release" workflow fetch the file at the release's tag, store it
     with its date in `atelier-website/src/release-notes/`, and open a
     pull request to `proto`; once merged and published, the
     **release notes page** (`release-notes.html`) shows it, newest
     version first.

```mermaid
flowchart LR
    commits["Commits since<br/>the last release"] -->|draft| file["release-notes/X.Y.Z.md<br/>rewritten for users"]
    file -->|check| release["release.sh<br/>tag vX.Y.Z"]
    release --> gh["GitHub Release<br/>(What's new in the app)"]
    release -->|app-released| site["Website pull request<br/>src/release-notes/"]
    site -->|merged into main| page["release-notes.html"]
```

## Sync, later

Changes sent between devices will carry the workspace version they were
written in. A device never applies a change in a newer version than its
own: it stops syncing and asks to be updated. See [sync](sync.md) and
the ideas kept for its design in ADR 0039 (read-only view, a fallback
preview, older changes merged once updated).
