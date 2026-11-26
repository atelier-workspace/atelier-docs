# Where we are

> [Home](../README.md) › [Roadmap](README.md)

Last updated **2026-11-25**. Read this first to pick the work up again, in a
new conversation or on another computer.

## Resuming

- **Repositories**: `atelier-core`, `atelier-desktop` and `atelier-docs`,
  cloned side by side, all on branch **`proto`**. The working rules are in
  [`CLAUDE.md`](../CLAUDE.md).
- **Not pushed yet** on 2026-11-24: the commits made since 2026-11-23 (icons,
  tree drag and drop and keyboard, covers, hover trail, deleting sub-pages).
  Check with `git status -sb` in each repository, and push before working on
  another computer.
- **Checks**: `scripts/check.sh` in each repository, before every commit.
- **Running the app** on a throwaway workspace:
  `cargo run -- --workspace /tmp/atelier-test --insecure-dev-keys` in
  `atelier-desktop`.
- **Saved formats**: page format **7**, database layout **6**. Workspaces
  made by earlier versions are refused (ADR 0009, no migrations before the
  first release): create a new one.

## Done recently

| Date | What | Where |
|---|---|---|
| 2026-11-20 | Text styles, Markdown shortcuts, web links, a font per block, page mentions and backlinks, inline equations | [ADR 0013](../adr/0013-text-styles-mentions.md) |
| 2026-11-22 | Inter's italics; dates in the text (`@tomorrow`, `@dec 25 at 5pm`) and the date panel | [ADR 0014](../adr/0014-dates-and-reminders.md) |
| 2026-11-22 | Settings panel (Cmd+,), workspace settings, default reminder time | ADR 0014 |
| 2026-11-23 | Sidebar hidden, floating or pinned, with the paper material; paper color per device; new fonts | [ADR 0015](../adr/0015-sidebar-hidden-floating-pinned.md), [ADR 0016](../adr/0016-device-preferences.md) |
| 2026-11-23 | Page icons: emoji or Ionicons symbol, picker with categories and a forgiving English and French search, one picker for the whole app | [ADR 0017](../adr/0017-page-icons-and-covers.md) |
| 2026-11-23 | Sidebar tree: drag and drop (before, inside, after); keyboard (arrows, Enter, Cmd+C, Cmd+V, Cmd+D); copying a page with its sub-pages | ADR 0015 |
| 2026-11-24 | Covers: file dialog or dropped file (HEIC through `sips`), repositioning, never cropped, shown through the floating sidebar | ADR 0017 |
| 2026-11-26 | Cover picker with tabs (Pattern, Local, Link to come); dot grid and graph paper covers drawn by the app; page format 8 | ADR 0017 |
| 2026-11-24 | Image memory: only unsaved images in memory, one decoded cover, unused images removed at startup | ADR 0017 |
| 2026-11-24 | Hover trail on sidebar rows and links to sub-pages; top bar back above the page, without the fade | ADR 0015 |
| 2026-11-25 | Shift+Enter: a line break inside a block (every text block but the title may hold line breaks; pasting and code turned into text work as before); pages reordered in the floating sidebar too (it passes the mouse moves on) | `Page::insert_line_break` (core), `sidebar.rs` |
| 2026-11-25 | "Mono" block font, drawn in Lilex (already shipped for code); `BlockFont::Mono` added last, so saved pages still read | `BlockFont` (core), `theme::block_font_family` |
| 2026-11-25 | Polish: the cursor blinks with fades and glides to another block; inline code has an inside and an outside at its edges (Left/Right cross them, the cursor takes the code's color inside); the equation field keeps what was typed when left and reopens when the arrows reach an equation; the ⋮⋮ handle covers its block, dots centered; "Delete" and "Move to Bin" turn red; macOS window buttons on whole points | `caret_motion.rs`, `code_edges.rs`, `equation_editor.rs` |
| 2026-11-25 | Toward V0.1: Cmd+K search of page titles (Cmd+K still edits links on selected text), "Move to" and "Rename" in the page menu, the workspace's name renamed in place; favorites, notifications and the unbuilt menu entries hidden; "Move to Bin" red under the mouse | [ADR 0018](../adr/0018-search-palette-and-workspace-name.md) |
| 2026-11-24 | Links to sub-pages: Duplicate copies the sub-page, Delete or Backspace sends it to the trash; selected blocks come before the sidebar for Cmd+C/V/D | [ADR 0011](../adr/0011-trash.md) |

## Next projects

In the order proposed; Alexandre picks.

1. **Check on screen** what the tests can't: the hover trail, the cover's
   blur under the floating sidebar, the top bar's rounded corners.
2. **Reminders** (step 5b-2, designed, paused on 2026-11-23): `@remind me…`,
   a "Remind me" toggle in the date panel, colors, the reminders index. Then
   notifications and an "Upcoming" view (5c). See ADR 0014.
3. **The cover picker's "Link" tab** (needs an HTTP library: a dependency
   to choose), later a gallery; say which format and size suit a cover.
4. **Compressing images in the app** with the system's tools
   ([big plus 13](../product/features/big-pluses.fr.md)).
5. **Rendering equations** as formulas (a renderer to choose); they show as
   LaTeX source today.
6. **Searching the pages' content** (FTS5, phase 3) in the Cmd+K palette,
   which only searches titles for now; then favorites in the core (their
   row is hidden until then).
7. **Importing and exporting settings** as JSON or TOML.
8. The remaining steps of [phase 2](phase-2-databases.md) (database views)
   and [phase 1](phase-1-core-and-editor.md) (media blocks, command
   registry).

## Set aside

- A paper top bar (tried, then dropped on 2026-11-24).
- Covers through the paper on systems other than macOS (needs a way to
  shrink an image without `sips`).
- Tables showing through the floating sidebar.

## To watch

- Line breaks of Shift+Enter are written to Markdown as plain line
  breaks: read back, each line becomes its own block.

- A jump of the page on Enter was seen once a cover was added; it is fixed,
  but no test reproduces it: watch for it.
- An image replaced or removed stays in the database until the next launch.
- The page re-lays out during the sidebar's pin animation: not measured on
  very long pages yet.
