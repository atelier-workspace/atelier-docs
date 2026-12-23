# Where we are

> [Home](../README.md) › [Roadmap](README.md)

Last updated **2026-12-23**. Read this first to pick the work up again, in
a new conversation or on another computer. What was already built, and
when, is in [the history](history.md); the words are defined in the
[glossary](../glossary.md).

## Resuming

- **Repositories**: `atelier-core`, `atelier-desktop`, `atelier-docs` and
  `atelier-website` (and, for the iPad, `atelier-ipad`, a private
  repository for now), in the GitHub organisation `atelier-workspace`
  (renamed on 2026-12-09), cloned side by side, all on branch **`proto`**
  (private notes: `atelier-thoughts`, on `main` only). The working rules are in
  [`CLAUDE.md`](../CLAUDE.md). Check that everything is pushed with
  `git status -sb` in each repository before working on another computer.
- **Checks**: `scripts/check.sh` in each repository, before every commit
  (in `atelier-docs` it checks the links).
- **Running the app** on a throwaway workspace, in `atelier-desktop`:
  `cargo run -- --workspace /tmp/atelier-test --insecure-dev-keys`.
  Without `--workspace`, a build that isn't official uses "Atelier Dev",
  never the installed app's folder (ADR 0039).
- **Saved formats** (ADR 0009: no migrations before the first release,
  layouts before 11 are refused, create a new one; from layout 11 (0.0.6)
  on, older versions are upgraded when the workspace opens, ADR 0037 and
  0055):

  | What | Version | Where |
  |---|---|---|
  | Page | 18 | `PAGE_FORMAT_VERSION`, `storage/format.rs` |
  | Whiteboard | 4 | `WHITEBOARD_FORMAT_VERSION` |
  | Property values | 3 | `PROPERTY_VALUES_FORMAT_VERSION` |
  | Database layout | 26 | `SCHEMA_VERSION`, `storage/sqlite.rs` |
  | Favourites | 1 | `FAVOURITES_FORMAT_VERSION`, `storage/sqlite.rs` |
  | Keys file | 2 | `KEYS_FORMAT_VERSION`, `crypto/keys_file.rs` |

- **Last release**: `v0.1.0` (2026-12-18), **the first release**: whiteboards,
  simple tables, whiteboard previews in pages, sync between devices on the
  local network, page history, linked images, the Atelier file. Made with
  `scripts/release.sh` in `atelier-desktop`, from `proto` and without a
  freeze ([ADR 0092](../adr/0092-0-1-0-without-a-freeze.md)), like the
  test releases before it (`v0.0.4` to `v0.0.9`); the installed apps
  update themselves to it. (`0.0.10` was prepared, then released as
  `0.1.0`.)
- **Migrations from now on**
  ([ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)):
  the formats of the table above are those of `0.1.0`, and its golden
  workspace is in the core (`tests/fixtures/workspaces/v0.1.0/`). A change
  of a saved format now needs a migration step, never a refusal.
- **Release notes**
  ([ADR 0050](../adr/0050-release-notes.md)): one file per version in
  `atelier-desktop/release-notes/`, drafted by
  `scripts/release-notes.py draft X.Y.Z` and rewritten for the people who
  use the app; `release.sh` refuses a version without it.
- **Website** ([ADR 0040](../adr/0040-public-website.md)):
  `atelier-website`, served by GitHub Pages at
  `atelier-workspace.github.io/atelier-website`, with a release notes page
  read from `atelier-desktop` at build time; each release opens a pull
  request that updates it. Verified in Google Search Console (2026-12-10).
  It also serves `install.sh`, to install from a terminal with `curl`
  ([ADR 0066](../adr/0066-installing-from-a-terminal.md), built
  and published 2026-12-14, with `v0.0.8`).
- **Releases** follow [ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md):
  an open window on `proto`, then a freeze on a `release/vX.Y` branch with
  release candidates (`-rc.N`) and a week of daily use before the release.
  Since [ADR 0043](../adr/0043-official-versions-and-local-release-candidates.md)
  (2026-12-04), official versions are plain numbers (`0.0.4`), the app
  follows one update feed, and candidates are built and installed locally
  by `scripts/install-candidate.sh`, never published.
  `0.1.0` ended the [v0](v0.md) without a freeze
  ([ADR 0092](../adr/0092-0-1-0-without-a-freeze.md)): the first freeze
  is `0.2`. Decided, to build before it
  ([ADR 0111](../adr/0111-releases-through-a-pull-request.md)): `main`
  protected, and a pull request that publishes, described in
  [Making a release](../guide/making-a-release.md).

## Now

- **The iPad app is a working prototype**
  ([ADR 0093](../adr/0093-the-ipad-app.md)). `atelier-ipad` (Swift, private
  GitHub repository, branch `proto`) opens a sample
  workspace, draws with PencilKit, moves shapes with the ink on them,
  makes shapes, arrows, scenes and documents, with undo, tried on an iPad
  Air M1. Shapes are resized by their corners and sides, holding their
  proportions, and take a new form at its own proportions
  ([ADR 0098](../adr/0098-resizing-shapes-on-the-ipad.md)). It talks to
  the core only through the `atelier-ffi` crate, in `atelier-core`'s
  `proto` with the rest of the iPad's core work (strokes format 2,
  saved-format layouts 24 and 25, sticky notes as a shape form of their
  own, recognised shapes): **a workspace opened by a build of `proto` can
  no longer be opened by `0.1.0`**.
  **Sync with the iPad is built and merged into `proto`**
  ([ADR 0099](../adr/0099-sync-on-the-ipad.md)): the iPad joins a
  computer's workspace, and the desktop draws the iPad's ink and sticky
  notes. Tried once between an iPad Air M1 and a Mac, on a test workspace.
  **Pages open read-only**
  ([ADR 0100](../adr/0100-reading-pages-on-the-ipad.md)), and the app has
  its icon, a launch screen, version 0.1.0 and a smallest window size:
  checked in the simulator, installed on the iPad, not yet reviewed there.
  **Whiteboards have their menus**
  ([ADR 0107](../adr/0107-pictures-of-a-board-and-its-menus-on-the-ipad.md),
  checked in the simulator and tried on an iPad Air M1): a menu at the end of a
  lasso, colours, arrow routes, exports as PNG, PDF and SVG, Move To and
  Move to Bin, with the desktop's icons. **The text of an arrow has a
  font** on the iPad and the desktop
  ([ADR 0108](../adr/0108-a-font-for-the-text-of-an-arrow.md)); it raises
  the saved format, so the Mac and the iPad are updated together. Next
  there: aligning, "Collapse to page" (to design).
  Left: cutting the Wi-Fi for real, editing pages, databases (they open
  only on the desktop). The spikes behind it are archived in
  [research](../research/README.md).

- **One atelier across devices is built, not released**
  ([ADR 0110](../adr/0110-one-atelier-across-devices.md), with
  [ADR 0109](../adr/0109-several-workspaces-on-a-device.md) and
  [ADR 0105](../adr/0105-pairing-a-device-on-the-local-network.md)), on the
  desktop and the iPad: one recovery phrase for all the workspaces, a
  device paired with a code or with the phrase, workspaces that appear on
  every device and can be offloaded, deleted and restored, a phrase that
  can be shown, checked and changed. **All the devices are updated
  together**: an older Atelier doesn't sync with it and can't open what it
  converted. Tried between a Mac and the iPad simulator. Left: a review of
  the desktop's screens, the screens behind Touch ID, pairing with a code
  and deleting a workspace on a real iPad.
- **Whiteboards are built and merged into `proto`**
  ([ADR 0067](../adr/0067-elements-on-a-whiteboard.md),
  [ADR 0068](../adr/0068-strokes-on-a-whiteboard.md),
  [ADR 0069](../adr/0069-scenes-in-pages-and-arrows-that-snap.md)), tried
  once and improved (the capsule and the sidebar's pills,
  [ADR 0070](../adr/0070-what-floats-over-a-whiteboard.md) to
  [ADR 0077](../adr/0077-the-capsule-follows-the-tabs.md)), and so are
  **simple tables in pages**
  ([ADR 0074](../adr/0074-simple-tables-in-a-page.md)) and **whiteboard
  previews in pages** ([ADR 0078](../adr/0078-whiteboard-previews-in-pages.md),
  with their benchmark and budget). They are in `0.1.0`, which ends the
  [v0](v0.md); **next: the [v1](v1.md)**. Favourites are
  built ([ADR 0061](../adr/0061-favourite-documents.md)). The import report
  is now a page, with links to the blocks concerned
  ([ADR 0062](../adr/0062-the-import-report-as-a-page.md)). What follows is
  in the [v1](v1.md) and the [v2](v2.md).
- **Just merged into `proto`** (2026-12-23): the whiteboards'
  shorter toolbar with sticky notes and a menu of documents
  ([ADR 0101](../adr/0101-a-shorter-whiteboard-toolbar.md)), siblings
  ([ADR 0102](../adr/0102-a-sibling-from-a-dot.md)), the tablet mode
  ([ADR 0103](../adr/0103-a-tablet-mode-for-the-desktop-whiteboards.md)), a
  key for each tool, and the grain of the pencil and the flat tip of the
  highlighter ([ADR 0104](../adr/0104-grain-and-chisel-tip-inks.md)).
  The pen and the touch gestures still need a real graphics tablet and a
  real Linux touch screen.
- **Whiteboards, in short.** Built: shapes with text, free text, sections,
  arrows that follow what they join and snap to dots, simple tables,
  images, files, pages and databases shown by their content, drawing by
  hand with the mouse or the trackpad, scenes (linked from a page's `@`
  menu), previews of a board or a scene in a page, the options, the
  floating side panel. Left, in the [v1](v1.md): a canvas import that keeps
  arrows and groups, and the transitions of the
  [spec](../product/features/whiteboards.fr.md) that are not built yet.
  Not planned for now: editing a page on a board, the content of files
  other than images. In the [v2](v2.md): handwriting with a stylus on the
  iPad.
- **Built (merged into `proto`): images from a web address**
  ([ADR 0080](../adr/0080-linked-images.md): page format 18, database
  layout 18, after the page history's 17; the URL block, link cards; also the cover's "Link" tab, and a pill with
  alignment, resizing, saving and details on images and files). Next: the page's "…" menu. The Mermaid block is set
  aside (see [what Atelier doesn't have](../product/features/not-planned.fr.md)).
- **Built: the Atelier file** ([ADR 0091](../adr/0091-the-atelier-file.md)),
  in 0.1.0: "Atelier" in the export window writes one `.atelier` file,
  and the import window's "Atelier" tab brings it back, here or in another
  workspace, with new ids. Later: opening a `.atelier` file from Finder,
  and a `.atelier` file per release in the core's fixtures from the first
  release.
- The crash test of upgrades
  (`a_process_killed_while_upgrading_leaves_the_workspace_old_or_new`)
  fails now and then, also without any change: its kills don't always
  fall both before and after the commit.
- Loose ends of what is built (signing, Linux checks, conditional
  colours…) are gathered in the v1's first focus, "finishing what exists".

- **Page history is built**, in 0.1.0
  ([ADR 0079](../adr/0079-page-history.md), layout 17). Versions of a page
  are kept when an editing session ends, with limits, and can be named;
  the history window lists them, previews one and restores it (as an undo
  step). Left: the page menu's "Page history" button calls
  `OpenPageHistory` once the menu exists; the history of databases and
  whiteboards; fewer automatic backups now that pages have their own
  history (a separate change); a comparison between two versions.

## Set aside

- A paper top bar (tried, then dropped on 2026-11-24).
- Covers through the paper on systems other than macOS (needs a way to
  shrink an image without `sips`).
- Tables showing through the floating sidebar.

## To watch

- Opening a board of 20,000 strokes takes 107 ms, above the 50 ms budget.
- A page with 12 previews of a big board (20,000 strokes) takes 216 MB, no
  late frame, against a 250 MB budget; the 150 MB budget at rest is still
  not met by a page with a big board
  ([performance](../architecture/performance.md)).
- Importing a canvas still leaves out its arrows and groups, though a board
  can now hold them.
- A page shown on a board shows its first 200 blocks, a gallery or a board
  its first 60 cards.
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
- Covers of a Notion import kept on the web are fetched by the app after
  the import, four at a time, framed as in Notion (its
  `object-position`); the notice names the pages whose cover couldn't be
  fetched, and the report notes a cover the export left out (tried on a
  real export of 74 pages, 2026-12-18: 67 of 69 web covers arrived, the 2
  others are refused by their servers). A failed cover is not kept for a
  later try.
- Linked images: a server name that answers with a public address to the
  app's check and a private one when the connection is made (DNS
  rebinding) is not stopped; it needs a resolver of our own in the HTTP
  client. A file from a link (`/file`) is not built.
- The import of a folder of notes ([ADR 0057](../adr/0057-importing-a-folder-of-markdown-notes.md))
  loses canvases' arrows and groups, and turns tables into lists; it was
  not measured on a very large vault. The page menu's two import lines
  open the file dialog directly, not the import window.
- The page re-lays out during the sidebar's pin animation: not measured on
  very long pages yet.
- Every frame walks every document for the open page's backlinks and the
  Bin's count: slow with 50,000 pages ([performance](../architecture/performance.md)).
