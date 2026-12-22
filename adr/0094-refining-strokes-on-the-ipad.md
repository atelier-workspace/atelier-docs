# ADR 0094: Refining strokes on the iPad: arrows, lines and waves

- **Status**: accepted (2026-12-20)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0093](0093-the-ipad-app.md) (the iPad app, "hold the
  pen at the end of a stroke" to perfect a shape),
  [ADR 0005](0005-undo-with-page-snapshots.md) (undo by snapshots).

## Context

Holding the pen at the end of a closed drawing turns it into a real shape
(`recognise_shape`, ADR 0093). Open drawings are left alone: an arrow, a
straight or gently curved line, a wavy line. Alexandre's reference sketch
shows arrows with open "V" heads of several sizes, a bold head and a
filled triangle head, a hand-drawn wavy line with several bumps, and a long
slightly curved line.

The core's `Connector` only knows `start_arrow` / `end_arrow` booleans: it
has no filled or open head. Connector rules are postponed (lot B).

## Options considered

1. **Refined arrows become connectors.** They would join elements, but
   the connector has no head style and its rules are not settled.
   Rejected for now.
2. **Refined strokes stay ink strokes.** Same as perfected shapes drawn as
   a drawing; no new saved format. **Chosen.**
3. **Refine on the Swift side.** Rejected: the geometry must be tested and
   shared with the desktop (ADR 0002, ADR 0093).

## Decision

1. **The geometry lives in the core**, in a new module
   `whiteboard/refine.rs`, exposed by `atelier-ffi`:
   - `classify_stroke(points)` gives `Arrow`, `Wave`, `Line` or `Other`.
     Closed drawings stay `recognise_shape`'s business and are tried first,
     so nothing regresses. `Other` (a word, a scribble) is never changed.
   - `refine_stroke(points)` gives the clean polyline (a point about every
     2 units) and, for an arrow, its head: **open** (a "V") or **filled**
     (a closed triangle), with a size that follows what was drawn.
   - `wave_path(start, end, bumps, amplitude)`, a pure and fast function
     for the live preview.
2. **Arrows**: holding the pen refines at once. A setting "auto-refine
   arrows" (**off by default**, a handwritten "→" must not be tidied by
   surprise) refines on lift, with a stricter confidence. The head keeps
   its look: open stays open, filled stays filled.
3. **Lines and waves are never auto-refined.** Only a hold does. On a
   wave, once held, dragging the pen horizontally changes the number of
   bumps and dragging vertically the amplitude, with a live preview;
   lifting commits. A slightly curved line keeps its curve.
4. **A refined arrow is an ink stroke**, not a connector. An open head is
   part of one stroke (shaft, barb, back to the tip, barb); a filled head
   is hatched with a tight zig-zag inside the triangle (to be checked on
   the iPad; fall back to a thick outline if it looks uneven).
5. **One undo step.** As for a perfected shape, the original stroke is
   cancelled before it is saved, so only the clean stroke exists.
6. **Budget**: classification and refinement under 3 ms in release (at
   most 128 resampled points), a wave preview under 1 ms per move,
   enforced by a `criterion` benchmark.
7. **Tests**: examples drawn from the sketch (invented data), and
   `proptest` invariants: never panics on finite input; finite output;
   start and tip stay close to the original; classification is invariant
   under translation, rotation and scale; refining twice gives the same
   kind; a wave's bumps and amplitude only grow with their parameters;
   closed shapes are recognised as before.

## Consequences

- No saved-format change. The desktop sees refined strokes as ordinary
  strokes.
- A filled head is a hatching, so it depends on the ink's width.
- When connector rules come (lot B), a refined arrow could be offered as a
  connector; connectors will first need a head style.
- Work in small steps: core (tests first), then `atelier-ffi`, then Swift.

## Implementation (2026-12-22)

Built in `atelier-core` (`whiteboard/refine.rs` and `refine/`),
`atelier-ffi` (`refine_stroke`, `wave_line`) and `atelier-ipad`. Where it
differs from the decision above:

- **Arrows are recognised only when drawn in one stroke** (Alexandre's
  choice, 2026-12-22).
- **A wave needs at least three bumps**: with two it cannot be told from
  an "S". With three, its end bumps must be nearly whole, so that a bowed
  line is not taken for a wave.
- **A wave drawn from a crest** keeps its number of bumps but starts again
  from its middle line.
- **Strokes are not resampled to 128 points**: on 2,000 points, refining
  takes under 0.05 ms and redrawing a wave about 0.003 ms on a development
  Mac (`cargo bench --bench refine`).
- **A wave is redrawn** sideways by one bump every 40 points of the
  screen, and as much taller or flatter as the pen goes up or down.
- **Arrows are recognised by what they look like**, not by the order they
  are traced in (Alexandre, 2026-12-22): the ink and a model of the arrow
  must cover each other. It replaces the earlier rules on turns and on the
  pen coming back to the tip.
