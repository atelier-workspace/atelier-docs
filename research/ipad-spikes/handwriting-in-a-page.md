> [Home](../../README.md) › [Research](../README.md)

> Archived on 2026-12-20 from the throwaway spike `atelier-ipad-page-spike`, whose folder was then removed. Its code, screenshots and measure logs are gone; the numbers below are what is kept. Decision: [ADR 0093](../../adr/0093-the-ipad-app.md).

# iPad page spike: an Atelier page where the Apple Pencil is everywhere

Throwaway spike, December 2026. Nothing here is committed. It answers:

> Can an ordinary Atelier page (the core's vertical list of blocks, as on
> the desktop) be written in by hand with the Apple Pencil, with a Pencil
> double tap adding a new text block to type into?

## 1. Design: how handwriting lives in a page

The core has no ink block today: a page is a list of blocks, each holding
text (or a reference: an image, a database, a whiteboard preview). Ink
exists only on whiteboards (strokes in tiles, ADR 0068, extended to
"strokes format 2" by the PencilKit spike). Three ways to bring the Pencil
into a page were compared.

### (a) A handwriting block in the block list

A new block kind, **handwriting**, sits in the list like any paragraph. It
holds its own strokes (format 2, coordinates local to the block) and a
height. On the iPad each handwriting block is drawn by its own
`PKCanvasView`, as tall as the block; writing near its bottom edge makes
the block grow.

- **Reflow**: the ink moves *with* its block. Typing more text in a
  paragraph above pushes the handwriting down, with nothing to recompute:
  strokes are relative to their block, never to the page.
- **Editing as a block**: the ink can be moved, deleted, duplicated,
  indented, copied, undone, synced and put in the Bin by the operations the
  page already has for blocks (`groups`, the clipboard, undo, the CRDT's
  one value per block). It has an id, so links and comments can point at
  it later.
- **Other apps**: the desktop shows the block as a picture of its strokes
  (the B-spline centre line, PencilKit spike), fitted to the text column;
  export can render it as an SVG. Nothing else in the page changes.
- **Interleaving**: text, ink, text, ink, which is how people take notes
  in a lecture. The Pencil double tap ends the current ink block and opens
  a paragraph after it; the next handwriting starts a new ink block below.
- **Costs**: one PencilKit canvas per handwriting block (memory, see
  limits); a stroke cannot cross from one block into another, so a drawing
  that spans a heading and a paragraph is not possible (that is what a
  whiteboard or a whiteboard preview is for); the width of the block's
  drawing area must be decided for narrower screens (we store the width it
  was drawn at and scale down to fit, never reflow strokes).

### (b) One PencilKit layer over the whole page

A single transparent `PKCanvasView` covers the whole scrolling page; text
blocks sit underneath. This is how many "PDF annotation" apps work.

- **Reflow breaks it**: ink is placed in page coordinates. When a block
  above grows (one more line typed, a toggle opened, the window rotated
  to portrait and the text rewrapped, another device's edit arriving),
  everything below moves down but the ink stays where it was: an
  underline now underlines the wrong word, a margin note points at the
  wrong paragraph. Fixing it needs every stroke anchored to a block (and an
  offset inside it) and moved when the layout changes, which is (a) with
  extra steps, and still breaks for a stroke that spans two blocks.
- **Different on every device**: the desktop and the iPad do not wrap text
  identically (fonts, widths), so page coordinates never match across
  devices. The same page would show its ink in different places.
- **Gestures**: the overlay sits on top of the text views, so it must let
  taps through to text while keeping Pencil strokes: workable
  (`drawingPolicy = .pencilOnly`), but every tap on text goes through the
  canvas first.
- **What it does well**: free-form annotation of a fixed layout (a PDF,
  an image). Atelier pages are not a fixed layout.

### (c) Scribble: handwriting turned into text

iPadOS's Scribble lets the Pencil write *into* any `UITextView`/`UITextField`:
the handwriting is recognised and becomes typed text, with no code
(`UIScribbleInteraction` only to tune it). It also handles scratch-out to
delete, circle to select, and a line to insert space.

- **Text stays text**: searchable, syncable, exported, readable on the
  desktop, with no new format. It fits Atelier's blocks perfectly.
- **But the ink is gone**: sketches, maths, diagrams, arrows, crossed-out
  attempts, the look of one's own handwriting cannot be kept. Recognition
  quality depends on the language and the hand (French is supported).
- It only works **inside** a text block: writing on empty space does
  nothing; something must create the block first (the double tap does).

### Choice for this spike

**(a) a handwriting block, plus (c) Scribble in every text block**, which
costs nothing because the text blocks are `UITextView`s.

- (a) is the only one that keeps ink attached to content when the page
  reflows and when the page is opened on another device, and it reuses
  everything the core already does for blocks (ids, order, tree, sync by
  block, undo). (b) would need anchoring to blocks anyway, and still
  cannot survive rewrapping.
- (c) answers "I want to write by hand but end up with text", (a)
  answers "I want to keep my ink". Both are needed; they do not conflict:
  where the Pencil lands decides (on a text block: Scribble; on a
  handwriting block or below the last block: ink).
- Strokes are stored in format 2 so a handwriting block's ink is exactly
  what a whiteboard holds: the same renderers, the same eraser and lasso
  semantics, and later, "move this ink to a whiteboard" is a copy.

### How the prototype stores it (core, in the worktree only)

- `BlockKind::Handwriting` is added **last** (saved pages keep the other
  kinds' numbers).
- `Block` gains a last field, `handwriting: Option<Handwriting>`:
  `Some` for a handwriting block, `None` for every other one (a new page
  invariant, like tables).
- `Handwriting { width, height, strokes }`: the width it was drawn at and
  its height, in points, and its strokes (`Stroke`, format 2) in
  block-local points, back to front by layer.
- The page format and the CRDT block value format are raised (ADR 0009:
  no migrations before the first release).
- In the CRDT the handwriting goes inside its block's value, like a table's
  cells. **Known cost**: one stroke more rewrites the whole block value
  (and, in SQLite, the whole page). Measured below; the real design should
  give each stroke its own CRDT value (see "What the core would need").

## 2. What was built

```text
atelier-ipad-page-spike/
├── vendor/atelier-core   worktree of the core at proto (2d39623), detached, uncommitted:
│                         strokes format 2 (patch from the PencilKit spike) + the handwriting block
├── atelier-ffi/          UniFFI layer: `AtelierPage` (src/page.rs), stroke bytes, Keychain
├── app/Sources/          the iPad app (UIKit in a SwiftUI shell, ~1,500 lines with the stroke code)
├── app/PageSpike.xcodeproj  signed with the first spike's team, for the real iPad
├── scripts/              build-rust.sh, build-app.sh (simulator), build-xcframework.sh (device)
├── measures/             simulator log and screenshots
└── TESTING-ON-IPAD.fr.md the steps for Alexandre
```

### Core (prototype, in the worktree only)

| Piece | Where | What |
|---|---|---|
| `BlockKind::Handwriting` | `src/block/kind.rs` | Last kind (saved number 27); holds no text, no children, no Markdown shortcut. |
| `Handwriting` | `src/block/handwriting.rs` | `width`, `height` (120–4,000 pt), `strokes` back to front; `put_stroke` / `remove_stroke` by id, `front_layer`, `set_height`, `is_valid`. |
| `Block::handwriting` | `src/block/mod.rs` | `Option<Box<Handwriting>>`, last field. Boxed: clippy flagged the import enum holding a `Block` as too large once the ink sat inline, and most blocks hold none. |
| Page operations | `src/page/handwriting.rs` | `index_of_block`, `handwriting(id)`, `insert_handwriting_after`, `change_ink(id, put, removed, height) -> InkChange`. |
| Invariant | `src/page/invariants.rs` | `InvalidHandwriting`: ink only and always on a handwriting block, valid ink. |
| Formats | `src/storage/format.rs`, `src/crdt/page.rs`, `src/storage/page_v18.rs` | Page format 18 → 19, CRDT block value 1 → 2. **Format 18 and block value 1 are still read** (frozen `PageV18`/`BlockV18`): the 0.1.0 golden workspace must keep opening, and since 0.1.0 a raised version needs an upgrade path (ADR 0037), not a refusal. |

Tests added (all pass, with the whole suite: 1,336 unit tests + integration
tests, `clippy --all-targets -D warnings` clean): handwriting rules,
put/replace/remove by id, height limits, insertion keeps the page valid,
ink refused on a text block or with a duplicate id, a page with ink reads
back identical (postcard), a format-18 page reads without ink, the CRDT
copy on another device reads back identical, and the saved bytes of a known
page (one more byte per block: "no handwriting"). The golden workspace's
expected text was re-blessed: its only change is `handwriting: None` on
49 blocks.

`git diff --shortstat` in the worktree, with the format-2 patch:
26 files changed, 838 insertions, 197 deletions, plus 3 new files
(`block/handwriting.rs`, `page/handwriting.rs`, `storage/page_v18.rs`) and
the PencilKit spike's `whiteboard/strokes/saved.rs`. The handwriting part
alone is about 600 lines, half of them tests.

### FFI (`atelier-ffi/src/page.rs`)

`AtelierPage.open(folder, secrets)` opens the workspace (made on first
launch) and the page "iPad page spike" (made with sample blocks if
missing). Then: `blocks()` (id, kind, text, ink size and stroke count),
`ink(blockId)` (strokes as bytes, the PencilKit spike's layout),
`setText`, `setChecked`, `insertParagraphAfter`,
`insertHandwritingAfter`, `deleteBlock`, `changeInk(blockId, put bytes,
removed ids, height?)`, `reset()`. Every edit goes through one helper that
validates the page, rolls back a change that would break it, saves, and
reports the saved page size and timings. Same one-core-thread design as the
earlier spikes. 3 integration tests (`cargo test -p atelier-ffi`): sample
page, text + ink survive reopening with the ink bit for bit, ink refused on
a text block.

### App

- **The page** (`PageViewController.swift`): a `UIScrollView` with a
  vertical stack of block views, a 700-pt column, the toolbar ("New text
  block", "Reset page", a double-tap counter, "Finger draws").
- **Text blocks** (`TextBlockView.swift`): `UITextView` sized by its text
  (title, headings 1–4, paragraph, to-do with a checkbox, bullet; other
  kinds shown read-only). Return adds a paragraph, Backspace in an empty
  block deletes it. Typing is saved at most every 0.4 s. **Scribble works
  with no code**: it is a `UITextView`.
- **Handwriting blocks** (`InkBlockView.swift`): one `PKCanvasView` per
  block, as tall as the block, with the shared `PKToolPicker`. Changes are
  diffed by `PKStroke.id` (the PencilKit spike's approach) and sent as one
  `changeInk`. Writing within 80 pt of the bottom grows the block by
  240 pt past the ink.
- **Ink zone**: below the last block, when it is text, an empty canvas
  waits. The first stroke there creates the handwriting block in the core
  (on the core queue, so strokes that follow before the id comes back are
  queued behind it) and the zone becomes that block.
- **Double tap**: `UIPencilInteraction` → `pencilInteraction(_:didReceiveTap:)`
  adds a paragraph after the *current block* (the last one written or typed
  in), focuses it and scrolls to it. The toolbar button does the same.
  The next handwriting goes into the new zone below it.
- **Gestures**: the Pencil always draws in canvases; the page's pan
  gesture accepts only fingers (`allowedTouchTypes = [.direct]`), and
  `delaysContentTouches = false` so the first points of a stroke are not
  held back. "Finger draws" (on in the simulator) lets a finger draw too.

## 3. Results in the simulator

Simulator "iPad Air M1 (spike)", iOS 27.2, finger as the Pencil. Raw log:
`measures/simulator-spike.log`; screenshots in `measures/screenshots/`.

| Check | Result |
|---|---|
| The page opens with its blocks, tool picker shown | Yes |
| Writing below the last block makes a handwriting block | Yes (`handwriting block made`, then each stroke `added=1`) |
| Several strokes in a row, before the block's id is back | Yes, queued behind the creation |
| "New text block" (the double tap's action) | Paragraph after the current block, cursor in it, keyboard up |
| Typing in it | Saved (`text … chars=27`) |
| Next handwriting below the new paragraph | Yes: a second handwriting block |
| Reflow: three lines typed above a handwriting block | The ink moved down with its block, unchanged (screenshot) |
| Growth: a stroke near the bottom edge | The block grew from 360 to 549 pt, the blocks below moved |
| Persistence (kill and relaunch) | Every block, text and stroke back (`9 blocks · 3 strokes`) |
| Scripted run (`-reset -demo`) | `… p() | ink(2) | p(Typed after the handwriting) | ink(1)` |
| Pencil double tap, Scribble, palm, real Pencil latency | **Not testable in the simulator**: on the iPad (section 4) |

Timings (simulator on an Apple-silicon Mac, so faster than an iPad): one
ink change 0.4–4.3 ms to save (one at 12 ms), one text save 0.5–4 ms (one
at 16 ms), reopening 12–87 ms (first launch with workspace creation:
3.5 s, cold simulator). The whole page is rewritten on each save: 0.7 KB
(sample page) to 2.3 KB with three strokes.

### Problems met, and what they teach

1. **Ink invisible in a canvas that is part of a page.** A `PKCanvasView`
   given its drawing before it had a size drew nothing, ever (PencilKit's
   log: "Skipping updateTilesForVisibleRectRendering … frame {0, 0}").
   Fix: once the block has its size, set `contentSize` to it and set the
   drawing again. This is also what happens when the block grows, so
   **growing re-renders the whole drawing** (cheap with a few strokes, to
   watch with dense pages).
2. **The canvas is a scroll view inside a scroll view.** It must never
   scroll (content = its size, no bounce); the page scrolls.
3. **First responder and the tool picker.** The tool picker shows only
   while a canvas is first responder: it disappears while a text block is
   edited (the keyboard takes its place) and has to be brought back when
   the keyboard goes. Making a canvas first responder **during** a stroke
   delayed that stroke's drawing in the simulator; the app now does it when
   the stroke ends.
4. **Touches after the keyboard closes**: a stroke drawn right as the
   keyboard was going away was drawn late (saved, shown after a relayout).
   Possibly a simulator effect; to watch on the device.

## 4. On Alexandre's iPad

Built with Xcode (Release, signed automatically with the team of
`atelier-ipad-spike`, bundle id `app.atelier.ipad-page-spike.fx98`) and
installed with `devicectl` (first attempt failed with a dropped connection,
the second installed). Test steps: `TESTING-ON-IPAD.fr.md`.

Alexandre ran the twelve tests of `TESTING-ON-IPAD.fr.md` on his iPad Air
M1 with an Apple Pencil 2 (log: `measures/device-spike.log`).

| Test | Result |
|---|---|
| Page opens, tool picker | OK |
| Writing below the last block, block growth | OK |
| Pencil double tap | **Works, but not right** (see below) |
| Scribble in the new paragraph | OK |
| Next ink below the paragraph, double tap mid-page | OK |
| Ink follows its block when text grows | OK |
| Finger scrolls without drawing, palm while writing | OK |
| Tools (eraser, lasso…), persistence, rotation | OK |

Opening the page on the device: 11–128 ms. His verdict: "a great start
for what I expect".

**The double tap.** Two problems:

1. It fights the system setting. His Pencil's double tap is set to
   "switch to the eraser" (`preferredTapAction = 1` in the log), and
   PencilKit's canvas applies that setting by itself. So one double tap
   both switched the tool **and** added a paragraph. Apple's guidance is
   that an app follows the user's choice; giving the double tap a
   different meaning surprises him.
2. One double tap was sometimes received twice (16:27:28 in the log: two
   `didReceiveTap` in the same second, two paragraphs). The handler has no
   guard against a repeat.

For the real app: keep the double tap to the system's meaning, and give
"new text block" its own gesture or button (a button next to the tool
picker, a tap with the Pencil in the empty space below the last block, or
Return-like: a short horizontal stroke at the end of the ink). To decide
with Alexandre.

## 4b. Reading the handwriting (preview, added after the first iPad test)

Alexandre asked for a plain-text preview of what a handwriting block says,
easier to read again, copy and edit, and for a block holding writing, a
drawing, then writing to show those parts apart. **The ink is never
replaced**: it stays the block's only saved data, still written and
erased by hand. Everything below is worked out again from the strokes.

How it works (`app/Sources/InkReading.swift`, app only, no core change):

1. **Sections.** The strokes are sorted by their top and grouped: a stroke
   joins the section above when it starts less than 40 points (about one
   empty line) below it. Each section is a horizontal band of the block.
2. **Recognition.** Each section is drawn as a picture, dark ink on white,
   and given to the system's text recognition (Vision,
   `VNRecognizeTextRequest`, accurate level, French and British English,
   on the device, no network). It runs one second after the Pencil rests,
   and when the block is shown; an older reading that ends late is
   dropped.
3. **Kind.** A section is **writing** when its recognised lines cover at
   least 30% of its picture with a mean confidence of at least 0.35;
   otherwise it is a **drawing** (any words read in it are kept, as
   labels).
4. **Display.** A faint frame around each section, blue "Text" or orange
   "Drawing", behind the ink. Below the ink, a "Recognised text
   (preview)" panel: the writing as plain, selectable text, a drawing as a
   grey "[Drawing]" line. "Copy" puts the text on the clipboard; "Insert
   as text" adds one Paragraph per writing section after the block. The
   ink stays.

In the simulator (`-reset -demo-reading`, `measures/simulator-reading.log`,
`measures/screenshots/simulator-reading.png`): letters drawn by code from a
rounded font's outlines, a box → circle diagram, more letters. Three
sections found, `text(Shopping list for Sunday) | drawing() | text(Call the
bakery at noon)`, confidence 1.0 on both lines, about 1 s per reading of
the whole block. "Insert as text" made the two paragraphs. Neat outlined
letters are much easier than real handwriting: **the real test is
Alexandre's hand, in French, on the iPad.**

On Alexandre's iPad (tests 13 to 17 of `TESTING-ON-IPAD.fr.md`, log
`measures/device-reading.log`):

| Test | Result |
|---|---|
| Writing / diagram / writing in one block (French) | Works, but **the empty space needed between parts is too large** |
| Recognition quality, French and English, normal handwriting | "Works quite well" |
| A small diagram with text to its right | **Classed as text** (one band, the text dominates) |
| Copy, Insert as text | "Top" |
| Update after erasing | "Spot on" |

A reading of a whole block takes 200–480 ms on the iPad Air M1 (about
1 s in the simulator). His lines of writing are 80–130 points tall;
Vision often gives handwriting a confidence of exactly 0.5.

Two fixes follow from it (not built yet):

- **A smaller gap, then merging.** Cut at a much smaller empty space
  (about 15 points), read each piece, then join back next pieces of
  writing that are less than about half a line apart. A paragraph of
  several lines stays one part; a diagram needs only a small space.
- **Columns inside a band.** Within a band, cut again where an empty
  vertical strip (about 40 points wide) separates the ink, and classify
  each column: a diagram with a note on its right becomes a drawing and
  a text side by side.

Known limits of this first cut:

- Sections are horizontal bands only: a drawing with writing beside it
  (a margin note) is one section, classed by whichever dominates.
- Writing that touches a drawing (a label on an arrow) joins its section.
- Each reading reads the whole block again; a long block should read only
  the sections that changed.
- The preview is not saved: it is read again at each launch (about 1 s a
  block, off the main thread).
- PencilKit recognises handwriting itself (its lasso can copy as text),
  but no public interface gives that text to the app, hence Vision.

For the core, if kept: a derived, per-device field (not synced, or synced
as a cache) holding each section's rectangle, kind and text, so that
search, the desktop app and exports can use the words of handwriting
without reading the ink again.

## 5. Limits

### Scrolling against drawing

The rule here is simple and Apple's own: **the Pencil writes, the finger
scrolls**. The page's pan accepts only fingers; canvases draw with
`.pencilOnly`. What it costs:

- No finger drawing in a page (an option could turn it on, as in Apple's
  Notes, at the price of two-finger scrolling over ink).
- A Pencil drag can never scroll the page: writing near the bottom of
  the screen needs a finger to scroll first. Auto-scroll while writing
  low on the screen would help.
- Scribble and handwriting split the page by **where the Pencil lands**:
  on a text block it is Scribble (text), on a canvas it is ink. Writing a
  long line that starts in ink and drifts over a text block stays ink
  (the stroke belongs to the view it began in), but the next stroke on the
  text becomes Scribble. Clear zones matter.

### Palm rejection

PencilKit rejects the palm in its own canvases once a Pencil is in use,
and with `.pencilOnly` a palm is not a pen. But a palm resting on the
**page** is a finger: it can start a scroll, or tap a text block and pop
the keyboard, while writing. Not seen in the simulator (no palm); the
device test asks for it. A real app may need to ignore finger touches on
the page while the Pencil is down (and shortly after).

### One PencilKit canvas per handwriting block

- Memory: PencilKit keeps tiles only for the visible part of each canvas,
  and a canvas with no ink costs little. But a long page of many
  handwriting blocks keeps every canvas alive in this spike (a
  `UIStackView`, no reuse). A real page needs a list that creates block
  views when they come on screen (a collection view), with canvases
  rebuilt from the core's strokes, as the desktop already does for blocks.
- Each canvas has its own drawing and undo: PencilKit's undo across
  blocks, and after a rebuild, is not usable (the PencilKit spike's
  finding stands). Atelier's own undo, through the core, is needed.
- The tool picker is shared, so the tool stays the same from block to
  block, as it should.

### Block reflow

- Ink moves with its block: verified. Text reflows, ink never does.
- **Width**: the ink keeps the width it was drawn at (700 pt here). On a
  narrower window (Split View, portrait iPad mini) the block must scale the
  drawing down (`zoomScale` of the canvas), never cut or reflow it. Not
  done in the spike: the column is fixed at 700 pt, which fits an iPad Air
  in both orientations.
- A stroke cannot cross from a handwriting block into the next block.

### Scribble against ink

- Scribble gives text, searchable and readable everywhere, but loses the
  handwriting. Ink keeps it, but is not searchable: a real app would run
  handwriting recognition on ink blocks for search (Vision /
  PencilKit's recognition, which the log shows PencilKit already runs on
  the drawing) and store the recognised text next to the strokes, never
  instead of them.
- Scribble needs the system setting on and a text block under the Pencil:
  the double tap's paragraph gives it one.

### Saving cost (measured)

- SQLite: every change rewrites the **whole page** (1–2 KB here).
- CRDT: the ink is one block value, rewritten whole by each stroke. Loro
  keeps the history, so the saved document grows about with the square of
  the strokes (test `measure_history_growth_of_ink_in_one_block_value`,
  60-point strokes):

  | Strokes | Page (postcard) | CRDT snapshot |
  |---|---|---|
  | 25 | 15.6 KB | 13.7 KB |
  | 50 | 31.2 KB | 39.2 KB |
  | 75 | 46.7 KB | 76.4 KB |
  | 100 | 62.3 KB | 125.7 KB |

  At a few thousand strokes (a long lecture) this is megabytes of history
  per page. Acceptable for a spike, not for the product.

## 6. What the core would need (ADR material)

1. **A handwriting block kind**, last in `BlockKind`, holding no text and no
   children, with its ink beside the block (`Block::handwriting`, boxed),
   validated like tables.
2. **Ink as one CRDT value per stroke**, not inside the block value:
   a Loro map per handwriting block (stroke id → stroke bytes, format 2),
   so a stroke added on the iPad and one erased on the desktop merge, and
   history grows with the strokes, not their square. Same idea as one
   value per block (ADR 0082).
3. **Saving ink apart from the page in SQLite**, like whiteboard tiles
   (ADR 0068), so a stroke does not rewrite the page's text, and the page
   list and search never load ink.
4. **An upgrade step** (`migrations/layout_24`) for the new page format,
   since 0.1.0 is released (ADR 0037); the spike only reads format 18.
5. **Width and scaling rules**: the drawn width saved with the block, and
   every app scales the ink down to fit, never reflows it.
6. **Undo through the core** for ink (the PencilKit spike's
   recommendation), so undo works across blocks and after a sync.
7. **Recognised text** of ink for search (optional field, derived, never
   the source of truth).
8. **Desktop**: draw handwriting blocks read-only first (the B-spline
   renderer from the PencilKit spike's notes), editing later.
9. **Export**: an SVG of the strokes in HTML and Markdown exports
   (the spike writes a placeholder).

## How to run it again

```bash
TARGETS="aarch64-apple-ios-sim aarch64-apple-ios" scripts/build-rust.sh
scripts/build-app.sh                 # simulator: build/simulator/PageSpike.app
SKIP_RUST=1 scripts/build-xcframework.sh
open app/PageSpike.xcodeproj         # Run on the iPad
```

Launch arguments (simulator): `-reset` (sample page again), `-demo`
(writes ink, adds a paragraph, types, writes again, and logs the blocks).
Results go to the console and to `spike.log` in the app's Application
Support folder.
