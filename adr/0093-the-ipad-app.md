# ADR 0093: The iPad app, native Swift over the core, PencilKit for ink

- **Status**: accepted (2026-12-19)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0068](0068-strokes-on-a-whiteboard.md) (strokes
  format 2 replaces the stroke's saved shape; the tiles stay).
- **Builds on**: [ADR 0002](0002-multiple-repositories.md) (one
  repository per app), [ADR 0005](0005-undo-with-page-snapshots.md)
  (undo by snapshots), [ADR 0037](0037-data-migrations-from-the-first-release.md)
  (a saved format change is a migration step),
  [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)
  (Atelier's flat look), [ADR 0058](0058-the-roadmap-in-three-versions.md)
  (the v2 is the iPad), [ADR 0067](0067-elements-on-a-whiteboard.md)
  (elements), [ADR 0082](0082-storing-documents-in-loro.md) (the Loro
  copies).
- **Material**: four throwaway spikes, run in the simulator and on
  Alexandre's iPad Air M1 with an Apple Pencil 2 on 2026-12-18/19:
  `atelier-ipad-spike` (Swift + UniFFI), `atelier-pencilkit-spike`
  (PencilKit and strokes format 2), `atelier-ipad-page-spike`
  (handwriting in a page), `atelier-ipad-whiteboard-spike` (PencilKit
  over Atelier's elements). Their reports, with every measure, are kept in
  [`research/ipad-spikes/`](../research/README.md) (the spikes' folders
  were removed on 2026-12-20); the UX notes are in
  `atelier-thoughts/iPad UX/`.
- **Implementation**:
  - 2026-12-19, `atelier-core` on `feat/ipad-ffi`: strokes format 2 and
    the layout 24 step; the view's API (element records, moves that
    carry ink, strokes by id, lasso, hit test, strokes in a rectangle);
    the whiteboard undo step; the `atelier-ffi` crate (core thread,
    Keychain callback, sample workspace) and `scripts/build-ios.sh`.
  - Changed during implementation (2026-12-19): the FFI calls are
    **synchronous** for now (a call blocks for the core thread's
    answer, ~25 µs plus the work); the Swift `CoreClient` actor gives
    the app its `async` calls and never runs them on the main thread.
    "Thoughts" in the sample is a database whose rows are pages, each
    holding its draft's whiteboard: a database's rows can only be pages
    in the core today, and rows that are whiteboards are still to
    design.
  - 2026-12-20, at the iPad app's request: calls to add, join, retitle,
    resize and remove elements and to make scenes; arrows that start
    and end on a chosen side; shape outlines and arrowheads computed by
    the core; ink carried when three quarters of its line lies on a
    shape; a new pill wider than tall; a shape drawn by hand recognised
    (rectangle, ellipse or circle, diamond, triangle) and traded for a
    real one in one undo step.
  - **Sticky notes are a form of their own** (2026-12-20, Alexandre's
    choice): `ShapeForm::StickyNote`, a new last variant, so a filled
    rectangle is no longer taken for a note. Older whiteboards and Loro
    copies read as they are; layout 25 changes no row but drops older
    readers, as an older Atelier can't read a board holding a note.
  - Left: sync, upgrading an older workspace on the iPad, and on the
    desktop: drawing sticky notes (`ShapeForm::StickyNote` breaks its
    exhaustive matches), the ink-on-shapes rule and
    `Workspace::start_whiteboard_undo_step`.

## Context

The v2 is Atelier on the iPad (ADR 0058), and its first reason to exist
is the whiteboard with the Apple Pencil. On 2026-12-18 Alexandre chose to
build it **natively in Swift**: the Pencil's pressure, tilt, predicted
touches and hover, Scribble, iOS's text input and Apple's inking engine
are what the iPad is for, and only a native app gets them all. GPUI on
iOS was set aside.

Four spikes answered the questions this raised:

- **Swift over the core works.** The core builds for iOS unchanged;
  SQLCipher works; UniFFI's proc-macros bind it. Four constraints came
  out: the core's `Workspace` is not `Send`, so it needs a thread of its
  own; `keyring` does not work on iOS (no default store, and a feature
  that refuses to compile there); UniFFI records are about 50 times
  slower than bytes for bulk data (1.6–2.2 s against 34 ms for a board
  of 1.2 million points); small calls cost ~25 µs through the core
  thread.
- **PencilKit can be the ink engine** if the stroke format keeps what it
  computes. A prototype **strokes format 2** round-trips every PencilKit
  stroke bit for bit (eight inks, free colours, transforms, eraser masks,
  0 differing pixels), where format 1 (ADR 0068: ten colours, pen or
  highlighter, one width) loses most of it. Since iPadOS 27 `PKStroke.id`
  can be set, so each PencilKit stroke carries its Atelier id and edits
  map back to the core by id.
- **PencilKit over Atelier's elements works.** Elements drawn as
  CALayers under a transparent `PKCanvasView`, one camera for both: 60
  fps with no hitch on the iPad for a board of 360 elements and 3,000
  strokes, opened in 136–156 ms. PencilKit cannot draw at negative
  coordinates and breaks a million units away, so its content is a
  bounded window whose origin follows the camera. It draws a stroke of
  size *s* `s − 2` points wide.
- **What Alexandre felt on the device**: the Pencil "fluid, feels
  native"; PencilKit's own scroll view much smoother than a camera of
  ours; but pans that refused to start over elements, things moved when
  he meant to pan, no undo, PencilKit's selection fighting ours, ink
  following a section only on release, Apple's "insert space" tool
  breaking the board.

## Options considered

1. **GPUI on iOS** (the desktop's toolkit). One code base, but no
   Pencil hover, no Scribble, iOS text input to rebuild, and an
   unproven port. Rejected on 2026-12-18.
2. **Swift app with our own Metal canvas** (the first spike's advice):
   samples exactly as the Pencil gives them, one renderer to write for
   both apps. But the inking (smoothing, pressure, textures, eraser,
   latency) is months of work, and the result would still feel less
   native than Apple's.
3. **Swift app with PencilKit as the ink engine, over our elements**,
   the stroke format extended to keep what PencilKit computes. Native
   ink today; the other apps must learn to draw eight inks from the
   stored values. **Chosen.**

## Decision

### 1. A native Swift app, `atelier-ipad`, over the core through `atelier-ffi`

- A new repository, **`atelier-ipad`**, side by side with the others
  (ADR 0002). Swift, UIKit for the board, SwiftUI for the shell.
- The core is reached through a new crate, **`atelier-ffi`**, in the
  core's Cargo workspace (next to `atelier-sync`). It uses **UniFFI's
  proc-macros** (no UDL file) and the Swift bindings are generated in
  **library mode** from the compiled library. **The core itself never
  depends on UniFFI**: `atelier-ffi` uses only the core's public API,
  like the desktop. UniFFI is MPL-2.0, approved for `atelier-ffi` only.
- `scripts/build-ios.sh` in `atelier-core` builds an **XCFramework**
  (device and simulator slices) and the Swift bindings; the iPad app
  consumes both. The core's `scripts/check.sh` keeps passing without
  Xcode.
- **iPadOS 27 minimum**: a settable `PKStroke.id` exists only from 27.

### 2. The core on its own thread, one `CoreClient` actor in Swift

- The workspace lives on **one thread of its own**, made when it opens;
  every FFI call sends that thread a job and waits for its answer.
  SQLite never runs on the main thread.
- Swift talks to it through **one `CoreClient` actor**, with `async`
  calls. Commands are **coarse** ("put these strokes", "move these
  elements"), never one per field. **Bulk data crosses as bytes** (the
  strokes), records only for what is small (elements, the tree).

### 3. The Keychain from Swift

`keyring` does not work on iOS. `atelier-ffi` declares a **`SecretStore`
callback** that Swift implements with the Security framework (generic
passwords under the service `Atelier`, the desktop's entry names,
`AfterFirstUnlockThisDeviceOnly`), adapted to the core's `KeyVault`.
The core is unchanged.

### 4. PencilKit is the iPad's ink engine; strokes format 2

- **Strokes format 2** replaces format 1 (ADR 0068) as the saved shape
  of a stroke. A stroke keeps two layers of data: what the device
  measured (place, time, force, tilt for each point) and what an inking
  engine computed (the ink by its open name, a named or free RGBA colour,
  each point's tip width, aspect and opacity, the stroke's transform,
  eraser mask and random seed, the engine's path and render group ids).
  Values are kept at the precision PencilKit keeps them; points are
  written column by column, each column one shared value or first value
  plus differences. An ink this version doesn't know is kept by its name
  and drawn as a pen.
- **Format 1 is still read**: today's strokes hold everything it held.
  Following ADR 0037, the change raises the database layout to **24**,
  with a step that writes every saved tile again in format 2. The Loro
  copies (ADR 0082) keep their version-1 stroke values, still read as
  strokes of today; a stroke changed later is written in version 2
  (writing them all again would only grow the copies' history). The step
  doesn't keep older readers.
- **`PKStroke.id` = the Atelier stroke id.** The iPad sends changes by
  id: strokes **put** (added, or replacing the stroke of their id, layer
  included) and **removed**, one change for each drawing change, saved
  in **board coordinates** (the app shifts them by its ink window's
  origin). A new stroke goes in front of everything (the core picks the
  layer).
- **The width rule**, for every renderer: a stroke with engine values
  of tip width *s* is drawn `s − 2` wide (PencilKit's own rule); a
  stroke without them (the desktop's) is given to PencilKit at
  `width + 2`. The core says so (`INKING_ENGINE_EDGE`), so no app
  guesses it.
- Left for later, from the PencilKit spike: masks in hundredths of a
  point and eraser pieces deduplicated by path id; the desktop's
  renderer for the new inks (a B-spline centre line, solid inks first).

### 5. Atelier owns undo, selection and the lasso

- **Undo goes through the core**, for ink and elements together:
  PencilKit's own undo is not used (the app replaces the drawing when it
  loads, moves its ink window or follows a section, which empties
  PencilKit's history, and element moves are never in it). The core's
  history already keeps whiteboards whole for each step (ADR 0005);
  the iPad opens a **whiteboard undo step** before each command
  (`Workspace::start_whiteboard_undo_step`) and calls undo and redo.
  A drag is one step: the moves of one drag join it.
- **Selection and lasso are Atelier's**, for ink and elements together,
  and look the same for both. PencilKit's finger selection is turned
  off; its lasso tool is not offered. The core answers "what is inside
  this lasso" (wholly inside; a section only when wholly inside) and
  "what is at this point", so hit rules are the core's, not each app's.
- **Ink written over a shape belongs to it** and moves with it: a
  stroke drawn in front of a shape (not a section) with most of its
  line on the shape (three quarters of its length, inside the frame
  grown by a few units) moves when the shape moves, so a word whose
  last letter runs past the edge still goes with its sticky note. The core says which strokes a move
  carries **before** the drag, so the app moves them live.
- **Buried ink**: on the desktop a stroke can lie under a shape; under
  one PencilKit canvas the iPad draws all ink above all elements. That
  is accepted: the desktop keeps drawing such a stroke under, and new
  iPad ink goes in front of everything.

### 6. The board view

- Elements are **CALayers** in one view, **under a transparent
  `PKCanvasView`**. Selection, handles and the lasso path in a thin
  overlay above the ink. No UIView per element.
- **PencilKit's scroll view drives the camera**; elements follow it in
  the scroll delegate. Its content is a **bounded ink window** (2 ×
  65,536 points) whose origin is re-based at the end of gestures; only
  strokes touching the window are in the `PKDrawing`. Zoom 10 %–400 %,
  like the desktop (below 10 % PencilKit's tile memory grows to 1 GB).
- Elements are drawn from the core's **element records**, in drawing
  order: frame, kind, text, colours, form, font, and for arrows **the
  path the core routes** (the iPad never routes an arrow).
- Apple's tool picker is built from chosen items (pens, eraser, ruler,
  colours), **without "insert space"**.

### 7. Touch

| Input | Does |
|---|---|
| Pencil | draws (PencilKit) |
| One finger, drag | **pans first**, even over an element |
| Two fingers | zoom and pan |
| Tap | selects (ink or element), or clears the selection |
| Drag on what is selected | moves it (and the ink it carries) |
| Long press on empty space, then move | lasso (ink and elements) |
| Double tap | the creation menu |
| Two-finger tap | undo |
| Pencil double tap | keeps the system setting |

Dragging from a **connector of a selected shape**: the first time shows
the creation menu; after that it creates, already linked, a sibling like
the last shape created. To refine once used.

### 8. Look

**Liquid Glass for the floating chrome only** (tool picker, pills,
menus); the board stays flat in Atelier's visual language (ADR 0044).
Atelier's ten option colours are the default ink palette. A
**right-handed / left-handed** setting mirrors the floating chrome.

### 9. The first prototype

A **sample workspace** built by the core (`atelier-ffi`): a small tree
of whiteboards with shapes, sticky notes, texts, arrows, a scene and
strokes, a few pages, and a **Thoughts** database of whiteboards (see
the [glossary](../glossary.md)). **No sync** yet: the desktop's sync
(ADR 0083) comes to the iPad in a later step.

## Consequences

- The core gains public API that both apps can use: element records,
  moves that carry ink, lasso and point hits, strokes in a rectangle,
  strokes put by id, a whiteboard undo step. The desktop can adopt the
  ink-on-shapes rule later through the same functions.
- Strokes format 2 is bigger (12–15 bytes a point against 9–11) and
  every app must draw what PencilKit draws: the desktop draws the
  known inks approximately until its renderer learns them; the iPad is
  the reference. Unknown fields and inks are never dropped on save.
- The layout 24 step converts every workspace saved by 0.1.0 when it
  opens, and layout 25 follows it: older versions can't open it
  afterwards (the release notes of the version that ships it must say
  so).
- The iPad depends on PencilKit's undocumented rounding for its exact
  round trip; the app keeps the spikes' round-trip check as a test, run
  on every new iPadOS.
- A ProMotion iPad (120 Hz) and the Pencil Pro (squeeze, roll) are not
  tested yet.
