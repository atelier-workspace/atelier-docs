> [Home](../../README.md) › [Research](../README.md)

> Archived on 2026-12-20 from the throwaway spike `atelier-pencilkit-spike`, whose folder was then removed. Its code, screenshots and measure logs are gone; the numbers below are what is kept. Decision: [ADR 0093](../../adr/0093-the-ipad-app.md).

# PencilKit spike: keep PencilKit, save every stroke in Atelier's format

Throwaway spike, December 2026. Nothing here is committed. It answers one
question:

> Can the iPad app keep PencilKit for all drawing, while every stroke is saved
> in an open Atelier format, extended so that nothing PencilKit makes is lost,
> and read back identically?

## Short answer

**Yes.** With the extended stroke format prototyped here (strokes format 2),
every stroke PencilKit made in the simulator was saved in the core, read back
through the saved bytes, rebuilt as a `PKStroke` and compared with the
original: same ids, same inks, same colours, same transforms, same order,
every point field equal bit for bit, and **0 differing pixels** when both
drawings are rendered by PencilKit. This held for all eight inks, free
colours with transparency, the bitmap and vector erasers, a lasso-style move,
undo/redo, a relaunch, and a change applied "from elsewhere".

One thing cannot be kept exactly, and it does not change a single pixel:
the cut-outs (masks) left by the **bitmap eraser while drawing** are finer
than what PencilKit itself accepts when a stroke is created. PencilKit rounds
a mask to 1/100 of a point when it builds a stroke, so the very first rebuild
moves mask points by at most ~0.005 pt; after that the mask is stable
(rebuilding again changes nothing). PencilKit's own file format
(`PKDrawing.dataRepresentation()`) loses more than ours: on the same drawing
it changed 11 colours, 1 ink type (monoline came back as another ink),
1 content version and 5 masks.

The price is a richer format (12–15 bytes per point instead of ~9–11) and a
promise to the desktop and Android apps: they must draw eight inks whose
exact look is Apple's, from the data we store.

## What was built

| Piece | Where | What it does |
|---|---|---|
| Extended stroke format | `vendor/atelier-core` (a detached worktree of `atelier-core` at `proto`, changes uncommitted) | `Stroke` gains everything PencilKit stores; saved as strokes format 2 (columns, delta-coded); format 1 still reads. |
| Edit by id | same, `Whiteboard::put_stroke` | Add or replace a stroke by its id, keeping the layer given. |
| FFI | `atelier-ffi/` | Strokes cross the boundary as bytes (a versioned little-endian layout, `src/stroke_bytes.rs`); edits are "put these strokes, remove these ids", one save per change. |
| PencilKit-only app | `app/Sources/` | `PKCanvasView` + `PKToolPicker`. `PKStroke.id` **is** the Atelier stroke id. Every `canvasViewDrawingDidChange` is diffed against what the core holds and only the differences are sent. |
| Round-trip check | `app/Sources/RoundTripCheck.swift` | Reads every stroke back from the core **through the saved bytes**, rebuilds the `PKStroke`s and compares field by field and pixel by pixel. Also runs the same comparison on PencilKit's own file format, as a baseline. |
| Probes | `app/Sources/MaskProbe.swift` + scratch scripts (not kept) | Measured how PencilKit rounds each value. |

Measures and evidence: `measures/simulator-spike.log` (the app's log from
the simulator runs), `measures/screenshots/before-relaunch.png` and
`after-relaunch.png`.

## Results in the simulator

Simulator: iPad Air (M1), iOS 27.2. All drawing was done with a finger
(the simulator has no Pencil), or programmatically for pressure and tilt.

| Test | How | Result |
|---|---|---|
| Every ink, free colours | "Add every ink": one stroke per ink, eight hues, one row at 60 % opacity, varying force/tilt/size; also drawn by hand with pen, monoline, marker (80 % amber), pencil, crayon, fountain pen, reed, watercolour | All saved; **ROUNDTRIP EXACT**, 0 pixels differ |
| Transform | Pen stroke given a translation before adding; "Move two" changes two strokes' transforms the way the lasso does (`replaced=2`) | EXACT |
| Bitmap eraser | Programmatic cut of the crayon and reed rows; one hand cut through three strokes (`added=6 removed=3` in one change) | Pixels identical; masks differ by < 0.005 pt (see "What is lost") |
| Vector eraser | Object eraser on one stroke (`removed=1`) | EXACT |
| Undo/redo | PencilKit's undo manager: undo (`added=1`), redo (`removed=1`), undo (`added=1`) | EXACT; ids come back unchanged, so the core sees the same stroke return |
| Relaunch | Kill and relaunch, drawing rebuilt from the core | All strokes back; screenshots before/after: 10 of 3,115,200 pixels differ, all in the tool picker's shadow, canvas identical |
| Change from elsewhere | "Change from elsewhere" edits the core directly (moves the oldest stroke, adds a copy of the newest) then rebuilds `canvas.drawing` | EXACT afterwards, 13 strokes / 724 points |
| Lasso by hand | Lasso tool with a finger | **Not achieved**: the simulator's synthetic touches never produced a selection. Covered by "Move two" instead, which is exactly what the lasso changes (the transform). To check on a device. |

Timings in the simulator (debug-ish, M-series Mac): one change costs
0.01–1.7 ms of editing and 0.7–40 ms of saving (SQLite write); the slow end
is the first save after launch. Opening: ~220 ms for a new workspace,
~33 ms to reopen.

### PencilKit's undo stack after a change from elsewhere

Rebuilding the drawing (`canvasView.drawing = …`) when a change arrives
from elsewhere **keeps PencilKit's undo button enabled, but the entry is
dead**: after drawing a stroke and then receiving a remote change, `canUndo`
was still true; tapping Undo removed nothing (the stroke stayed, no change
reached the core) and the undo and redo stacks were then both empty. The
entry pointed at the drawing that had been replaced.

So the app cannot rely on PencilKit's undo across remote changes. Options,
for the ADR:

1. **Clear the undo stack on every remote rebuild** (`undoManager.removeAllActions()`).
   Simple and honest, but a collaborator's edit wipes your undo history.
2. **Own the undo stack in Atelier**: register our own undo actions (by
   stroke id, from the diffs we already compute) and apply them through the
   core, which survives rebuilds. This matches how the desktop app will
   undo, and how undo must work with sync anyway.
3. Merge remote changes into the drawing without replacing it. PencilKit has
   no API for that: `PKCanvasView.drawing` can only be replaced as a whole.

Recommendation: 2 in the real app, 1 as a stopgap.

## What is lost

| What | Lost? | Why |
|---|---|---|
| Points: place, time, size, force, tilt, opacity, the three engine-only values | Nothing | Stored at exactly PencilKit's own precision (see "Quantisation") |
| Ink type, including inks we do not know yet | Nothing | The engine's name is kept as text |
| Colour, any colour space, transparency | Nothing | Converted once to extended sRGB, kept as four 64-bit numbers, as PencilKit holds it |
| Transform | Nothing | Six 64-bit numbers |
| Stroke id, path id, render group, grain offset, random seed, creation date | Nothing | Stored as is |
| Order (what is drawn on top) | Nothing | Spaced layers (see below) |
| Bitmap-eraser masks drawn live | ≤ 0.005 pt on the first rebuild, no pixel | PencilKit rounds masks to 1/100 pt when a stroke is created; the public API cannot recreate the finer mask the eraser made. Stable after the first rebuild |
| `requiredContentVersion` | Not stored, recomputed | PencilKit derives it from the ink and render state; it came back equal every time |
| PencilKit-only state not exposed by the API | Unknown | We can only keep what the public API shows. The pixel comparison is the safety net: it found nothing |

## Format proposal (strokes format 2)

### What a stroke holds, and why each field exists

**About the whole stroke**

| Field | Type in the core | Why it exists |
|---|---|---|
| `id` | `ElementId` (UUID) | The same id as `PKStroke.id`. It lets the app send "this stroke changed" instead of the whole drawing, lets undo bring back the same stroke, and lets sync merge strokes by id. PencilKit makes random (v4) UUIDs; the core makes time-ordered (v7) ones; both fit. |
| `layer` | `i64` | What is drawn on top of what. PencilKit only has an order; we turn it into numbers spaced 1024 apart, and a stroke inserted between two others (eraser pieces) takes the midpoint, so inserting never renumbers other strokes. |
| `tool` | `StrokeTool`: Pen, Highlighter, Pencil, Monoline, FountainPen, Watercolor, Crayon, Reed, or `Other(name)` | Which ink draws it. Saved as the engine's name (`com.apple.ink.pen`…) so a future ink Apple adds is kept as text and comes back to the iPad unchanged; other apps draw an unknown ink as a pen. |
| `color` | `Named(board colour)` or `Rgba { red, green, blue, alpha: f64 }` | Strokes drawn in Atelier's own palette follow the theme (they stay named); PencilKit's free colour picker gives any colour, with transparency. 64-bit because PencilKit keeps 64-bit components and a 32-bit copy changed some colours. |
| `width` | `u16`, sixteenths of a point | The widest point, kept for quick bounds (hit-testing, tiles) without reading the points. |
| `started_at` | `f64`, seconds since 1 January 2001 UTC | When the stroke began; each point's time is relative to it. Same epoch as Apple's `Date`, because converting through 1970 changed the last bit of the date. |
| `random_seed` | `u32` | Textured inks (pencil, crayon, watercolour) use it to place their grain. Without it the grain would change at every rebuild. |
| `transform` | optional six `f64` | The lasso moves, scales and rotates a stroke by changing this, not the points. Kept so a moved stroke's points stay as drawn, and moving is a tiny change. |
| `mask` | optional list of path steps (move, line, quad, cubic, close), `f64` points | What the bitmap eraser cut out of the stroke. PencilKit does not shorten the points: it keeps them and masks the erased parts. |
| `engine.path_id` | optional UUID | PencilKit's id for the point list. The bitmap eraser splits a stroke into pieces that share the same path id; kept so the pieces come back as PencilKit made them. |
| `engine.render_group` | optional UUID | PencilKit groups strokes that must be blended together (for example overlapping watercolour). |
| `engine.grain_offset` | optional two `f64` | Where the texture starts; makes a textured stroke look the same after being moved or rebuilt. |

**About each point** (saved as columns: one column per field, each delta-coded)

| Field | Type | Precision | Why it exists |
|---|---|---|---|
| `x`, `y` | `f32` | PencilKit's own (32-bit) | Where the point is, before the transform. |
| `time` | `f32` seconds since `started_at` | PencilKit's own | Speed changes how some inks look, and replay or timing features need it. |
| `force` | optional `u32`, thousandths | PencilKit's own | Pencil pressure. `FULL_PRESSURE_FORCE` (4.167) is the force PencilKit treats as full; a finger has none. |
| `tilt.altitude` | `u16`, 65535ths of a quarter turn | PencilKit's own | How flat the Pencil is held: pencil and crayon get wider when tilted. |
| `tilt.azimuth` | `u16`, 65535ths of a turn | PencilKit's own | Which way the Pencil leans: the direction a flat nib or pencil side points. |
| `brush.width` | `f32` | PencilKit's own | The size PencilKit computed for this point from force, tilt and speed. Stored so other apps do not have to guess Apple's formula. |
| `brush.aspect` | `u32`, thousandths of the width | PencilKit's own | Height of the nib relative to its width: fountain pen and reed are flat nibs. |
| `brush.opacity` | `u16`, 65535ths of 2 | PencilKit's own | The ink's opacity at this point (pencil fades with light pressure). PencilKit allows up to 2. |
| `brush.secondary_scale`, `brush.threshold`, `brush.lateral_jitter` | `f64`, `u16`, `u32` | PencilKit's own | Values PencilKit's newer inks compute per point (texture spread, wet edge, sideways wobble). Their exact meaning is not documented; stored so the iPad draws the same thing and other apps can use them later. |

Format 1 strokes (today's) still open: pressure, tilt, places and times are
converted to the new units, with no change in what they mean.

### Size

Measured with the core's encoder (`saved_size_per_point` test), 200-point
strokes:

| Stroke | Format 2 | Format 1 (today) |
|---|---|---|
| Pencil stroke with every engine value | 15.2 bytes/point | could not store it |
| Finger stroke with engine values | 12.0 bytes/point | ~9 bytes/point (no brush values) |
| Pressure and tilt, no engine values (desktop or Android) | 12.2 bytes/point | ~9–11 bytes/point |

In the simulator, short hand-drawn strokes (7–60 points) took 14–50 bytes
per point, because the per-stroke header (ids, colour, transform) weighs
more on short strokes. Strokes cut by the bitmap eraser are the expensive
case: ~80 bytes/point for the cut pieces, since every piece repeats the
whole path and carries an `f64` mask. Two cheap savings for the real format:

- masks as integers in hundredths of a point (PencilKit rounds to that
  anyway), ~4× smaller;
- pieces of one stroke that share a `path_id` could store the points once.

A page of 1,000 average strokes of 100 points is about 1.3 MB, versus
about 1 MB today.

### Quantisation: how PencilKit rounds each value

Measured on the Mac and in the simulator (200,000 random points, 0
mismatches with the formulas below). These are **not documented by Apple**.

| Value | PencilKit keeps it as |
|---|---|
| location, time offset, size width | 32-bit float |
| force | floor to 1/1000 |
| azimuth | floor((az + π) / 2π × 65535) |
| altitude | ceil(al / (π/2) × 65535), rounded **up** |
| size height | floor(h / w × 1000) / 1000 × w |
| opacity, threshold | floor(v / 2 × 65535), clamped to 2 |
| lateral jitter | floor to 1/10 |
| secondary scale | 64-bit, kept as is |
| transform | 64-bit in memory (32-bit in PencilKit's own file) |
| mask | 1/100 pt when a stroke is created |

PencilKit is **not idempotent** when given back its own numbers: feeding it
a value it produced can move it one step (azimuth, altitude, force, height).
The app therefore rebuilds from the middle of each step
((q + 0.5) × step, (q − 0.5) × step for altitude), which lands exactly on
the same step every time. The core stores the step number (`q`), not the
float.

### The FFI layout

`atelier-ffi/src/stroke_bytes.rs`, version 1, little endian: a buffer
version, a count, then each stroke (id, layer, start, seed, width, flags,
colour, ink name, optional transform, optional mask, optional engine
values, then 45 fixed bytes per point). About 54 bytes per point plus the
header: it is a wire format between Swift and Rust in one process, not a
saved one, so it is simple rather than small. A `layer` of `i64::MIN` means
"put it in front"; the core picks the number.

## What the desktop and Android apps must do

### The curve

**Verified:** `PKStrokePath` is a **uniform cubic B-spline** through its
control points, with a phantom point at each end reflected through the
end point (p₋₁ = 2p₀ − p₁), which makes the curve start and end on the first
and last points. A probe comparing `interpolatedLocation(at:)` with this
formula matched to the third decimal everywhere, including the ends;
Catmull-Rom did not match. Per-point values (width…) vary smoothly along
the same parameter (on the probe they could not be told apart from linear
interpolation; not checked further). `bezierRepresentation` (iOS 27) gives the same curve as
cubic Béziers, which is what other platforms' path APIs take.

So the **centre line** of any stroke can be drawn exactly on any platform.
What differs per ink is how PencilKit turns the line and its per-point
values into pixels.

### Per ink

| Ink | What it looks like | How close another app can get |
|---|---|---|
| Pen | Solid, width from the stored per-point width | Very close: a variable-width ribbon along the B-spline with round caps. Differences only at the edges' anti-aliasing. |
| Monoline | Solid, constant width | Exact up to anti-aliasing. |
| Marker (Highlighter) | Flat, see-through, overlapping parts do not darken | Close: draw the stroke into its own layer, then composite it once at its opacity. |
| Fountain pen | Flat nib: width depends on direction (azimuth, aspect) | Close: sweep an ellipse/rectangle of the stored width × aspect, rotated by azimuth. Nib shape is a guess. |
| Reed | Flat, wide nib with a slight texture | Close in shape, approximate in texture. |
| Pencil | Grainy, opacity follows pressure, wider when tilted | Approximate: a stamped brush with a paper-grain texture, seeded by `random_seed` and `grain_offset`. Grain will not match Apple's pixel for pixel. |
| Crayon | Heavy grain, waxy edges | Approximate, same as pencil with a coarser texture. |
| Watercolour | Wet edges, colour pooling, blends with strokes in the same render group | The hardest: a convincing look needs a wet-edge/blur pass; matching Apple's is not realistic. Use `render_group` to blend grouped strokes together. |
| Unknown (`Other`) | — | Drawn as a pen; kept unchanged for the iPad. |

Honest estimate, not measured (no renderer was written in this spike): solid
inks can be made indistinguishable at normal zoom; textured inks will look
"like a pencil/crayon/watercolour" but not like Apple's. Because the
stored data is exact, a better renderer can be written later without
changing the format.

## Costs for the other apps

- **Format**: none of the new fields is required. A stroke from the desktop
  or Android simply has no engine values and an `Rgba` or named colour.
  Readers must accept every field, and keep unknown inks and engine values
  when they edit a stroke (never drop them on save).
- **Rendering**: eight inks instead of a handful; textured inks need a
  stamping brush with a texture and a seeded random generator. Watercolour
  needs a compositing pass.
- **Editing**: transform and mask must be applied when drawing, hit-testing
  and computing bounds (the core already does it for bounds and hit tests in
  this prototype). An eraser on another platform can either delete whole
  strokes or add a mask the same way.

## Risks

- **Apple adds an ink.** Covered: kept as `Other(name)`, round-trips to the
  iPad, drawn as a pen elsewhere until we add it. Note: the reed ink's name
  is `com.apple.ink.reedcalligraphy`, not `…reed`; this spike got it wrong
  first, which the `Other` fallback made harmless.
- **`requiredContentVersion`.** Newer inks and render state need a newer
  PencilKit to read. A drawing made on iOS 27 may not open on an older iPad.
  We do not store it (it is derived), but the app must check it before
  opening strokes and say so instead of dropping them.
- **iOS 27 minimum.** Setting `PKStroke.id`, `PKStrokePath.id`, render
  groups and render state needs iOS 27. Without a settable stroke id the
  whole "diff by id" approach falls apart (we would have to diff by content).
  The iPad app would need iOS 27 as its minimum.
- **Undocumented rounding.** The quantisation formulas were measured, not
  documented. If Apple changes them, the exact round trip breaks quietly
  (pixels would still be close). Keep the round-trip check as an automated
  test on the iPad app and run it on every new iOS.
- **Undo across remote changes** (see above): needs our own undo.
- **Not tested on a device.** No real Apple Pencil (pressure and tilt were
  set programmatically), no lasso by hand, no large drawings. The test
  iPad (Air M1) has no hover or squeeze, so those were not looked at.
- **Ids.** PencilKit makes v4 UUIDs, the core v7. Mixing is fine for
  identity, but anything that sorts by id expecting time order must not
  rely on it.

## Recommendation for ADR 0093

Adopt the extended stroke format for the whiteboard, and keep PencilKit
as the iPad's whole drawing engine:

1. **Strokes format 2** as prototyped: ink kind as an open name, colour named
   or 64-bit RGBA, per-point force/tilt/brush values at PencilKit's own
   precision, transform, mask, random seed, engine ids, start in seconds
   since 2001. Format 1 reads (no migration: we raise the version).
   Before shipping it, store masks in hundredths of a point and dedupe
   eraser pieces by path id.
2. **`PKStroke.id` = Atelier stroke id**, edits by id ("put" and "remove"),
   one change per `canvasViewDrawingDidChange`, layers spaced by 1024.
3. **Own the undo stack** in the app (through the core) rather than
   PencilKit's, because a remote change makes PencilKit's undo silently
   useless.
4. **iPad minimum iOS 27.**
5. **Renderers**: B-spline centre line on every platform; solid inks first,
   textured inks approximated, with the iPad as the reference. Write a
   pixel comparison between the desktop renderer and PencilKit renders
   (we have both images) to measure how close each ink gets.
6. Keep an automated round-trip test (this spike's check) in the iPad app's
   test suite.

## Changes made, for the record

In the core worktree (`vendor/atelier-core`, detached at `proto`,
uncommitted; `git diff --shortstat`: 15 files changed, 614 insertions,
185 deletions, plus the new `src/whiteboard/strokes/saved.rs`):

- `src/whiteboard/strokes.rs`: the extended `Stroke`, `StrokePoint`,
  `StrokeTool`, `StrokeColor`, `PenTilt`, `BrushPoint`, `StrokeTransform`,
  `MaskStep`, `EngineState`.
- `src/whiteboard/strokes/saved.rs`: the column format, format 1 reading.
- `src/storage/format.rs`: `STROKES_FORMAT_VERSION = 2`, tests (format 1
  reads as today's, an engine stroke reads back bit for bit, sizes, a
  property test that any stroke reads back identical).
- `src/crdt/whiteboard.rs`: stroke value format 2.
- `src/whiteboard/editing.rs`: `put_stroke`.
- `src/export/board_html.rs`: uses the transform and RGBA colours.
- Fixtures and the golden workspace updated (only the debug text changed).

`cargo test` and `cargo clippy --all-targets -D warnings` pass in the core
worktree; `cargo test -p atelier-ffi` passes. No new dependency (the FFI
uses `uuid`, already a core dependency).

## How to run it again

```bash
scripts/build-rust.sh        # the Rust library for the simulator
scripts/build-app.sh         # the app, into build/simulator/
```

Install `build/simulator/PencilKitSpike.app` on an iOS 27 simulator. Launch
arguments: `-clear -addSamples -checkRoundTrip -changeFromElsewhere
-probeMask`. Results go to the console and to `spike.log` in the app's
Application Support folder.
