# ADR 0106: A changed copy of `font-kit`, for whole letters on macOS

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-desktop`: `vendor/font-kit/`, `[patch]` in
  `Cargo.toml`, `tests/glyph_bounds.rs`.

## Context

On macOS, the edges of big letters were cut off: the left of a ":" or both
sides of a "0" in a title.

San Francisco, the system's font, has another drawing for each size: small
text has wider, more open letters. GPUI draws a letter in a small picture of
its own, whose size it asks `font-kit` for. `font-kit` measured the letter at
16 points, whatever the size it is drawn at. For a bold ":" at 30 points on
a Retina screen, the drawing starts almost 3 pixels before the picture does,
and GPUI only keeps 1 pixel of margin.

Zed fixed a part of it in 2026 (that margin, see
[the GPUI evaluation](../research/gpui-evaluation.md)); the version of
`font-kit` on its main branch still measures at 16 points.

## Options

1. **Inter on macOS too.** It has no such axis, so nothing is cut. It
   changes the look of the whole app on the Mac.
2. **A changed copy of GPUI**, with a larger margin. Many crates to keep,
   and a margin that is a guess: the gap grows with the size of the text.
3. **A changed copy of `font-kit`**, which measures the letter at its own
   size. One small crate, a few lines. Chosen.

## Decision

`vendor/font-kit/` holds the commit GPUI asks for, with that one change, and
Cargo uses it instead of the original (`[patch]`). `vendor/README.md` says
what was changed and what to do when GPUI is updated.

## Consequences

- Letters are whole at every size, on boards too, whatever the zoom.
- A letter is measured once for each size, as before: GPUI keeps the result.
- Updating GPUI asks for one more check: whether `font-kit` has the fix.
- Linux and Windows measure their fonts another way: nothing changes there.
