# Saving, backups and crashes

> [Home](../README.md) › [Architecture](README.md)

What happens to the user's work from the moment it is typed until it is
safe on the disk, copied into a backup, or brought back after a crash.
As the code is on 2026-11-30; decisions in
[ADR 0007](../adr/0007-saving-pages.md) (saving),
[ADR 0020](../adr/0020-app-log.md) (the log),
[ADR 0022](../adr/0022-tidying-up-when-the-app-quits.md) (quitting),
[ADR 0026](../adr/0026-crash-safety.md) (crash safety) and
[ADR 0032](../adr/0032-never-lose-anything.md) (backups).

## The life of a save

The desktop app never decides *what* to save: it watches the workspace's
`revision` number at every frame, and asks the core to save everything
that changed.

```mermaid
sequenceDiagram
    participant E as Editor (desktop)
    participant W as Workspace (core)
    participant S as SqlitePageStore
    participant D as workspace.db (+ -wal)

    E->>W: edit_page(…) — revision += 1
    E->>E: cx.notify() → render()
    E->>E: schedule_save(): revision changed?<br/>restart the timer
    Note over E: 1 s after the last change<br/>(at once if unsaved for 5 s)
    E->>W: save_now() → save_changes()
    W->>S: save_changes(StoreChanges)
    S->>D: one transaction: pages, page_content,<br/>values, assets, meta, FTS5 index
    D-->>S: commit (written to the write-ahead log)
    S-->>W: Ok
    W->>W: clear unsaved_documents
    alt save failed (disk full…)
        S-->>W: Err — nothing written
        W-->>E: Err: a notice, the changes stay in memory,<br/>the next change tries again
    end
```

Timings are constants of `editor/mod.rs`: `SAVE_DELAY` (1 s) and
`LONGEST_UNSAVED_TIME` (5 s). A save of a normal page takes under a
millisecond ([performance](performance.md)).

SQLite writes each transaction to the **write-ahead log**
(`workspace.db-wal`) first, then copies it into `workspace.db` from time
to time (a "checkpoint"). With `synchronous = NORMAL`, a crash of the app
never loses a committed save; a power cut may lose the last ones
([ADR 0026](../adr/0026-crash-safety.md#durability-against-power-cuts)).

## Quitting

```mermaid
sequenceDiagram
    participant U as User
    participant E as Editor
    participant W as Workspace
    participant S as SqlitePageStore

    U->>E: Cmd+Q, or closes the window
    E->>E: on_app_quit or on_window_closed →<br/>run_closing_steps() (once) → close_workspace()
    E->>E: hide the app at once, erase decrypted<br/>copies of opened files
    E->>W: close(CLOSING_TIME_LIMIT = 1 s)
    W->>S: save_changes
    alt save failed
        W-->>E: CloseError::NotSaved(workspace)
        E->>W: try once more, then log the error
    end
    W->>S: tidy_up: delete unused images and files,<br/>give their space back (at most 1 s)
    S->>S: checkpoint, close the image reader first,<br/>then the main connection
    Note over S: left in the folder: workspace.db,<br/>keys, workspace.lock
    E->>E: restore_after_closing() (if a restore was asked)
```

Closing the window can't rely on `on_app_quit` alone: the window holds the
editor, so it goes with the window, before the app quits, and the quit
handler would find no editor. The editor also watches its own window
closing (`on_window_closed`), which runs while the window is still in
memory. A flag makes sure the steps run once, whichever comes first. The
`window not found` error GPUI reports after closing the window is
harmless: macOS tells the window it is no longer active, in a task that
runs once GPUI has removed it. The app's log leaves that one message out
(`app_log::is_closed_window_noise`).

## Backups

```mermaid
sequenceDiagram
    participant E as Editor (editor/backups.rs)
    participant W as Workspace
    participant T as Background thread
    participant B as BackupFolder (core)

    Note over E: 20 s after opening, then every hour
    E->>B: is_backup_due(source, now)?<br/>(none yet, or a day old and changed since)
    B-->>E: yes
    E->>W: save_changes()
    E->>W: backup_source() — path + key
    E->>T: back_up(source)
    T->>B: read one saved state (read transaction)
    B->>B: sqlcipher_export into "….atelierbackup.partial"
    B->>B: integrity check, layout, workspace id,<br/>document count, fsync
    B->>B: rename to "Atelier 2026-11-29 14-30-05.atelierbackup"
    B->>B: prune: newest of the last 7 days,<br/>4 weeks, 6 months
    T-->>E: BackupFile (or an error in the log)
```

Backups live in `<app data>/backups/<workspace id>/`, outside the
workspace folder. "Back up now" in Settings runs the same path at once.

**Restoring** needs the workspace closed: after the confirmation, the app
restarts. While it quits, once the workspace is closed, the core backs up
the current state ("before restore") and puts the chosen backup in place
of `workspace.db`; the app then opens on it. A backup also opens a
workspace whose database is missing (`MissingDatabase::restore_backup`).

## A crash

```mermaid
flowchart TB
    subgraph RUN["While the app runs"]
        A["Changes saved every second<br/>into workspace.db-wal"]
        P["A panic"] --> L["app_log: message and backtrace<br/>written to atelier.log,<br/>a 'crashed' mark left next to it"]
        K["Killed (SIGKILL, power cut…)"] --> N["nothing runs any more"]
    end

    subgraph AFTER["What stays on the disk"]
        F["workspace.db + -wal + -shm<br/>keys · workspace.lock"]
        LOCK["the OS lock on workspace.lock<br/>is released with the process"]
    end

    subgraph NEXT["Next launch"]
        O["open_workspace_folder:<br/>the lock is free"] --> R["SQLite replays the write-ahead log:<br/>the database is exactly the last save"]
        R --> M{"'crashed' mark?"}
        M -->|yes| NOTICE["the editor says the app<br/>closed unexpectedly"]
        M -->|no| OK["opens normally"]
    end

    RUN --> AFTER --> NEXT
```

What a crash can lose: the changes made since the last save, that is at
most a second or so of typing (five seconds during a long burst). What it
cannot do, checked by `atelier-core/tests/crash.rs`: leave a half-written
save, a damaged file, a half import, or a lock that keeps the workspace
closed.

## Where things are on disk

| What | macOS | Linux |
|---|---|---|
| Workspace folder | `~/Library/Application Support/Atelier/workspaces/<id>/` | `~/.local/share/atelier/workspaces/<id>/` |
| Backups | `~/Library/Application Support/Atelier/backups/<id>/` | `~/.local/share/atelier/backups/<id>/` |
| Log | `~/Library/Logs/Atelier/atelier.log` | `~/.local/state/atelier/atelier.log` |

These are the folders of an official build. Every other build (`cargo
run`, the tests) uses "Atelier Dev" (`atelier-dev` on Linux) instead
([ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md)).
