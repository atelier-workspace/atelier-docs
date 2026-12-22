# ADR 0103: A tablet mode for the desktop's whiteboards

- **Status**: accepted (2026-12-22); **the pen and the fingers have not
  been tried on real devices yet**
- **Revised by [ADR 0104](0104-grain-and-chisel-tip-inks.md)**: the pencil
  has its grain, and is in the ordinary toolbar too.
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-desktop`: `editor/whiteboard_tablet.rs`,
  `whiteboard_pens.rs`, `whiteboard_strokes.rs`, `src/tablet_input/`
  (branch `feat/whiteboard-tablet-mode`).

## Context

On the iPad, PencilKit gives the ink, the tools and the gestures
([ADR 0093](0093-the-ipad-app.md)). A Linux touch screen or a graphics
tablet deserves as much of that as possible. The desktop only had a mouse's
pen: one width, no pressure. GPUI passes on neither the pressure of a pen nor
the fingers on a touch screen, on macOS and Linux alike.

## Options

**Where the mode lives**

1. **Always on, when a pen is detected.** Nothing to find, but the screen
   changes by itself, and detection differs on each system.
2. **A toggle**, remembered on each device. Chosen.

**How to read the pen on Linux**

1. **Change GPUI** (a fork). Everything in the right place, but a fork to
   maintain at each update.
2. **Read the devices directly** (`/dev/input`). Needs permissions the user
   would have to give.
3. **Join GPUI's Wayland connection as a guest**, with our own queue.
   Chosen: Wayland's library plans for it, and nothing in GPUI changes.

## Decision

### 1. The mode

A button at the end of the toolbar, and a line in the board's options. It
holds for every whiteboard of the device. It brings a bar on the left, with
buttons big enough for a finger: **pen, pencil, highlighter, fine liner,
eraser, lasso, undo, redo**. The pens leave the toolbar. The five sizes and
the ten colours of the tool in hand are above the toolbar. The style bar of a
selection gains "Duplicate" and "Delete": there may be no keyboard.

### 2. The ink

- The pen and the pencil follow the **pressure**; the pencil also widens
  when it leans. Without pressure, they follow the **speed** of the hand.
- The fine liner keeps one width; so does the highlighter.
- Each point is saved with its pressure, its tilt and its width, in the
  format the iPad's ink already uses: **no change to the saved format**.
- **Held still for half a second** at the end of a line, the drawing becomes
  a real shape, or the line becomes straight. The core recognises it, as on
  the iPad.
- **The lasso** selects what is wholly inside its line. Dragged from inside
  the selection, it moves it.

### 3. The pen and the fingers

| | Pen: pressure, tilt, eraser end | Fingers |
|---|---|---|
| macOS (graphics tablet) | yes, read from the system's events | - |
| Linux, Wayland | yes (`tablet-v2` protocol) | yes (`wl_touch`) |
| Linux X11, Windows | no: a mouse, the lines follow the speed | no |

On Wayland:

- the pen's first button erases, the second is a right click;
- **a finger never writes**: it moves the board, selects with a tap, and
  drags what is selected or what the tool in hand places. Held still, it is
  a right click;
- two fingers move and zoom; two tapped together undo, three redo;
- while the pen is near, and 0.4 s after, the fingers do nothing: that is
  the palm.

### 4. Dependencies

On Linux only: `wayland-client`, `wayland-protocols` (MIT) and
`raw-window-handle` (MIT OR Apache-2.0 OR Zlib). GPUI already compiles the
three of them, in the same versions. The alternative was a fork of GPUI. On
macOS, one more feature of `objc2-app-kit`.

## Consequences

- What PencilKit does and this doesn't: the texture of the pencil, tuning a
  shape before lifting the pen, predicting the line ahead of the pen, the
  ruler, the preview of a hovering pen.
- With the mode on, on Wayland, the pen and the fingers no longer go through
  the system's mouse. The scroll of a finger has no momentum, and moving the
  window by its title bar with the pen may not work.
- What came from Wayland is looked at every 4 ms while something touches,
  every 16 ms otherwise, and never when the mode is off.
- To check on real devices: the pressure curve, the palm, the size of the
  buttons, the cursor of the pen.
