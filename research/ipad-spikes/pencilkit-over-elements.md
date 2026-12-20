> [Home](../../README.md) › [Research](../README.md)

> Archived on 2026-12-20 from the throwaway spike `atelier-ipad-whiteboard-spike`, whose folder was then removed. Its code, screenshots and measure logs are gone; the numbers below are what is kept. Decision: [ADR 0093](../../adr/0093-the-ipad-app.md).

# Spike: the whiteboard on the iPad, PencilKit over Atelier's elements

Throwaway spike, December 2026. Nothing here is committed. It opens
**existing Atelier whiteboards**, made by the desktop's own core (shapes,
sticky notes, texts, arrows that snap, strokes in today's format 1), on
the iPad, and puts **PencilKit** over them as the ink layer. It answers
six questions: two layers with one camera, coordinates, existing content,
touch routing, performance, and edits by id.

Where it was run:

- **simulator**: "iPad Air M1 (spike)" (iPad Air 5th generation, iOS 27.2,
  60 Hz), Xcode 27.3;
- **Alexandre's iPad Air M1** (iPad13,16, Apple Pencil 2, 60 Hz, no
  ProMotion): built signed with Xcode, installed with `devicectl`, the
  measures below launched remotely from the Mac, then **his own tests**:
  [section 8](#8-on-alexandres-ipad).

## Short answer

| Question | Answer |
|---|---|
| 1. Two layers, one camera | **Works.** Elements are CALayers in one view *under* a transparent `PKCanvasView`; the camera is one origin and one zoom, applied to both every frame (0.02–0.08 ms a frame). Both approaches tried hold 60 fps with no hitch on the device: **PencilKit's own scroll view driving the camera** (recommended: its inertia, bounce and zoom feel native) and **an outer camera** with a fixed canvas. Zoom from **2 %** to **800 %** (the desktop goes 10 %–400 %). |
| 2. Coordinates | **Board = PencilKit space plus a shift.** PencilKit cannot draw at negative coordinates and breaks a million units away, so the canvas is a bounded window (2 × 65,536) whose **ink origin** follows the camera (re-centred at the end of a gesture, 0.5 ms). Strokes are saved in board coordinates, exact; a stroke drawn over a shape lands on it in the core and in the desktop's drawing (screenshot 09). |
| 3. Existing content | **Works.** The real API reads a board made by the 0.1.0 core: 17 elements, 6 arrows with their routed paths, 6 format-1 strokes; all show, and format-1 strokes show in PencilKit once the width is converted (**PencilKit draws `size − 2`**, see finding C). One real difference: strokes the desktop draws *under* an element (shared layers) must be drawn over or under all ink on the iPad. |
| 4. Touch routing | **Pencil and palm: perfect. Finger: needs a different rule.** `drawingPolicy = .pencilOnly`; the canvas refuses its pan when the finger lands on an element, and the element drag takes it; tap selects; a 0.45 s long press on empty space starts a lasso. On the iPad this made panning fail too often (most of a board is elements): **pan first, drag only a selected element** (section 8). Undo, selection and the tool picker must be Atelier's, not PencilKit's. |
| 5. Performance | **Comfortable.** On the iPad: big board (360 elements, 3,000 strokes, 150,000 points) opens in **136–156 ms**, pans and zooms at **60 fps, 0 hitches**, sync cost 0.02–0.04 ms a frame. **Memory is the limit**: PencilKit's tiles reach **~1 GB** at 2 % zoom. CALayers are enough for elements; Metal is not needed. |
| 6. Edits by id | **Reused as is** from the PencilKit spike: `PKStroke.id` = Atelier id, put/remove by id, strokes format 2. A stroke drawn on the iPad survives a relaunch bit for bit; a moved note stays moved. |

## 1. Two layers, one camera

### What is on screen

```
BoardViewController.view
├── ElementsView            (UIView, not interactive)
│   ├── grid layer          dot grid, redrawn per frame (≥ 36 pt apart)
│   └── world layer         one CALayer per element, in drawing order;
│                           transform = the camera
└── InkCanvasView           PKCanvasView, transparent, on top
    └── PencilKit's drawing all the ink (format 1 and 2)
```

The **camera** is a plain value, `BoardCamera { origin, zoom }`
(`app/Sources/Camera.swift`): `screen = (board − origin) × zoom`. Each
frame the controller reads the camera from whoever drives it and applies
it to the other layer: one `CATransform3D` on the world layer, inside a
`CATransaction` with actions off. Cost measured by `FrameMeter`
(`CADisplayLink`): **0.02–0.08 ms a frame on average, 0.25 ms at worst**
on the iPad. The elements never lag the ink: both move in the same
Core Animation commit.

### Two approaches compared

| | A. PencilKit drives (`.pencilKitScroll`, default) | B. Outer camera (`.outerCamera`) |
|---|---|---|
| How | `PKCanvasView` is a `UIScrollView`: its `contentOffset` and `zoomScale` *are* the camera; `scrollViewDidScroll` / `DidZoom` move the elements. | The canvas does not scroll; the app's own pan and pinch recognisers move a camera, which sets the canvas's offset and zoom (no animation) and the elements. |
| Feel | Native inertia, bounce, rubber-band zoom, scroll indicators off. | No inertia unless written; pinch anchoring and limits written by hand. |
| Device, big board, pan | 60 fps, 0 hitches, sync 0.04 ms | 60 fps, 0 hitches, sync 0.02 ms |
| Device, zoom out to 2 % | 60 fps, worst 17.9 ms, 0 hitches | 60 fps, worst 16.7 ms, 0 hitches |
| Memory at 2 % | 1,014 MB | 997 MB |

They perform the same: the ink is drawn by PencilKit either way, and
the elements cost nothing per frame. **A is recommended**: it gets
UIKit's scroll physics for free, keeps Pencil drawing and finger scrolling
in one view (PencilKit already arbitrates them), and leaves less code.
B is worth keeping in mind only if PencilKit's scroll view ever fights a
gesture we need.

### 120 Hz

Both test devices are 60 Hz, so 120 Hz could not be observed. The
per-frame work of the app (sync 0.02–0.08 ms, at worst 1.4 ms in the
simulator) is far below an 8.3 ms frame; the rest is PencilKit's and Core
Animation's, the same as in any PencilKit app. Nothing found points to a
problem on a ProMotion iPad, but it must be checked on one.

### Zoom range

The spike allows **2 % to 800 %** (`BoardCamera.zoomRange`). Both ends
work; text layers are re-rendered at the new scale when a zoom ends
(0.2 ms for 360 layers). Below ~10 % PencilKit's tile memory grows fast
(326 MB at 10 %, 1 GB at 2 %, and it is not given back afterwards), so
the app should **stop at the desktop's 10 %**, or hide PencilKit below
some zoom and draw the strokes itself as a cheap overview.

## 2. Coordinates

Atelier's board space (ADR 0067/0068/0073): float canvas points, y down,
unbounded, negative allowed. PencilKit's space: the canvas's content,
y down, in points. Two PencilKit limits shape the mapping:

**Finding A: PencilKit draws nothing at negative content coordinates.**
With a content inset reaching left of 0, the canvas scrolls there, but
ink is cut at x = 0 and y = 0, even live under the Pencil
(screenshot 01,
`-identityMapping -noInkWindow`, log
`measures/simulator-run-identity-mapping.log`).

**Finding B: PencilKit renders wrongly when its drawing holds strokes
very far apart.** With strokes ~1,000,000 units away in the same
`PKDrawing`, new strokes became invisible and others faint. Its tiles use
single-precision floats.

**The mapping that works** (`app/Sources/InkCanvas.swift`, `InkSync`):

- the canvas's content is a **bounded square** of 2 × 65,536 points;
- the **ink origin** is the board point at the content's (0, 0), a
  multiple of 1,024; `board = content + inkOrigin`;
- when a gesture ends with the camera more than a quarter of the content
  away from its middle, the ink origin moves (**rebase**: 0.48 ms on the
  far board, invisible: offset and drawing change in one commit);
- only strokes that touch the **ink window** `[inkOrigin, inkOrigin + 2R]`
  are in the `PKDrawing`; the others wait in a Swift mirror
  (`allStrokes`). A board wider than 131,072 units still works, the window
  follows the camera;
- the elements' world layer has its own **world origin** near the content
  so Core Animation's floats stay precise a million units away.

**Strokes are saved in board coordinates.** A stroke drawn on the iPad
gets `points += inkOrigin` (exact for float points) and its transform is
conjugated by the shift; a stroke read from the core keeps its board
points and is shown with a translation `−inkOrigin` in `PKStroke.transform`.
The two cases are told apart by `PKStrokePath` identity, because PencilKit's
lasso and eraser keep the path when they move or split a stroke.

**Checked:**

- the demo stroke over *Decide?* is saved with its first point at board
  (−72, 79), the diamond's left corner, in the simulator and on the iPad
  (`demo stroke over Decide?` lines in the logs);
- the core's own HTML export (the same drawing the desktop shows, ADR
  0067), run on the Mac on the workspace copied back from the simulator,
  shows that stroke on the diamond, after the section holding them was
  moved on the iPad
  (screenshot 09,
  `cargo run -p atelier-ffi --example export_board`);
- far content: a note at +1,000,000 with a 3-point red line keeps
  x = 40.03 → 40.0 (the format's sixteenths) after a round trip
  (`the_far_board_keeps_content_a_million_units_away`).

## 3. Existing content

`tools/make-boards` (its own Cargo workspace) builds the test workspace
with **the 0.1.0 core** (`vendor/atelier-core-0.1.0`, a pristine worktree,
strokes format 1), through its public API only, the way the desktop
does:

| Board | Content |
|---|---|
| Desktop board | a section "This week"; "Week plan" (huge serif text); sticky notes Monday / Tuesday; ellipse, diamond, cylinder; a small text; a page card and a database card; 6 arrows (curved with label, elbow, straight, to a card, with a free end); strokes: highlighter, three lines of handwriting, a red circle, a blue stroke **covered by** a pink shape; one scene |
| Big board | 16 × 15 grid: 240 notes, shapes and texts, 120 arrows, 3,000 strokes of 50 points |
| Far board | notes at 0, ±100,000 and ±1,000,000 with handwriting and a red line each; an arrow from the origin to +1,000,000 |

The app opens it with the **patched core** (`vendor/atelier-core`, strokes
format 2, from the PencilKit spike): format 1 reads, every element comes
through `AtelierBoard::elements()` with its frame, text, colour, form,
font, and for arrows the **routed path the core computes** (the iPad does
not route arrows). The app draws each kind with CALayers
(`app/Sources/ElementsView.swift`): close to the desktop, not identical
(fonts, shadows, card icons are approximations).

(screenshot 05:
the desktop board after the demo stroke and a drag.)

**Finding C: PencilKit draws a stroke `size − 2` points wide.** A
straight 20-point line rendered alone (`app/Sources/InkProbe.swift`,
`-inkProbe`): sizes 1 and 2 give no solid pixel, 3 gives a 1-point line,
4 → 2, 6 → 4, 8 → 6. Pressure, time between points, altitude, azimuth,
ink type (pen or monoline) do not change it. So the desktop's 2-point
handwriting looked like a hairline. **The fix**: a stroke without
PencilKit's own values (format 1, or made by the desktop) is shown with
`size = width + 2` (`PencilKitStrokes.swift`, `pencilKitEdge`). The other
way round, **the desktop must draw an iPad stroke `brush size − 2` wide**
to look the same. (An earlier screenshot of a handwriting stroke drawn
only in part turned out to be PencilKit still rendering its tiles after a
zoom; screenshot 06
is the same place, settled.)

Other visible differences, for the desktop renderer to decide on:

- PencilKit **smooths** the points into a curve; the core's drawing joins
  them with straight segments (the zigzag in screenshots 05 and 09);
- a highlighter is yellow and multiplied on the iPad, a translucent line
  in the export.

**Buried strokes.** On the desktop, strokes and elements share layers
(`drawing_order` interleaves them): a stroke can be under a shape. One
`PKCanvasView` over all elements cannot do that. The spike counts them
(`buried_stroke_count`: 1 on the desktop board) and offers two choices
(button **Buried ink**):

- **over** (default): PencilKit draws them over everything, as all iPad
  ink;
- **under**: they are taken out of PencilKit and drawn as simple
  polylines (CAShapeLayer) in the element layers, at their desktop depth
  (screenshot 07).
  They then look different and cannot be erased with PencilKit's eraser.

A new stroke drawn on the iPad goes **in front of every element**
(`layer = front_layer() + 1`, spaced by 1,024), so the desktop shows it
on top too.

## 4. Touch routing

| Input | Goes to | How |
|---|---|---|
| Pencil anywhere | PencilKit | `drawingPolicy = .pencilOnly` (finger draws only with the simulator's switch) |
| One finger on empty space | PencilKit's pan (camera A) or the outer pan (B) | default |
| One finger on an element, then move | element drag | `InkCanvasView.gestureRecognizerShouldBegin` refuses the canvas's pan when the touch began on an element (`refusesPan`); the app's pan on the root view, `allowedTouchTypes = [.direct]`, `maximumNumberOfTouches = 1`, takes it |
| Tap | select the element, or clear the selection | tap recogniser, hit-testing the element layers (sections by their title strip, arrows within 14 pt) |
| Long press (0.45 s) on empty space, then move | lasso of elements | long-press recogniser (`allowableMovement` 12 pt); the elements whose centre is in the polygon are selected |
| Two fingers | PencilKit's zoom and pan | unchanged |

Checked in the simulator with real touch paths
(screenshot 08):
dragging *Data* moves it and its three arrows are re-routed by the core
live; a lasso around *Idea* and *Decide?* selected 4 elements, then
dragging them moved them together.

What the spike shows that a product must decide:

- **Lasso by centre takes the section** whose centre is inside the
  lasso. Better: an element is taken only if it is wholly inside, and a
  section only by its title or when wholly inside.
- **A section carries its strokes** (the core's `with_section_contents`),
  but the iPad sees which strokes moved only at the end of the drag (the
  core is called with the offset; the strokes reload when it ends). The
  ink jumps at the end. The app needs the list of carried strokes when
  the drag starts, to move them live (a transform on a second canvas, or
  re-placed strokes).
- Strokes lassoed with PencilKit's own lasso tool move alone; selecting
  ink and elements together needs our own lasso.
- Palm rejection is PencilKit's; the element drag only takes direct
  touches with one finger: no palm problem in Alexandre's test 7.

## 5. Performance

Opening (`SPIKE board opened` lines; `measures/device-claude-remote-runs.log`,
`measures/simulator-open-*.log`):

| | iPad Air M1 | simulator |
|---|---|---|
| Desktop board (17 elements, 6 strokes) | **25–39 ms**, 31 → 35 MB | 32 ms (second open) |
| Big board (360 elements, 3,000 strokes, 150,000 points, 6.9 MB of stroke bytes) | **136–156 ms**, 31 → 99 MB | 95 ms (second open) |
| Far board | 18 ms | — |

Big board on the iPad, in detail: workspace 8–13 ms, select 1–15 ms,
elements over FFI 2–4 ms, stroke bytes over FFI 6–7 ms, decoding 11–12
ms, element layers 5 ms, **building the `PKStroke`s 84–96 ms** (the main
cost), setting the drawing 10 ms. The first open in the simulator showed
37 ms "select" round trips: that was the main thread still busy with the
launch, not the core (the same call took 0.09 ms on the second open).

Pan and zoom (`Bench`: 5 scripted parts, 120–180 frames each):

| iPad Air M1, big board | fps | worst frame | hitches | memory after |
|---|---|---|---|---|
| pan at 100 % | 60.0 | 16.7 ms | 0 | 198 MB |
| zoom out to 10 % | 60.0 | 16.7 ms | 0 | 326 MB |
| pan at 10 % | 60.0 | 16.7 ms | 0 | 166 MB |
| zoom in to 400 % | 60.0 | 16.7 ms | 0 | 342 MB |
| zoom out to 2 % | 60.0 | 17.9 ms | 0 | **1,014 MB** |

(Camera A; camera B is in the log, the same within a frame.) The bench
moves the camera by code: it measures the drawing, not the feel of a
finger, which Alexandre's tests cover.

Drag: 20 `move_elements` calls in a drag, **0.5 ms** a round trip on the
iPad (core 44 µs), saved once at the end in 1.5 ms. Drawing a stroke:
put by id + save **4 ms** on the iPad.

**UIKit views, CALayers or Metal?** One CALayer tree for elements is
plenty: 360 elements cost nothing per frame (one transform), and 5 ms to
build. Views would add hit-testing we do not need (the spike hit-tests
its own model). Metal would only pay for itself for thousands of elements
on screen at once, or to draw the ink overview below 10 %.

## 6. Edits by id

Reused from the PencilKit spike without change: `PKStroke` carries the
Atelier id; `canvasViewDrawingDidChange` diffs the drawing against the
known fingerprints and sends `apply_change(put, removed)` to the core;
strokes format 2 keeps every PencilKit value, so a stroke drawn on the
iPad comes back **bit for bit**
(`a_stroke_drawn_over_a_shape_survives_reopening_bit_for_bit_in_front`).
A format-1 stroke moved or cut with PencilKit's lasso or eraser is
saved back keeping its format-1 points, with the move as its transform
and the cut as its mask; any other change saves it as a PencilKit
stroke. Relaunch checked in the simulator and on the iPad: the
stroke and the moved note are where they were left.

## 7. Recommended architecture for `atelier-ipad`

1. **Layers**: one `ElementsView` of CALayers (world layer + grid),
   under one transparent `PKCanvasView`. Selection, handles and the lasso
   path in a third, thin overlay above the ink. No UIView per element.
2. **Camera**: PencilKit's scroll view drives it (approach A); a
   `BoardCamera` value is the truth the rest of the app reads; elements
   follow in the scroll delegate. Bounded content (2 × 65,536), an ink
   origin that is re-based at the end of gestures, and an ink window over
   the strokes. Zoom 10 %–400 % like the desktop, or below 10 % with a
   cheap overview instead of PencilKit.
3. **Touch routing**: Pencil → PencilKit only. Finger: **pan and zoom
   first**; a tap selects; a selected element (or ink) is dragged; a long
   press on empty space starts our own lasso (elements and ink). Our own
   undo and selection; Apple's tool picker built from chosen items (no
   insert space). A setting may let the finger draw (`.anyInput`).
4. **Element rendering**: CALayers drawn from the core's element records
   (frames, colours, fonts, **arrow paths from the core**); text in
   `CATextLayer` or Core Text, re-rasterised at the end of a zoom.
5. **Core on its own thread** with a serial queue on the Swift side,
   bulk data in bytes (stroke_bytes), records for elements.

## What the core must provide (material for ADR 0093)

- **Element records for a renderer**: frame, kind, text, colours, form,
  font, and the **routed path of each arrow**, in drawing order
  (`AtelierBoard::elements()` shows the shape needed).
- **Moving without saving**: `move_by` + re-routed arrows on each step,
  one save at the end; and **which strokes a move carries**
  (`with_section_contents`) *before* the drag, so the app can move them
  live.
- **Strokes in board coordinates**, put and removed by id, in strokes
  format 2 (from the PencilKit spike), with a "front of everything" layer
  for new ink.
- **A rule for buried strokes**: either the iPad draws all ink above all
  elements (and the desktop accepts that an iPad shows them differently),
  or strokes and elements get separate layer spaces. To decide in the ADR.
- **The PencilKit width rule**, for every renderer: a PencilKit stroke of
  size *s* is `s − 2` wide; a stroke without PencilKit values is shown in
  PencilKit at `width + 2`.
- **Elements in a polygon** (lasso, wholly inside) and **elements at a
  point**, so hit rules are the core's, not each app's.
- **Strokes in a rectangle** (for the ink window), or the whole list as
  bytes as today (6.9 MB for 3,000 strokes: fast enough).
- Content bounds and scenes (already there).

## 8. On Alexandre's iPad

Alexandre ran the eleven tests of `TESTING-ON-IPAD.fr.md` on his iPad Air
M1 with an Apple Pencil 2, for about 35 minutes: 99 finger pans, 131
pinches, 69 element drags, 16 lassos, 74 ink changes, both cameras, all
three boards (log: `measures/device-alexandre-tests.log`).

| Test | Result | What it means |
|---|---|---|
| 1. Open | ✅ everything there, strokes the right width | finding C's fix holds on the device |
| 2. Buried ink | the stroke looks different *over* and *under*; much sharper *over* | as expected: *under* is our simple polyline, not PencilKit's ink. Drawing some ink outside PencilKit is visibly worse |
| 3. Write with the Pencil | ✅ "fluid, feels native", above shapes; survives a relaunch **and a rotation** | |
| 4. Navigate with a finger | ⚠️ zoom fluid; **pan does not always start**, with one or two fingers; texts "jump" a little at each zoom | see *problems* below |
| 5. Move an element | ✅ shapes move cleanly, arrows follow. ❌ **arrows cannot be picked by hand**. Ink cannot be moved with a finger in *over* mode; in *under* mode he could select and move any drawing | |
| 6. Lasso | ✅ works, but **only elements**, not ink; the section is taken only when wholly inside; **ink following the section only on release is "very disturbing"** | confirms the core need in section 4 |
| 7. Palm | ✅ no problem at all | the one-finger, direct-touch rules are enough |
| 8. Cameras | **PencilKit camera: much smoother and more natural** with the finger, keeps inertia. ❌ Selecting a drawing with PencilKit's double tap, then zooming: "renders very strangely", seems to select everything, **very poor performance**; picking one drawing only worked once or twice | |
| 9. Big board | ✅ no problem: writing, zoom, pan all fluid. ⚠️ **no delay before a drag**: he often moved things when he meant to pan | |
| 10. Far board | ✅ | |
| 11. Scene | ✅ "super fluid" | |

Measured during his tests (`SPIKE frames` lines): pans at ≥ 58 fps,
drags at ≥ 56 fps, **10 hitches in 300 gestures**; the worst single frame
(87 ms) came right after a pinch that re-rendered the text at 3× (an
outer-camera zoom). Memory stayed under 520 MB. Rebasing the ink window
on the big board took 91 ms once (3,000 strokes rebuilt): visible as a
hitch at the end of a gesture.

### Problems found, their likely cause, and what the real app does

1. **Pan does not always start.** The one-finger pan is refused whenever
   the touch begins on an element, and two-finger pans go through the
   same PencilKit recogniser, so a pan begun over a note, a shape, or a
   card does not move the view. On a full board most of the screen is
   elements. Together with test 9: **a finger on an element should pan
   unless the element is already selected** (tap to select, then drag),
   or after a short hold (~150–250 ms); two fingers always navigate.
2. **Undo does nothing.** PencilKit's undo belongs to its drawing, and the
   spike replaces the drawing (loading, ink window, rebase, a section
   drag), which drops PencilKit's undo history; element moves are not in
   it at all (not checked further). **The real app needs Atelier's own
   undo**, over ink and elements together, on the core's history; the
   tool picker's undo and redo buttons call it.
3. **"Insert space" in Apple's tool picker** (it pushes content down, made
   for notes) makes no sense on an infinite board and breaks the layout.
   **Build the tool picker from chosen tool items** (pen, pencil,
   highlighter, eraser, lasso, ruler, colours), without it.
4. **Texts jump at each zoom.** Text layers are scaled as bitmaps during
   the gesture and re-rendered at the new scale when it ends: the switch
   shows. Less visible with the outer camera. The real app should draw
   text so it keeps the same glyph positions at every scale (Core Text
   lines laid out once at board scale, drawn as paths or re-rendered
   without a layout change), and re-render with a short cross-fade.
5. **PencilKit's own selection fights ours.** iOS 27 PencilKit selects a
   stroke on a finger double tap; the spike's tap recogniser and its ink
   window rebuilds (a zoom rebases and replaces the drawing) break that
   selection, and a rebuild with a selection is slow. **One lasso and one
   selection for ink and elements, ours**: PencilKit's finger selection
   turned off (or its lasso tool only), selected strokes moved by id like
   elements.
6. **Arrows cannot be picked.** The spike's hit test only takes arrows
   within 14 pt of their path, and the drag then refuses them (an arrow
   follows its ends). The real app needs arrow selection (to restyle,
   to detach an end) with a wider touch target.
7. **Ink follows a section only on release** (already in section 4): the
   core must say which strokes move before the drag.

### What changes in the recommendation

Nothing in the architecture: two layers, PencilKit's scroll view as the
camera (confirmed by Alexandre: "much smoother and more natural"),
CALayers for elements, the bounded ink window. What changes is the
**interaction layer above it**, which must be Atelier's rather than
PencilKit's: our own undo, our own selection and lasso for ink and
elements, a tool picker without insert space, a pan-first finger rule,
and text that does not jump.

## What is in the folder

```
atelier-ipad-whiteboard-spike/      (git init, nothing committed, never pushed)
├── REPORT.md, TESTING-ON-IPAD.fr.md
├── atelier-ffi/            UniFFI layer: AtelierBoard (board.rs), stroke_bytes, Keychain callback
│   ├── tests/persistence.rs        4 integration tests on the fixture
│   └── examples/export_board.rs    the core's HTML export of a board, on the Mac
├── app/Sources/            the iPad app (Swift, UIKit + PencilKit)
├── app/WhiteboardSpike.xcodeproj   for the device (written by tools/make-xcodeproj.py)
├── tools/make-boards/      the test workspace, with the 0.1.0 core
├── scripts/                build-rust.sh, build-app.sh (simulator), sim-run.sh, build-xcframework.sh (device)
├── measures/               logs and screenshots
├── core-strokes-format-2.patch   the core patch (strokes format 2), see Clean-up
└── vendor/                 (removed) worktrees of atelier-core at 2d39623
```

Tests: `cargo test -p atelier-ffi` (1 unit, 4 integration) pass.

Launch arguments (simulator, or `devicectl … process launch … -- <args>`):
`-reset`, `-board <title>`, `-outerCamera`, `-buriedUnder`,
`-fingerNavigates`, `-demo`, `-bench`, `-reopen`, `-goto x y zoom`,
`-identityMapping -noInkWindow` (finding A), `-noInkWindow` (finding B),
`-inkProbe` (finding C), `-dumpInk`, `-probeStrokes`.

## New dependencies (spike only, none added to the real repositories)

The same as the earlier spikes, nothing new:

| Crate / tool | Why | License |
|---|---|---|
| `uniffi` 0.33 | The FFI layer and the Swift bindings | MPL-2.0 |
| `uniffi_bindgen` 0.33 and its dependencies | The generator, host tool only | MPL-2.0 (generator), MIT / Apache-2.0 (others) |
| `apple-native-keyring-store` with `protected` (already in the core) | Lets `keyring` compile on iOS | MIT OR Apache-2.0 |
| `uuid`, `tempfile` (already in the core) | Stroke ids; tests | MIT OR Apache-2.0 |
| PencilKit, UIKit, Security | Apple frameworks, part of iOS | Apple SDK |

No XcodeGen: the Xcode project is written by a small Python script from
the page spike's project.

## Clean-up (done)

The two worktrees of `atelier-core` and the build output (`target/`,
`tools/make-boards/target/`, `build/`, ~4.4 GB) were removed after the
iPad tests. The patched core is kept as `core-strokes-format-2.patch`
(strokes format 2 and `put_stroke`, against `atelier-core` at 2d39623).
To build again:

```bash
git -C ../atelier-core worktree add --detach "$PWD/vendor/atelier-core" 2d39623
git -C vendor/atelier-core apply ../../core-strokes-format-2.patch
git -C ../atelier-core worktree add --detach "$PWD/vendor/atelier-core-0.1.0" 2d39623
(cd tools/make-boards && cargo run --release -- ../../build/fixture)
scripts/build-xcframework.sh && python3 tools/make-xcodeproj.py
```

The app stays installed on the iPad until it expires (7 days).
