# ADR 0077: The capsule follows the tabs, pills with room and matching corners

- **Status**: accepted (2026-12-15)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0076](0076-sidebar-pills-cut-out-of-the-whiteboard.md),
  whose "The capsule is level with the search" and the rise of its pills it
  revises.
- **Implementation**: built on 2026-12-15, on `feat/table-block`.
  `atelier-desktop`: `editor/whiteboard_top_bar.rs`,
  `editor/sidebar_pills.rs`, `editor/sidebar.rs`, `editor/favourites.rs`.

## Context

In use: without tabs, the capsule stayed down at the search's level, far
from the top. The search pill sat 1.5 points above the field it was over a
page, so it looked a different size, and higher than the capsule. The
documents' pill had little room above "Favourites" and under the last row,
and the rows' highlights kept their small rounding inside its larger one.

## Decisions

- **The capsule follows the tabs.** With tabs, it sits right under them,
  level with the sidebar's search and as tall (36 points). Without tabs,
  it takes their place at the top, whether the sidebar is pinned or
  hidden. It moves with the tab bar as it comes and goes.
- **A pill rises only while it lifts.** It rises by 1.5 points halfway,
  then settles back: at rest, the search pill is exactly the field it was
  over a page, and in line with the capsule.
- **More room in the documents' pill**: 10 points above the first row (the
  pill reaches up towards the search), 8 under the last.
- **Concentric corners.** On a pill, the rows' highlights (and the
  headings', and the keyboard's outline) are rounded by the pill's radius
  less the room between them (12 − 4 = 8 points), so the two curves run
  side by side. They go back to their own rounding over a page.

## Consequences

- The capsule's place depends only on the tabs, not on the sidebar.
