# ADR 0015: A sidebar that hides, floats and pins

- **Status**: accepted (2026-11-23)
- **Extended by**: [ADR 0029](0029-dragging-documents-to-and-from-the-tree.md) (dragging documents to and from the tree).
- **Revised by**: [ADR 0042](0042-the-window-on-the-dot-grid.md) (the pinned sidebar on the dot grid).
- **Deciders**: Alexandre, Claude
- **Implementation**: `sidebar_motion.rs` and `material.rs` in the desktop
  app. Prototypes and the Figma material cards are kept outside the
  repositories, in `design-protos/` and the Figma file.

## Context

Atelier should feel like Notion, with the calm of Arc and Zen: the page gets
the whole window when the sidebar isn't needed. Two questions:

1. What the sidebar does to the page when it appears.
2. How it looks while floating, knowing that GPUI can't blur what is drawn
   under an element (it only blurs the desktop behind the window).

## Options

**Motion**

1. **Always push the page**: a hover that is often accidental would move
   the text being read.
2. **Always float**: the sidebar would keep covering the page while working
   with it.
3. **Both, by intent**: a hover floats over the page, Cmd+S pins it and the
   page makes room.

**Material**

1. **A real backdrop blur**: needs changing GPUI's renderer on each system,
   and maintaining our own copy of GPUI.
2. **A simulated frost**: each line of text under the panel is redrawn as a
   soft Gaussian smudge (GPUI's box shadow), under a tint, a light sheen, a
   fine grain, a bright edge and a two-level shadow.

## Decision

- **Motion, option 3.** The left 28 px of the window reveal the sidebar after
  30 ms; it closes 250 ms after the pointer leaves. Cmd+S (or Cmd+\\) pins it
  or hides it. A pressed button never opens it, and an open menu of the
  sidebar keeps it open. The spring (stiffness 350, damping 30) settles a few
  pixels past its place when floating, and never when pinned. The app opens
  with the sidebar pinned; the choice isn't remembered yet.
- **Floating panel**: 264 px wide, 16 px from the window, radius 8, inside
  the page's container (8 px from the window, radius 12), so the page's
  corners stay visible around it.
- **Content**, from the Figma component "Paper Mac" (2026-11-23): 12 px of
  padding; window controls (28 px), search (42), three favorites (45),
  "Private" (32), page rows (32, 4 apart), then the footer's icons and the
  workspace (42). Icons are Lucide's shapes (ISC license), shipped as SVG.
- **Kept from the old sidebar**: the pen creates a page, the sliders open the
  settings; a database icon and a trash icon were added to the footer so
  neither feature is lost. On a page with sub-pages, the fold arrow replaces
  the emoji while the pointer is over the row.
- **Unfolding a page** plays in two beats (300 ms): the rows below are pushed
  down first, then the sub-pages fade in. Folding plays it backward (200 ms),
  and a click midway reverses it from where it is.
- **Not built yet, drawn for the design**: search (Cmd+K still edits links),
  notifications, the workspace's name. The three favorites are the first
  three top-level pages until favorites exist in the core. *Update
  2026-11-25 ([ADR 0018](0018-search-palette-and-workspace-name.md)): search
  and the workspace's name work; favorites and notifications are hidden.*
- **Scrolling edges**: the sidebar's list fades at its top and bottom, so
  content seems to pass under them. GPUI has no real blur here: it is a soft
  gradient of the surface's color, shown only when something is hidden past
  that edge.
- **The macOS window buttons** are a single native set. They move with the
  sidebar, and when unpinning the growing page pushes them out of the window.
- **Material, option 2** (revised the same day, the flat panel lacked
  depth): "Paper Mac" (`#f1f4f5` at 82 %) over the softened text (7 px blur),
  1.8 % grain. The background is a sheet with dots every 22 px and 2 %
  grain. The grain is one seamless PNG shipped with the app, so no new
  dependency.

- **Reorganizing the tree** (added 2026-11-23): a row is dragged with plain
  mouse events, like blocks. The top quarter of a row means before it, the
  middle inside it (a folded page unfolds after 600 ms), the bottom quarter
  after it, or first inside it when it is unfolded. The core decides what is
  allowed (`Workspace::can_move_page`): never into itself or its sub-pages,
  never in or out of a database's rows, never in the trash. A sub-page's
  place is its page block's place in its parent, so the block moves with its
  id, as one undo step.

- **The keyboard in the tree** (added 2026-11-23): a click on a row makes it
  active, with a thin outline. The arrows then walk the tree, Enter goes to
  the page, and Cmd+C, Cmd+V and Cmd+D copy, paste and duplicate the page
  with its sub-pages. Revised 2026-11-24: those three shortcuts act on the
  tree only while the mouse is over the sidebar and no block of the page is
  selected; selected blocks always come first. Hovering alone never makes a
  row active. Any move
  of the page's cursor (typing, a click) gives the keyboard back, and Cmd+V
  goes to the page unless the clipboard holds a page copied here. A copy has
  new ids, is titled "… (copy)", and its internal mentions follow it.

- **The top bar** (revised 2026-11-24) sits above the page, opaque, and the
  page scrolls under its edge without any fade. Two other versions were
  tried the same day and dropped: a top bar turning to paper as the page
  scrolls under it, then a top bar floating over the page. Floating it made
  a cover reach the page container's rounded corners, which GPUI clips
  square, and corner patches painted over them did not look right. Every
  setting of the paper (tint, opacity, blur, grain, smudges, emoji glow,
  sheen) lives in one section of `theme.rs`, "The paper material".

This revises the rule of `product/design.fr.md` about animations without any
bounce: the sidebar's light settle was chosen by testing it.

## Consequences

- Text, links to sub-pages and emoji show through the floating sidebar as
  soft patches. GPUI doesn't give an emoji's pixels, so its color comes from
  a table of common emoji and a color per Unicode family. Tables don't show
  yet.
- Covers show through the floating sidebar (2026-11-24): macOS's `sips`
  makes a copy of the image 80 px wide, and the paper stretches it over where
  the cover is; GPUI's smooth scaling turns it into a blur close to the
  text's. Its top and bottom edges melt into the paper instead of stopping
  sharply, across the edge (half inside, half outside), so the cover keeps
  its true size under the paper. Elsewhere than macOS, the cover doesn't
  show through yet. It is only drawn where the cover really shows: its
  frame, inside the page.
- GPUI clips children to rectangles: inside a rounded panel, what the paper
  paints (image, grain) rounds its own corners (`PaperCorners`). The page's
  container starts with the top bar, so nothing of the page reaches its top
  corners.
- Absolute layers need `top: 0` and `left: 0`: without them, Taffy (GPUI's
  layout) places them after the content in the flow, not over it. A test
  checks that the cover's image and frame are where the paper expects
  them.
- Moving the page's edge re-lays out the page during the pin animation. It
  has not been measured on very long pages yet.
- Final paddings and radii will come from the Figma material cards.
