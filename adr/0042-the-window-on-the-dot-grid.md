# ADR 0042: The window on the dot grid

- **Status**: accepted (2026-12-04)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0015](0015-sidebar-hidden-floating-pinned.md) (the
  pinned sidebar's sizes), [ADR 0018](0018-search-palette-and-workspace-name.md)
  (the favourites row, shown as a placeholder).
- **Revised by**: [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)
  (the colour of the sheet, of the dots and of the page's outline),
  [ADR 0056](0056-tabs.md) (the search field's place and height),
  [ADR 0061](0061-favourite-documents.md) (the favourites row goes away:
  a "Favourites" list takes its place).
- **Implementation**: 2026-12-04, `theme.rs`, `editor/material.rs`,
  `editor/sidebar.rs`, `editor/sidebar_motion.rs` and
  `editor/workspace_name.rs` in the desktop app.

## Context

The app's background has always been dotted (a dot every 18 px), but
nothing lined up on the dots: the sidebar's rows had their own heights
(28, 42, 32…), the first dot sat 18 px from the corner, and the page's
container floated on a soft shadow. Alexandre redrew the home page in Figma
so that the window's parts follow the dots, with a lighter sidebar.

## Options

1. **Keep the sizes, move only the dots** to fit them. Few changes, but the
   rows don't fall on a common step, so the dots still can't line up with
   most of them.
2. **Lay the window out on the grid** (chosen): every height is one or two
   steps of 18 px, and every panel starts on a line of dots.

## Decision

- **The grid**: dots every 18 px, centred 9 px from the window's corner,
  over the whole window. With the 8 px inset of the panels, each panel starts
  on the top and left edges of a dot. The dots are a neutral grey (the text's
  colour at 19 %), which suits every paper colour; the sheet keeps its grain.
- **The page's container**: no shadow, a 1 px outline (`#CBD8DB`), corners
  of 8 px (the window's 16 px minus the 8 px inset, as macOS nests corners).
  Its top bar is 36 px tall, level with the sidebar's controls row.
- **The pinned sidebar**: 208 px wide, 8 px from the window like the page,
  no padding; the page starts at 224 px, on a line of dots. Top to bottom:
  controls (36), then half a step (9) and search (45, a larger target, which
  ends on a grid line), favourites (36), "Private" (18), page rows (32, 4
  apart, so one every 36), each part one step (18) apart, except "Private",
  which sits on its grid line and 11 px above its first page, to read as
  part of its list (so the pages start 7 px above the grid lines: Alexandre
  preferred the heading on the grid to the pages); at the bottom, the
  footer's icons (36) and the workspace (36), without a dividing line. Text
  is 14 px medium for page titles and search, 13 px for "Private"; 18 px
  icons sit 18 px apart, centred on columns of dots. The footer's buttons go settings, new
  page, new database, new whiteboard; the Bin stays at the far end.
- **The macOS window buttons** keep their system size: only their place can
  be set. The close button is centred on the second column of dots.
- **The floating sidebar** keeps its size (264 px, 16 px from the window,
  12 px of padding); only its rows' heights follow the pinned one.
- **The favourites row is shown as a placeholder**: four empty tiles that do
  nothing, so the layout is final before favourites exist in the core. This
  reverses the "hidden until they work" choice of ADR 0018 for this row only.
- **The sheet takes the paper's colour** the user picked in the Settings
  panel, under the grid and the pinned sidebar; the natural paper keeps the
  light grey.
- **The Ice paper** is set from the design (`#DFE8EA`, the middle of the
  `#E5ECEE` to `#D9E3E7` gradient) rather than mixed from its swatch, which
  stays `#7FA6BD`.

## Consequences

- No saved-format change and no new dependency.
- A sidebar row shows less text (a 208 px sidebar instead of 264 px): long
  titles are cut sooner.
- The first Figma draft used 12 px text, which looked too small in the app:
  Figma's pixels are macOS points, so sizes are judged with Figma at 100 %
  zoom, ideally over a screenshot of the app scaled to 50 %.
- The page's bottom edge and the footer follow the window's height, not the
  grid: a window can be any height.
- The empty tiles must become real favourites (roadmap, phase 3) before the
  v0 freeze, or go away again.
