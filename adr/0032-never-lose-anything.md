# ADR 0032: Never lose anything: backups and exports

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Revised by**: [ADR 0064](0064-exporting-databases-for-obsidian-bases.md) (a `.base` file per database, callouts, dates); [ADR 0090](0090-the-look-of-the-html-export.md) (the HTML export's look: blocks as a tree, views drawn in the page).
- **Builds on**: [ADR 0003](0003-encrypted-local-database.md) (one
  encrypted database), [ADR 0007](0007-saving-pages.md) (the key computed
  from the recovery phrase, "Export a backup"),
  [ADR 0009](0009-no-migrations-before-first-release.md) (no migrations),
  [ADR 0026](0026-crash-safety.md) (crash safety, the write-ahead log).
- **Implementation**: done on 2026-11-29.
  - `atelier-core`: `storage/backup.rs` (`BackupSource`, `BackupFolder`,
    `restore_backup`, `inspect_backup`), `MissingDatabase::restore_backup`
    (`storage/folder.rs`), `Workspace::backup_source`; `export/` (`ExportJob`,
    `plan.rs` for the paths and links, `markdown_files.rs`, `html_files.rs`,
    `values.rs` for the cells and CSV); `markdown.rs` writes through a
    `MarkdownLinks` trait (the clipboard's titles, or an export's links).
  - `atelier-desktop`: `editor/backups.rs`, `editor/export_screen.rs`, the
    Settings panel's "Export" and "Backups" rows (`editor/settings.rs`),
    "Export…" in the page menu and the cards' menu, "Restore from a
    backup…" on the missing pages screen (`key_screens.rs`), the restart
    arguments (`main.rs`).

## Context

Item 6 of the road to the v0: never lose anything. Crash safety was
tested on 2026-11-29 (ADR 0026). Two things remained:

1. **Backups**: an encrypted file that the recovery phrase opens anywhere,
   made regularly, kept on a limited number of versions, and a way to
   restore one.
2. **Exports**: Markdown (databases as CSV) and static HTML, readable
   without Atelier, with the images and files decrypted, and the links
   between documents working.

Since ADR 0017, images and files live inside `workspace.db` (the `assets`
table): the whole workspace is one SQLCipher file.

## Options

### What a backup is

- **A. A copy of `workspace.db`, with the same key** (chosen). The key
  comes from the recovery phrase, so the phrase alone opens the backup on
  any computer. Renamed `workspace.db` in an empty folder, a backup is a
  workspace whose keys file is missing: the app already asks for the
  phrase there (ADR 0007). Restoring by hand works without the app.
- B. An archive of our own (header, then the database). Could carry a
  readable date or the workspace's id, but a new format to keep, for
  nothing a file name doesn't already say.
- C. A Markdown export as backup. Loses what Markdown can't say
  (underline, views, positions on a whiteboard), and isn't encrypted.

### How the copy is made

- **A. `sqlcipher_export`** through a separate connection, in one read
  transaction (chosen). The app already uses it to encrypt an old plain
  database. It reads one saved state while the app goes on saving (the
  write-ahead log), writes a compact file, and copies the FTS5 search
  index too (tested).
- B. SQLite's online backup API (rusqlite's `backup` feature): copies the
  file page by page, free pages included. Works as well; one more feature
  to enable for no gain.
- C. Copying the file: wrong while the app runs (the latest saves are in
  `workspace.db-wal`).

### When, where, how many

- Where: **`<app data>/backups/<workspace id>/`** (chosen), outside the
  workspace's folder, so it survives a damaged or deleted workspace
  folder; Time Machine backs it up too. Another folder (an external drive,
  iCloud Drive) can come later as a setting: a backup is written whole,
  then renamed, so a synced folder never sees half of one.
- When: **a check 20 s after opening, then every hour**; a backup is
  made if there is none, or if the last one is a day old **and the
  workspace was saved since**. Plus "Back up now".
- How many (chosen): **the newest backup of each of the last 7 days, 4
  weeks and 6 months that have one** (17 files at most). Counted in
  periods that have a backup, not in calendar days, so a holiday away
  from the computer doesn't empty the folder. Rejected: "the 10 latest"
  (simpler, but a month of daily work pushes out everything older).
  Each backup is the size of the workspace, images included: with 500 MB
  of images, 17 backups take up to 8.5 GB. To watch.

### Restoring

- **Never destroys**: the workspace as it is goes into a "before restore"
  backup first (never pruned), so a restore can be undone by restoring it.
- **The workspace must be closed**: `restore_backup` takes the folder's
  lock and refuses while an app holds it. The app restarts to restore
  (GPUI's `restart`, with the same command-line arguments): while it
  quits, once the workspace is closed, it restores; then it opens on the
  restored workspace. Rejected: swapping the workspace inside the running
  editor (every view, cache and undo step refers to the old one).
- A backup of another workspace, of another layout version (ADR 0009) or
  damaged is refused before anything changes.

### Exports

- **Markdown, compatible with Obsidian** (the open question, answered):
  standard links with relative, percent-encoded paths
  (`[Temples](Trip%20to%20Kyoto/Temples.md)`), which Obsidian, GitHub
  and every editor follow, rather than Obsidian's `[[wikilinks]]`; a YAML
  front matter for the icon, the cover and a row's property values
  (Obsidian's "properties"); equations as `$…$` and `$$…$$`; a line break
  inside a block as `<br>`; an empty line between blocks (but list items),
  so readers don't join paragraphs.
- **A database**: its file shows the first view as a Markdown table (its
  rows, order and shown properties) and links to a **CSV file** with every
  row and property in the database's order: UTF-8 **with a byte order
  mark** (Excel and Numbers then read accents right), CRLF, quoted fields
  (RFC 4180). Numbers raw in CSV, in their display format in the tables.
  Created and last edited times are left out (not kept yet).
- **HTML**: one page per document, an `index.html`, one `style.css`, no
  script and nothing fetched from the network. Blocks are one element
  each, indented by a CSS variable. Equations keep their LaTeX source (the
  renderer is in the app). Only web and mail links become links.
- **A whiteboard**: links to its cards' documents (a list in Markdown, the
  cards where they are in HTML).
- **Paths**: a document's file is named after its title (cleaned up, no
  `/ \ : * ? " < > |`, no leading dot, 80 characters at most, "2", "3"…
  for names already taken, ignoring case); what it holds goes in the
  folder of the same name; images and files in `attachments/`.
- **Links**: mentions, sub-pages, database view blocks and rows become
  relative links; a document left out of the export stays as its
  `@title`. A database made in a page goes with that page.
- **The Bin is never exported.**
- **What leaves encrypted storage**: everything in the export, in clear.
  The export window says so in red before anything is written: "Exported
  files are not encrypted: anyone who can open this folder can read
  them." An export can't go inside the workspace's folder.
- **Whole or nothing**: the export is written into a hidden
  `.<name>.exporting` folder next to the destination, renamed at the end;
  stopping it removes it. A destination that holds anything is refused.
- **A little at a time**: `ExportJob::work` writes documents until a
  deadline (8 ms per frame in the app), like the import (ADR 0024).

### Dependencies

None added. CSV, HTML escaping and paths take a few dozen tested lines;
the copy uses SQLCipher's own `sqlcipher_export`; times use `jiff`,
already there. A `csv` dev-dependency was considered to check our CSV with
another reader: the expected files are compared byte for byte instead.

## Decision

As chosen above. In short:

| | |
|---|---|
| Backup | `Atelier 2026-11-29 14-30-05.atelierbackup`: `workspace.db` copied with `sqlcipher_export`, same key, checked (`integrity_check`, layout, workspace id, document count), forced to the disk, then renamed |
| Where | `<app data>/backups/<workspace id>/` |
| When | 20 s after opening, then hourly: if none, or the last is a day old and the workspace changed; "Back up now" |
| Kept | newest of each of the last 7 days, 4 weeks, 6 months; "before restore" backups always |
| Restore | Settings › Backups (or a file), confirmed, the app restarts; also from the missing pages screen |
| Export | Markdown + CSV, or HTML; a page, the selected cards, or the workspace; attachments decrypted; relative links |

## Consequences

- Tests: unit tests for names, rotation, links, CSV, YAML and HTML;
  property tests (a backup then a restore gives back the same workspace,
  images included; a page exported to Markdown reads back the same; any
  workspace exported keeps every document, every attachment byte for
  byte, and no link leads nowhere); integration tests (`tests/backup.rs`,
  `tests/export.rs`); two crash tests (killed while backing up: every
  named backup is whole; killed while restoring: the workspace is one of
  the backups, whole); UI tests for the export window, the progress, the
  backups and a restore.
- A restore needs a restart. If it fails while quitting, the workspace
  stays as it was and the error is in the log (not shown on the next
  launch yet).
- Opening a backup **on a new computer** from the app is not built: the
  backup renamed `workspace.db` in a workspace folder works (the app asks
  for the phrase). A "Open a backup" choice on the first launch is for
  later, with choosing among several workspaces.
- `Workspace::backup_source` gives the database's path and key: only the
  core and the app's backups use it.
- The backups take disk space (see above); a setting for their folder and
  their number can come later.
