# Versions, migrations and updates

> [Home](../README.md) › [Architecture](README.md)

How a workspace saved by one version of Atelier stays readable by every
later one, and how the app itself gets newer. Decisions in
[ADR 0009](../adr/0009-no-migrations-before-first-release.md) (no
migrations before the first release),
[ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md) (the
release cycle),
[ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)
(migrations), [ADR 0038](../adr/0038-updating-the-app.md) (updates) and
[ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md)
(several versions of Atelier and one workspace).

> **Partly built** (2026-12-03): the core has the registry of steps and
> the upgrade transaction (`storage/migrations/`), with no step yet, the
> before-upgrade backups (`BackupKind::BeforeUpgrade`), and opening that
> finds an upgrade (`OpenedFolder::NeedsUpgrade`, `PendingUpgrade`); the
> desktop upgrades at launch, off the interface's thread, behind a short
> screen (`upgrade_screen`). Until `v0.1.0-rc.1` no layout is upgraded
> (`FIRST_RELEASED_SCHEMA_VERSION` is the current one), so older
> workspaces are still refused (ADR 0009). Builds that aren't official
> keep their data in "Atelier Dev". The line in Settings, the read-only
> mode and the updater are to come.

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
an "Update Atelier" banner; an older one refuses it and names the
version that updated it, with "Update Atelier" and "Restore the backup
from before the update…" (the newer workspace is kept whole in a backup
first; built: `newer_workspace_screen.rs`, `NewerWorkspace` in the
core). Every format keeps the `meta` table and its `workspace_id` row,
so an older app can still back a newer workspace up. Two copies of
Atelier on one computer (an
AppImage and the Flathub build) follow the same rules; the folder lock
keeps them from opening it at the same time.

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

- `src/network/`: the app's only HTTP client (`ureq`), behind GPUI's
  `HttpClient` trait, also used by `img` for web addresses.
- `src/updates/`: reads the signed JSON feed of the chosen channel
  (Stable or Release candidates), ignores any version not newer than the
  running one, downloads into `<app data>/updates/`, checks the minisign
  signature and, on macOS, Apple's signature and team id, then replaces
  the app when it quits.
- **After an update** (however it happened), a notification card says
  "Atelier was updated", "0.1.0 → 0.2.0", with "What's new" (the
  release notes); it goes after 30 seconds unless the pointer came on
  it. The app compares its version with the last one that ran here
  (`last-version.txt`, `src/last_version.rs`). Built.
- **Settings › About** shows the app's version, the workspace's format,
  and which version created it and last updated it, when and from which
  (`Workspace::versions()`, from `meta` rows). Built.
- Automatic by default; "Update automatically" off means no request at
  all. Off outside an official build and in package-manager builds.

## Sync, later

Changes sent between devices will carry the workspace version they were
written in. A device never applies a change in a newer version than its
own: it stops syncing and asks to be updated. See [sync](sync.md) and
the ideas kept for its design in ADR 0039 (read-only view, a fallback
preview, older changes merged once updated).
