# ADR 0104: Grain for the pencil, a chisel tip for the highlighter

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-desktop`: `editor/whiteboard_textures.rs`,
  `whiteboard_ink.rs`, `whiteboard_strokes.rs` (branch
  `feat/whiteboard-inks`).

## Context

On the iPad, PencilKit draws a pencil with the grain of the paper and a
highlighter with a flat tip. The desktop drew the same strokes as plain
lines, and its own pencil ([ADR 0103](0103-a-tablet-mode-for-the-desktop-whiteboards.md))
was a grey pen, in the tablet mode only.

GPUI draws paths as triangles of one colour. It has no texture along a path,
no shader of our own, and no "multiply" blending.

## Options

1. **A picture of each stroke**, drawn by us and shown as an image. Any
   texture is possible, but it blurs when zooming, and costs memory for each
   stroke and zoom.
2. **Our own shader** in a fork of GPUI, one per system. The best look, and a
   fork to maintain.
3. **More triangles**: the grain is made of small specks, the flat tip of the
   surface it sweeps. Sharp at every zoom, nothing changes in GPUI. Chosen.

## Decision

- **Pencil** (and the crayon of the iPad): a thin see-through core, and
  specks scattered over the width of the line. They overlap, so the ink is
  darker where they are dense. Pressing harder gives a wider core and more
  specks. Their places are computed from the place along the line: the grain
  doesn't move while drawing or zooming.
- **Highlighter**: the surface swept by a flat nib, leaning a little, as one
  shape: a line that crosses itself is no darker there. Its colours are
  brighter than the pen's, in light and in dark mode.
- **The pencil joins the ordinary toolbar** (Shift+P), next to the pen.
- **Limits, for speed**: the grain shows from half size up; past about
  40,000 specks in sight, every pencil is drawn as a plain line. A
  highlighter's line is followed less closely when it is very long, then
  drawn with a round tip.
- Nothing changes in the saved format: strokes already drawn, here or on the
  iPad, get the new look.

## Consequences

- It is close to PencilKit, not the same: the grain belongs to the line, not
  to the paper, so two strokes over each other don't share their hollows.
- Without "multiply", the highlighter lightens a dark text under it a
  little.
- Measured in a release build: a pencil line of 1,000 points takes about
  1 ms to work out, a highlighter's about 3 ms.
