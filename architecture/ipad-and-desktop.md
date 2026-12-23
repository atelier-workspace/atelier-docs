# The iPad's core and the desktop

> [Home](../README.md) › [Architecture](README.md)

What the core gained for the iPad app ([ADR 0093](../adr/0093-the-ipad-app.md)),
and what the desktop had to change to build against it. Both are merged into
`proto` since 2026-12-22. This
page was written on 2026-12-20 from a real `cargo check --all-targets` of
`atelier-desktop` (`proto`) against that core: **14 errors in 5 files, all
in the whiteboard code**. Nothing else in the desktop breaks.

> **Update, 2026-12-22**: the desktop builds
> against this core. Done: the 14 errors, sticky notes, the new inks'
> drawing, transforms, ink carried by shapes, arrows held by ink
> ([ADR 0099](../adr/0099-sync-on-the-ipad.md)). A tool makes sticky
> notes ([ADR 0101](../adr/0101-a-shorter-whiteboard-toolbar.md)). Left: a swatch for a free colour, `add_connector` for new arrows, eraser
> masks.

## What changed in the core

| Change | Where | Why |
|---|---|---|
| **Strokes format 2**: points in `f32`, `force` instead of `pressure`, a free colour (`StrokeColor`), eight inks (`StrokeTool`), brush values, transform, eraser mask, random seed, engine ids. Format 1 is still read. | `whiteboard/strokes.rs`, `strokes/saved.rs` | PencilKit's ink is kept bit for bit |
| **Layout 24** rewrites every saved tile in format 2; **layout 25** drops older readers (sticky notes). Raising them is a migration ([ADR 0037](../adr/0037-data-migrations-from-the-first-release.md)). | `storage/migrations/layout_24.rs`, `layout_25.rs`, `storage/sqlite.rs` | an older Atelier can't open a workspace the iPad wrote |
| **Layout 26** writes every whiteboard in format 4: an arrow gains the font of its text, set by `Whiteboard::set_arrow_font` (`set_arrow_font` in `atelier-ffi`), for the arrows that have text ([ADR 0108](../adr/0108-a-font-for-the-text-of-an-arrow.md)). | `whiteboard/saved.rs`, `storage/migrations/layout_26.rs` | the same three fonts as shapes and texts |
| **`ShapeForm::StickyNote`**, a new last variant: a filled rectangle is no longer taken for a note. | `whiteboard/element.rs` | the iPad needs to tell them apart |
| **Element records**, **picking** (what is at a point, what is in a lasso, strokes in a rectangle), **moves that carry ink** (a stroke with three quarters of its line on a shape moves with it). | `whiteboard/records.rs`, `picking.rs`, `editing.rs` | the hit and ink rules are the core's, not each app's |
| **Shape recognition**: a drawn rectangle, ellipse, diamond or triangle becomes a real shape in one undo step. | `whiteboard/recognise.rs` | the iPad's "hold to perfect" |
| **Editing a shape's look**: `Whiteboard::set_shape_form` and `set_shape_filled` (shapes only; arrows, texts, cards and ink are ignored, a sticky note keeps its form and never becomes a shape, and no shape becomes a note), and `atelier-ffi`'s `set_shape_form`, `set_shape_filled` and `set_color` (which also recolours ink and says which strokes changed). One undo step each; the arrows a shape holds keep following it, as they hold the element, not its outline. The frame takes the new form's proportions, and `ResizeHandle::drag_guided` (`drag_frame` in `atelier-ffi`) is the resize of a finger ([ADR 0098](../adr/0098-resizing-shapes-on-the-ipad.md)). Nothing for sync: an element is one Loro value, so two devices changing the same shape resolve last-writer-wins, like its text or its colour. | `whiteboard/element.rs`, `editing.rs`, `atelier-ffi/src/workspace.rs` | the iPad's form, fill and colour pickers |
| **What holds arrows** ([ADR 0095](../adr/0095-what-holds-an-arrow.md)): an arrow's end can be held by a stroke, moves with `rebind_connector_end` (found by `connector_end_at`), no two arrows join the same two connection points (`add_connector`, [ADR 0097](../adr/0097-several-arrows-between-two-holders.md)), and an arrow without a label goes with what held it. `atelier-ffi` has the same calls, plus `anchors_near`; its `connect` takes strokes. | `whiteboard/holding.rs`, `atelier-ffi/src/workspace.rs` | arrows pulled on the iPad |
| **`Workspace::start_whiteboard_undo_step`** | `workspace/history.rs` | undo for ink and elements together |
| **Reading a page** ([ADR 0100](../adr/0100-reading-pages-on-the-ipad.md)): `page` gives blocks and styled runs ready to draw, `asset` the bytes of an image or file; `shown_names` words an untitled or deleted document. The desktop keeps its own copy of that wording. | `workspace/shown_names.rs`, `atelier-ffi/src/page.rs` | pages on the iPad |
| **`atelier-ffi`** (UniFFI, the core's own thread, Keychain callback, sample workspace, upgrade of an older workspace when it opens) and `scripts/build-ios.sh` | `atelier-ffi/`, `tools/uniffi-bindgen/` | the iPad's only door; the core itself never depends on UniFFI |

## What the desktop must change

The errors, by file:

| File | Error | Fix |
|---|---|---|
| `editor/whiteboard_tools.rs` | `ShapeForm::StickyNote` not covered (a `match` on forms); `BoardTool` can no longer be `Copy` (`StrokeTool::Other(String)` holds a `String`); `BoardTool::Write` matched on only the old tools | Decide how the desktop draws and creates a sticky note (today: a filled yellow rectangle: draw it as a `StickyNote` form and create notes with it). Drop `Copy` from `BoardTool` (clone where needed). |
| `editor/whiteboard_strokes.rs`, `whiteboard_gestures.rs` | `match` on `StrokeTool` covers only pen and highlighter | Draw the new inks "approximately until the renderer learns them" (ADR 0093): use `StrokeTool::drawn_as()` to fall back to a pen or highlighter. Colour: `StrokeColor::Named` / `Rgba` instead of `OptionColor`. |
| `editor/whiteboard_strokes.rs`, `stress_whiteboard.rs` | building a `Stroke`: missing `engine`, `mask`, `random_seed`, `transform`; `started_at` is `f64`; colour is `StrokeColor` | Set the new fields to their empty values (`None`, `0`); convert the clock. A helper in the core for "a plain stroke" would save repeating it. |
| `editor/whiteboard_style_bar.rs` | the style bar's colour is `Option<StrokeColor>`, not `Option<OptionColor>` | Show a free colour (a custom swatch) or the nearest option colour. |
| Points | `StrokePoint` is `f32` (`x`, `y`, `time`), `pressure` became `force`, tilt's `altitude` is `u16` | Where the desktop reads points (drawing, the stress test) convert units; `StrokePoint::pressure()` gives `0.0..1.0`. |

Then, not enforced by the compiler:

1. **Drawing rules to learn**: a stroke with engine values is drawn
   `tip width - INKING_ENGINE_EDGE` wide; a stroke's `transform` and `mask`
   must be applied or the iPad's strokes look wrong.
2. **Ink carried by shapes**: moving a shape on the desktop should call the
   core's moves that carry ink, so a note written on the iPad keeps its words
   on the desktop too (ADR 0093 §5, "the desktop can adopt the rule later
   through the same functions").
3. **Undo**: use `start_whiteboard_undo_step` instead of its own snapshots if
   the desktop wants the same one-step drags.
4. **Golden workspace**: `tests/fixtures/workspaces/v0.1.0/expected.txt`
   changed; the desktop's own tests that read it must follow.
5. **Release notes** of the version that ships layouts 24 and 25 must say
   older versions can no longer open the workspace.
6. **Arrows held by ink**: `anchors_near` offers strokes too, so an arrow
   already snaps to them. `whiteboard_marks.rs` draws a dot through
   `board.element(…)`: it must use `Whiteboard::anchor_of`, or that dot
   doesn't show. `whiteboard_gestures.rs` (`arrow_start_place`) too.
   Drawing many arrows: `connector_paths` looks for their holders once.
   A new arrow goes through `Whiteboard::add_connector`, not
   `add_element`, so that no two arrows lie on the same two points.
7. **Sync**: done since, see [ADR 0099](../adr/0099-sync-on-the-ipad.md).
