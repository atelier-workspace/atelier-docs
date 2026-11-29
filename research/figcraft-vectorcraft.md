# FigCraft and VectorCraft

> [Home](../README.md) › [Research](README.md)

- **Date**: 2026-10-30
- **Repositories**: [storytold/figcraft](https://github.com/storytold/figcraft),
  [storytold/vectorcraft](https://github.com/storytold/vectorcraft)
- **Question**: how do they handle vector drawing, stylus input and
  performance, and can it help us build Atelier's whiteboards (see
  [whiteboards](../product/features/whiteboards.fr.md))? Can we reuse their
  code?

## What they are

Two native desktop apps from the ArtCraft team, in early alpha and active
development:

| | FigCraft | VectorCraft |
|---|---|---|
| Like | Figma (interface design) | Illustrator (vector illustration) |
| Language | 100% Rust | 100% Rust |
| Platforms | macOS, Windows, Linux, FreeBSD, web (WebAssembly) | same |
| License | MIT OR Apache-2.0 | MIT OR Apache-2.0 |
| UI toolkit | egui 0.37 + eframe | egui 0.37 + eframe, wgpu |
| Canvas rendering | tiny-skia (CPU) | vello_cpu (CPU, SIMD, multithreaded) |
| Geometry | kurbo, linesweeper (booleans) | kurbo, own `pathops` |
| Text | skrifa, HarfRust | skrifa |
| Document model | persistent map (`imbl`): cheap undo snapshots | structural sharing: unlimited undo |

## What we learned

### 1. Their architecture is the one we chose

"Engine first": a pure-data document model and a command engine, with a thin
UI on top that could be swapped. They check the layering between crates at
build time (`cargo xtask layers`), like our `check.sh` keeps UI libraries out
of `atelier-core`. Tools only emit commands; the geometry runs in the engine,
so every gesture can be replayed. This confirms our core / app split and our
plan to route edits through commands (undo, sync).

### 2. Fast vector rendering: draw the canvas off the UI thread

VectorCraft announces 20,000 shapes rendered in about 27 ms at full retina
resolution, with the interface staying at 120 fps. How (from
`docs/architecture.md` and `crates/render`):

- the canvas is **rasterized on the CPU by `vello_cpu`** on worker threads,
  **off the UI thread**; the GPU only composites the result;
- a **view transform** maps document coordinates to pixels: zooming and
  panning are just a different transform;
- objects outside the view are **culled** by their bounds;
- **caches per object and per effect**, kept while panning (an LRU frame
  cache).

**For Atelier**, this solves the limits we found in GPUI for whiteboards (no
global zoom of a group of elements): the board would be rendered into an image
by `vello_cpu` in the background, at the current zoom, and GPUI would only
display that image, with native GPUI elements on top for interactive cards
(text blocks, page links) if needed. GPUI stays in charge of the window, the
editor and the panels.

### 3. Stylus pressure without changing the UI toolkit

winit (under egui) delivers a pen as a plain mouse, without pressure: the
same limit as GPUI. VectorCraft reads the pressure **directly from the
operating system**, next to the toolkit, and feeds it to its canvas
(`apps/vectorcraft/src/`):

| Platform | Technique | File |
|---|---|---|
| macOS | AppKit local event monitor: reads `pressure` on tablet events before the toolkit handles them, and turns off mouse event coalescing so every pen sample arrives | `mac_tablet.rs` (~275 lines) |
| Windows | `WM_POINTER` messages (Windows Ink): pen contact, barrel button | `windows_stylus.rs` (~450 lines) |
| Linux | XInput2 raw events on a second X connection: X11 and XWayland, **not native Wayland** | `tablet.rs` (~420 lines) |

The same technique could work beside GPUI: an app-level event monitor
doesn't depend on the toolkit. Pen input on desktop isn't planned yet
(handwriting happens on tablets), but this keeps the door open without
forking GPUI.

### 4. Pressure-varying strokes

VectorCraft's `brush` crate turns a brushed stroke into filled geometry
(`stroke_pieces`), with calligraphic and bristle brushes; the pencil tool
records pressure per point. That's the shape of what we need to display
handwritten strokes coming from the iPad.

### 5. Other ideas worth borrowing

- **Keyboard shortcuts**: an editor for user overrides, conflict detection,
  presets, import and export, and one keymap consulted by menus, tooltips and
  the dispatcher (`crates/ui-egui/src/shortcut_editor.rs`, `keymap.rs`). Close
  to our [configuration file](../product/features/settings.fr.md) idea.
- **Never crash**: no `unwrap`, `expect` or `panic` in shipped code, enforced
  by clippy; each command runs behind a guard, so a bug fails one action, not
  the session.
- **Accessibility** through AccessKit, **i18n** with one catalog file per
  language.
- **3D preview**: VectorCraft has a `three-d` crate (revolve, extrude, painter's
  algorithm, no GPU). Relevant to the far-backlog "3D model preview" block.
- **A data point for the UI decision**: both apps reach a polished, native
  result with egui + wgpu. (GPUI was kept on 2026-10-31, ADR 0006; egui
  stays a reference, for example for the whiteboard renderer.)

## Can we reuse their code?

**Legally, yes.** MIT OR Apache-2.0 is compatible with our AGPL. Copying or
adapting a file means keeping its copyright and license notice, and listing
it in a `NOTICE` / `ATTRIBUTION` file.

**In practice, three levels:**

| Level | What | Verdict |
|---|---|---|
| Depend on their crates | `vectorcraft-render`, `vectorcraft-brush`… | ❌ Not published on crates.io, tied to their own document model and egui UI. Too coupled. |
| Use the same libraries | `vello_cpu`, `kurbo`, `peniko` (Linebender, Apache-2.0 / MIT), `skrifa` | ✅ The real gain: battle-tested building blocks, already chosen and tuned by them. |
| Adapt specific files, with attribution | Stylus readers (macOS, Windows, Linux), pressure-stroke geometry | ✅ When we get there, worth more than starting from scratch. Note: the stylus readers themselves come from their "PhotoCraft" project. |

## Proposed next steps

1. **Whiteboard prototype (phase 0)**: render strokes with `vello_cpu` off the
   UI thread and display the image in GPUI; measure 5,000 strokes, zoom and
   pan, and compare with drawing directly with GPUI's `PathBuilder`.
2. New dependencies (`vello_cpu`, `kurbo`) need approval, as always, when the
   prototype starts.
3. Keep their shortcut system in mind when we design our configuration file.
