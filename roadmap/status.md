# Where we are

> [Home](../README.md) › [Roadmap](README.md)

Last updated **2026-12-04**. Read this first to pick the work up again, in
a new conversation or on another computer. What was already built, and
when, is in [the history](history.md); the words are defined in the
[glossary](../glossary.md).

## Resuming

- **Repositories**: `atelier-core`, `atelier-desktop` and `atelier-docs`,
  cloned side by side, all on branch **`proto`**. The working rules are in
  [`CLAUDE.md`](../CLAUDE.md). Check that everything is pushed with
  `git status -sb` in each repository before working on another computer.
- **Checks**: `scripts/check.sh` in each repository, before every commit
  (in `atelier-docs` it checks the links).
- **Running the app** on a throwaway workspace, in `atelier-desktop`:
  `cargo run -- --workspace /tmp/atelier-test --insecure-dev-keys`.
  Without `--workspace`, a build that isn't official uses "Atelier Dev",
  never the installed app's folder (ADR 0039).
- **Saved formats** (ADR 0009: no migrations before the first release,
  older workspaces are refused, create a new one; from `v0.1.0-rc.1` on,
  older versions are upgraded when the workspace opens, ADR 0037):

  | What | Version | Where |
  |---|---|---|
  | Page | 16 | `PAGE_FORMAT_VERSION`, `storage/format.rs` |
  | Whiteboard | 1 | `WHITEBOARD_FORMAT_VERSION` |
  | Property values | 2 | `PROPERTY_VALUES_FORMAT_VERSION` |
  | Database layout | 11 | `SCHEMA_VERSION`, `storage/sqlite.rs` |
  | Keys file | 1 | `KEYS_FORMAT_VERSION`, `crypto/keys_file.rs` |

- **Last release**: `v0.0.4` (2026-12-04), made with `scripts/release.sh`
  in `atelier-desktop`; the installed apps update themselves to it.
  `proto` is at `0.0.5`, and Alexandre runs the local release candidate
  `0.0.5-rc.1`.
- **Releases** follow [ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md):
  an open window on `proto`, then a freeze on a `release/vX.Y` branch with
  release candidates (`-rc.N`) and a week of daily use before the release.
  Since [ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md)
  (2026-12-04), official versions are plain numbers (`0.0.4`), the app
  follows one update feed, and candidates are built and installed locally
  by `scripts/install-candidate.sh`, never published.
  The first freeze, `release/v0.1`, comes once favourites and reminders are in.

## Toward a usable v0

The v0 is the [phase 3](phase-3-mvp.md) milestone: a local, single-device
alpha used every day, with every "essential" feature of the
[product spec](../product/features/README.fr.md). Sync
([phase 4](phase-4-sync.md)) comes after it. Alexandre picks the order.

| # | Project | State |
|---|---|---|
| 1 | Databases: views, sorts, filters, Date, gallery, board, databases in pages ([phase 2](phase-2-databases.md)) | ✅ Done (2026-11-27, ADR 0023 on 2026-11-29). Left: conditional colours; the two open points of [ADR 0023](../adr/0023-data-sources-and-view-blocks.md) |
| 2 | Media: image and file blocks, equations drawn as formulas | ✅ Done (2026-11-27) |
| 3 | Omnisearch (titles, content, commands) | ✅ Done (2026-11-29, 2026-11-30) |
| 4 | **Favourites** in the core (their row in the sidebar shows empty tiles until then, [ADR 0042](../adr/0042-the-window-on-the-dot-grid.md)) | To do |
| 5 | **Reminders and tasks** (ADR 0014) | Reminders resumed on 2026-12-08 ([ADR 0054](../adr/0054-date-panel-and-reminders.md)): the date panel, end dates and reminders are done on `feat/date-reminders`, `@remind` and notifications to come. Tasks still paused |
| 6 | Never lose anything: crash safety, backups, exports | ✅ Done (2026-11-29). Left for later: opening a backup at the first launch on a new computer, choosing the backups' folder, PDF export |
| 7 | Comfort: command registry, tooltips, multi-block selection | ✅ Done (2026-11-30). Left: trying the Linux keyboard tables on a real keyboard |
| 8 | **Shipping the v0** | 🚧 Test releases exist (the last one `v0.0.4`: a disk image signed ad hoc and an AppImage, built by GitHub, and the update feed the installed apps follow). Left: a macOS app signed and notarised (which opens the way to Touch ID), a check of the Linux build on a real machine, a changelog, the saved formats settled for good, the end of the migration skeleton (built: the registry, the before-upgrade backups, opening that upgrades; the short screen and the failure screen, the notification card after an update, Settings › About with the workspace's versions, the crash test, the golden workspaces' test, their generator, and `scripts/release.sh` refusing a version without its golden workspace) and the first golden workspace, made at `v0.1.0` ([ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)), the read-only mode (built: the separate "Atelier Dev" data folder for builds that aren't official, the newer-workspace screen with "Restore the backup from before the update", the read-only mode itself with its bar, the controls that edit hidden in a read-only workspace) ([ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md)), the built-in updater and its signed feeds (built: the network module, the feed and its signatures, the swap of the app when it quits, Settings › Updates, the feeds in the release workflow, `scripts/serve-test-update.sh`; the official minisign keys, with the secret one in GitHub, the "Restart to update" card, "Update Atelier" on the newer-workspace screen and the read-only bar through the updater; left: the Linux path tried on a real AppImage) ([ADR 0038](../adr/0038-updating-the-app.md)); one update channel, plain official versions and local release candidates (`scripts/install-candidate.sh`, a third kind of build) ([ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md)), then a freeze with release candidates (ADR 0036) |
| 9 | Whiteboard skeleton ([ADR 0025](../adr/0025-whiteboard-skeleton.md)) | ✅ Done (2026-11-29) |
| 10 | "Collapse to page" ([ADR 0028](../adr/0028-collapse-to-page.md)) | ✅ Done (2026-11-29) |
| 11 | Dragging documents to and from the tree ([ADR 0029](../adr/0029-dragging-documents-to-and-from-the-tree.md)) | ✅ Done (2026-11-29) |
| 12 | The block menu from the keyboard ([ADR 0030](../adr/0030-block-menu-from-the-keyboard.md)) | ✅ Done (2026-11-29) |
| 13 | The app's icon (not final) | ✅ Done (2026-11-29) |
| 14 | Selecting cards on a whiteboard ([ADR 0031](../adr/0031-selecting-cards-on-a-whiteboard.md)) | ✅ Done (2026-11-29) |
| 15 | Trackpad gestures and haptic feedback ([ADR 0034](../adr/0034-trackpad-gestures-and-haptic-feedback.md), [ADR 0035](../adr/0035-a-softer-swipe.md)) | ✅ Done (2026-11-30). Left: the swipe on Linux (needs a small change to GPUI, see the big pluses); not yet felt on a real Force Touch trackpad |

What is left for the v0, in short: **favourites, reminders and tasks,
and shipping** (signing, changelog, formats settled).

### The paused project: reminders and tasks

Decided on 2026-11-29: **a task is a page**, with no object of its own;
**a reminder is a notification the app sends**. A design was proposed on
2026-11-30, then paused by Alexandre; nothing is coded. What was found:

- the Date property and dates in the text (`TextStyle::Date`) exist; a
  date has no reminder yet. `WorkspaceSettings` already holds the default
  reminder time;
- the proposal: a reminder carried by the date in the text (page format
  16, since format 15 holds the view settings of ADR 0051), a `dates` column in the index (database layout 11) copied from
  the way mentions are indexed, a "last checked" mark per device, a timer
  in the app with a catch-up at launch, and the "Upcoming" view;
- system notifications on macOS need a bundled `.app` (`cargo run` runs
  a bare program). Crates looked at: `notify-rust` (MIT/Apache, Linux),
  `objc2-user-notifications` (Zlib/Apache/MIT), `mac-notification-sys`
  (MIT/Apache); `user-notify` rejected (LGPL-3.0). None is approved yet.

## Outside the v0

Moved to the "big pluses" ([product spec](../product/features/big-pluses.fr.md)):
page metadata (dark mode came with the visual system of ADR 0044),
Windows, full whiteboards (strokes, tiles; they make sense with the
iPad), the cover picker's "Link" tab, compressing images in the app,
importing and exporting settings, the two-finger swipe on Linux.

## Set aside

- A paper top bar (tried, then dropped on 2026-11-24).
- Covers through the paper on systems other than macOS (needs a way to
  shrink an image without `sips`).
- Tables showing through the floating sidebar.

## To watch

- Backups take the workspace's size each (images included), up to 17 of
  them: watch the space they take (ADR 0032).
- A restore that fails while the app quits leaves the workspace as it
  was; the error is only in the log.
- Line breaks of Shift+Enter are copied to the clipboard's Markdown as
  plain line breaks: pasted back, each line becomes its own block. (Exports
  write them as `<br>`, ADR 0032.)
- A jump of the page on Enter was seen once a cover was added; it is fixed,
  but no test reproduces it.
- An image replaced or removed stays in the database until the app quits
  (ADR 0022).
- The page re-lays out during the sidebar's pin animation: not measured on
  very long pages yet.
- Every frame walks every document for the open page's backlinks and the
  Bin's count: slow with 50,000 pages ([performance](../architecture/performance.md)).
