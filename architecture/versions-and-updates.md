# Versions, migrations and updates

> [Home](../README.md) › [Architecture](README.md)

How a workspace saved by one version of Atelier stays readable by every
later one, and how the app itself gets newer. Decisions in
[ADR 0009](../adr/0009-no-migrations-before-first-release.md) (no
migrations before the first release),
[ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md) (the
release cycle),
[ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)
(migrations) and [ADR 0038](../adr/0038-updating-the-app.md) (updates).

> **Partly built** (2026-12-03): the core has the registry of steps and
> the upgrade transaction (`storage/migrations/`), with no step yet, the
> before-upgrade backups (`BackupKind::BeforeUpgrade`), and opening that
> finds an upgrade (`OpenedFolder::NeedsUpgrade`, `PendingUpgrade`); the
> desktop upgrades at launch. Until `v0.1.0-rc.1` no layout is upgraded
> (`FIRST_RELEASED_SCHEMA_VERSION` is the current one), so older
> workspaces are still refused (ADR 0009). The upgrading screen and the
> updater are to come.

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

## Tests that keep old workspaces readable

- `tests/fixtures/workspaces/vX.Y.Z/`: a golden workspace made at each
  release candidate (`examples/make_golden_workspace.rs`), with its test
  phrase and `expected.txt`, a transcript of its content. Never deleted;
  every version upgrades every one of them and compares the transcript.
- Pinned bytes of every released version of every encoded shape.
- Properties: upgrading keeps titles, texts, tree and values; running an
  upgrade again after a rollback gives the same result.
- Crash tests: killed while upgrading, the workspace is entirely old or
  entirely new.
- A newer workspace is left byte for byte after being refused.

## The updater (desktop)

- `src/network/`: the app's only HTTP client (`ureq`), behind GPUI's
  `HttpClient` trait, also used by `img` for web addresses.
- `src/updates/`: reads the signed JSON feed of the chosen channel
  (Stable or Release candidates), ignores any version not newer than the
  running one, downloads into `<app data>/updates/`, checks the minisign
  signature and, on macOS, Apple's signature and team id, then replaces
  the app when it quits.
- Automatic by default; "Update automatically" off means no request at
  all. Off outside a bundle (`cargo run`) and in package-manager builds.

## Sync, later

Changes sent between devices will carry the workspace version they were
written in. A device never applies a change in a newer version than its
own: it stops syncing and asks to be updated. See [sync](sync.md).
