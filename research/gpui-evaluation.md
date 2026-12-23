# Is GPUI right for Atelier's interface?

> [Home](../README.md) › [Research](README.md)

Study of 2026-10-31, on the `spike/gpui-git` branch of `atelier-desktop`:
the app moved from GPUI 0.2.2 (crates.io, October 2025) to GPUI from Zed's
repository (commit `ba63a02`, 2026-10-31), and three prototypes measure it
(`cargo run --release --example fonts`, `whiteboard`, `motion`). Mac with an
Apple M4, 60 Hz screen.

## Summary

| Question | Answer |
|---|---|
| 1. Sharp text, with a free font | ✅ Fixed. The system font bug of 0.2.2 is fixed in Zed's GPUI, and we now ship **Inter** (OFL) so text is the same on every OS. |
| 2. Whiteboard | ⚠️ Drawing and moving around are smooth; showing thousands of strokes at once costs a lot of memory. Needs a level-of-detail or tile cache, as whiteboards usually do. |
| 3. Stability | ⚠️ Very active (about 45 changes to GPUI in October 2026, over 100 a month before), no crates.io release since October 2025. A year of changes cost us 12 small fixes. |
| 4. Native look | ⚠️ Native menu bar, file dialogs, alerts and window blur; everything else is drawn by GPUI, the same on every OS. No Liquid Glass. |
| 5. Rotate and scale | ✅ For SVG icons and illustrations only, which is all we need. |
| 6. VoiceOver | ✅ New: GPUI now integrates AccessKit (`.role()`, `.aria_label()`), so screen readers can work. Not tested yet. |

GPUI from Zed's repository is the right base for now. It needs one
decision (depend on a pinned git commit, ADR to write) and one piece of work
for the whiteboard (drawing many strokes at once).

## 1. Text

**The problem.** GPUI 0.2.2 sized the glyph images of the macOS system
font (`.SystemUIFont`, San Francisco) a little too small: letter edges were
cut off. Other fonts (Helvetica Neue, Avenir Next) looked right. Zed fixed
it in March 2026 (pull request 47001), after the last crates.io release.
That fix was not enough for big letters: see
[ADR 0106](../adr/0106-a-changed-copy-of-font-kit.md) (December 2026).

**What we did.**

- GPUI from Zed's repository, pinned to one commit. Upgrading cost 12 small
  compile fixes (for example `window.focus(&handle)` now also takes `cx`,
  `Application::new()` became `gpui_platform::application()`).
- **The trap:** the new `gpui_platform` crate draws no text at all unless its
  `font-kit` feature is on (it used to be on by default). Without it, every
  font falls back to an empty text system.
- We ship **Inter** (Rasmus Andersson, OFL 1.1) in `atelier-desktop/assets/fonts/`,
  loaded at startup (`src/fonts.rs`), and use it for the whole interface.
  IBM Plex Sans (Zed's interface font) is shipped too, to compare. A free
  font looks the same on macOS, Windows and Linux, and Apple's San Francisco
  may not be shipped inside an app anyway.
- GPUI now also has a text rendering setting (`set_text_rendering_mode`:
  subpixel or grayscale), useful on non-Retina screens.

**Still to do.** Compare Inter, Geist and IBM Plex in the app (the Figma
page "Polices libres (candidates)" has text styles for each), and pick one.

## 2. Whiteboard

`examples/whiteboard.rs`: an infinite board to draw on with the mouse,
moved with two fingers, zoomed with a pinch (GPUI now has pinch events).
Each stroke is smoothed, turned into triangles once when it is finished,
and only moved and scaled to the view at each frame.

| Case (release build) | Frames | Memory |
|---|---|---|
| 2,000 strokes, zoomed in (a few on screen) | 0 to 3 late frames out of 300, drawing 1.7 ms per frame | 119 MB |
| 8,000 strokes, zoomed in | (not measured) | 230 MB |
| 2,000 strokes, all on screen | 0 late frames | 497 MB at rest, up to 2.8 GB while moving |

Drawing is fast, but each visible stroke costs GPUI about 190 KB of memory
per frame (a stroke is about 400 triangle corners): GPUI's path drawing is
made for a few shapes, not thousands. Whiteboards (tldraw, Excalidraw,
Figma) solve this with:

- **simpler strokes when zoomed out** (fewer points, computed once per zoom
  level);
- **a picture cache**: strokes that don't change are drawn once into tiles
  (images), and the tiles are moved instead of the strokes;
- for the heaviest cases, a dedicated renderer (for example Vello, studied
  in [FigCraft and VectorCraft](figcraft-vectorcraft.md)) drawing into a
  GPUI surface.

The first two fit inside GPUI. To prototype when the whiteboard becomes a
priority.

## 3. Stability

- Zed's GPUI changes every day: about 45 commits touched `crates/gpui` in
  October 2026, more than 100 a month in August and September.
- GPUI is now split into crates: `gpui` (elements, layout, text), and one
  crate per platform (`gpui_macos`, `gpui_windows`, `gpui_linux`, `gpui_web`,
  `gpui_ios`) behind `gpui_platform`. It also runs in a browser (`gpui_web`)
  and on iOS, which is new.
- No release on crates.io since 0.2.2 (October 2025): following Zed's
  repository at a pinned commit is the realistic way, updating it on purpose
  (for example once a month) with our checks and stress tests.
- One year of changes cost us 12 small compile fixes and one trap (the
  `font-kit` feature). Deprecated names (`ScrollWheelEvent` → `ScrollEvent`)
  warn before they disappear.

## 4. Native look

GPUI draws every control itself: buttons, lists and menus look the same on
every OS, like in Zed. What is native:

- the macOS menu bar (`set_menus`) and the Dock menu;
- file open and save dialogs, alerts (`prompt`), system notifications;
- window background: opaque, transparent, blurred (macOS), Mica (Windows
  11);
- the transparent title bar with the traffic lights.

GPUI cannot draw the OS's own controls (AppKit buttons, Liquid Glass): one
design for every OS, with small differences (shortcuts Cmd or Ctrl, window
buttons), is the way. New since 0.2.2: popovers, focus rings
(`focus_visible`), force-touch pressure, system notifications.

## 5. Rotate and scale

Only SVG elements can rotate and scale (`svg().with_transformation(...)`),
on the GPU, without blur. That covers icons, chevrons and small
illustrations, which is all Atelier needs. Other elements can only change
size, position and opacity (see `examples/motion.rs`).

## 6. VoiceOver

New since 0.2.2: GPUI integrates **AccessKit**, the standard Rust library
that talks to screen readers (VoiceOver on macOS, Orca on Linux, Narrator on
Windows). An element can declare its role and label (`.role(Role::Button)`,
`.aria_label("Delete page")`), and GPUI ships an `a11y` example and a guide
(`crates/gpui/src/_accessibility.rs`). Not tested in Atelier yet: the
editor is custom text, so it will need its own work (text, caret,
selection), but the foundation exists.
