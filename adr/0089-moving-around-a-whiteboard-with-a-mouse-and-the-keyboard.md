# ADR 0089: Moving around a whiteboard with a mouse and the keyboard

- **Status**: accepted (2026-12-18); revised the same day (the wheel's
  zoom, see the end)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0033](0033-command-registry-and-keyboard-layouts.md)
  (a symbol typed alone is never adapted to the layout),
  [ADR 0034](0034-trackpad-gestures-and-haptic-feedback.md) (the mouse
  wheel zooms a board, with the trackpad's light click).
- **Builds on**: [ADR 0025](0025-whiteboard-skeleton.md) (the board's
  camera, its zoom range and its zoom menu),
  [ADR 0067](0067-elements-on-a-whiteboard.md) (the tools taken by a
  letter, the `Board` key context).
- **Implementation**: done on 2026-12-18, in `atelier-desktop` only:
  `editor/whiteboard_panning.rs` (new), `whiteboard_view.rs`,
  `whiteboard_gestures.rs`, `whiteboard_zoom.rs`, `whiteboard_marks.rs`,
  `editor/mod.rs`, `shortcuts_screen.rs`, `commands/mod.rs`,
  `commands/keyboard.rs`, `theme/whiteboard.rs`.

## Context

A board could only be moved around with a trackpad: two fingers scroll it,
a pinch (or Cmd and scrolling) zooms. With a mouse, its wheel moved the
board up and down, and nothing zoomed without holding Cmd. Alexandre asked
for four things: Space with a drag moves the board, the wheel zooms around
the pointer, `+` and `-` zoom, and a drag with the middle button moves the
board.

What GPUI (pinned revision) gives:

- **Scroll events** carry their delta as `ScrollDelta::Pixels` or
  `ScrollDelta::Lines`. On macOS, `Pixels` when the device scrolls
  precisely (`hasPreciseScrollingDeltas`: a trackpad, a Magic Mouse),
  `Lines` otherwise (a mouse's wheel). On Wayland, `Pixels` for a touchpad,
  `Lines` for a wheel's notches. **On X11, always `Lines`**, a touchpad
  included.
- macOS and X11 already turn Shift with a wheel into a sideways scroll.
- **Keys**: a binding without modifier is also matched by the character
  the key typed (`Keystroke::should_match` compares the binding's key with
  the typed `key_char`). A binding `+` is run by Shift+= on a US or French
  keyboard, and by the `+` key alone on a German one.
- macOS's table of key equivalents (used by
  [ADR 0033](0033-command-registry-and-keyboard-layouts.md)) moves keys
  **by their place** for shortcuts with Cmd: on "French - PC" it moves `-`
  to the `)` key, on German `=` to the `*` key. Used on `-` alone, it would
  bind the wrong key.
- **Releasing Space** comes as a key-up event; when the window goes to the
  back with Space held, the release is never heard. GPUI draws the window
  again when it goes to the back.
- The window's cursor can be set for the whole window
  (`set_window_cursor_style`), as the closed hand of a drag already is.

## Options

**Telling the wheel from the trackpad**

1. **`Lines` is a wheel, `Pixels` a trackpad.** What the system says;
   wrong only on X11.
2. Guess from the values (a wheel's notches are whole lines): unreliable,
   since macOS speeds the wheel up in fractions.
3. A setting ("the wheel zooms" or "the wheel scrolls"): one more choice
   for the user, for a problem only X11 has.

**The wheel's modifiers**

1. **The wheel zooms; Shift+wheel moves sideways; Option+wheel moves up
   and down; Cmd+wheel zooms too** (as Cmd with the trackpad does).
2. The same without Option+wheel: up and down only with Space or the
   middle button.

**The zoom keys**

1. **`+` and `-` alone**, on a board while nothing is typed, like the
   letters of the tools; `0` back to 100 %.
2. Cmd+`+` and Cmd+`-`, or both; Shift+1 to show everything.

**Where the keys land**

1. **Steps**: 10, 25, 50, 75, 100, 150, 200, 300, 400 %. Round numbers,
   100 % among them.
2. A factor (×1.25) at each press.

**Binding `+` and `-` on every layout**

1. Adapt them through the layout's table, like every shortcut: wrong on
   the layouts that move them.
2. **A symbol typed alone is never adapted**: it means "the key that types
   it", which GPUI already matches.
3. A flag on each shortcut of the registry ("by character"): the same
   result, with a choice to make for every line.

## Decision

Option 1 each time, and rule 2 for the symbols (Alexandre's choices,
2026-12-18).

- **Scrolling a board** (`board_scroll`):
  - a trackpad (`Pixels`) moves the board, and zooms with Cmd: unchanged;
  - a wheel (`Lines`) zooms around the pointer, by ×1.15 a notch, in the
    direction it would scroll a page (it follows the system's "natural
    scrolling", as Cmd with the trackpad does);
  - Shift+wheel, or a wheel tilted sideways, moves sideways;
    Option+wheel moves up and down; Cmd+wheel zooms;
  - over a selected document (its content shown on the board), the wheel
    first scrolls its content, as the trackpad does.
- **Space held** over a board that takes the keyboard (no field and no
  element being typed in: `board_has_keys`) shows an **open hand** over
  the whole window; a press with the left button then takes the board
  (`BoardGesture::Pan`), whatever is under it, and the hand closes while
  it moves. Space goes nowhere else then. Space is forgotten when it is
  released and when the window goes to the back. While something is typed,
  Space types a space.
- **A drag with the middle button** moves the board the same way, with
  the closed hand.
- **Keys** (registry, `Board` scope, the "Whiteboards" group): `+` zooms
  in, `-` zooms out, one step of `WHITEBOARD_ZOOM_STEPS` a press (from
  between two steps, the next one), `0` back to 100 %. They zoom around the
  middle of the part of the view nothing covers, like the slider, without
  gliding. `0` keeps its place like every digit (`à` on AZERTY, shown as
  `0`). The zoom menu's "Zoom to 100%" tooltip shows the shortcut. F still
  frames the selection or the board centre.
- **A symbol typed alone is bound to its character**
  (`KeyboardLayout::adapt`): no other shortcut of the registry was one, so
  nothing else changes.
- **Haptics**: the gestures that zoom smoothly (pinch, Cmd+scroll, the
  wheel) play the light `GridStep` click when the dots change spacing; the
  system plays nothing without a finger on the trackpad. The keys and the
  slider zoom by steps, without a click.
- The list of shortcuts shows the new gestures under "Mouse and trackpad".

## Consequences

- UI tests drive each behaviour through GPUI's test window: the wheel
  zooms around the pointer and stays in the zoom range, the trackpad still
  moves without zooming, Shift+wheel moves sideways; Space with a drag
  moves the board and leaves the card under it alone, with the open then
  closed hand; Space types in a title; the hand goes when the window goes
  to the back; the middle button moves the board; `+`, `-` and `0` on a US
  and a French keyboard, without a click, and typed in a field instead.
  Unit tests cover `board_scroll`, the steps and the adapting rule.
- **X11**: a touchpad zooms instead of scrolling, since GPUI says
  `Lines` for it too. To revisit with Linux
  ([big pluses](../product/features/big-pluses.fr.md)): GPUI would need to
  pass on XInput2's "smooth scrolling" source, or a setting would choose.
- A mouse whose driver scrolls precisely (some "smooth scrolling" tools)
  sends `Pixels`: its wheel then moves the board, and Cmd+wheel zooms.
- The wheel's zoom follows "natural scrolling": with it on, rolling the
  wheel away from you zooms out. Reading
  `com.apple.swipescrolldirection` (see ADR 0034) would let the wheel
  always zoom in away from you, if that turns out to be wanted.
- `+` on a German keyboard and Shift+= on a US one run the same command:
  the label shows `+`.

## Revision (2026-12-18): one notch per event

Tried with a Logitech MX Master 3 on macOS's own driver, the wheel's zoom
was far too fast. macOS speeds a quick turn of a wheel up: a slow notch
comes as about one line, a flick as ten lines or more in one event, so
×1.15 a line jumped ×4 at once. A wheel's event now zooms by one notch at
most, ×1.1 (`wheel_zoom`: its lines are kept between −1 and 1, a part of a
notch zooming by part of a step). Turning faster still zooms faster, as
the wheel sends more events, in step with how far it turns. Moving with
Shift or Option keeps the system's speed, like a page.
