# ADR 0034: Trackpad gestures and haptic feedback

- **Status**: accepted (2026-11-30)
- **Revised by**: [ADR 0035](0035-a-softer-swipe.md) (the swipe goes
  when the fingers leave, past an armed point; its arrow resists),
  [ADR 0089](0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md)
  (a mouse wheel zooms a whiteboard, with the same light click).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0004](0004-pages-and-block-tree.md) (the window's
  back and forward history), [ADR 0010](0010-block-selection.md) and
  [ADR 0029](0029-dragging-documents-to-and-from-the-tree.md) (the drags
  and their blue drop line).
- **Implementation**: done on 2026-11-30, in `atelier-desktop` only:
  `src/haptics.rs`, `src/editor/navigation_gestures.rs`, a few lines in
  `block_drag.rs`, `sidebar_drag.rs`, `document_drop.rs`, `card_drag.rs`,
  `row_selection.rs`, `inline_database.rs`, `whiteboard_view.rs`,
  `editor/mod.rs` and `theme.rs`.

## Context

Alexandre asked for two things:

- going back and forward with a **two-finger swipe** on the trackpad, as
  in a web browser;
- macOS's **haptic feedback**: a small "click" under the finger, for
  example each time the blue drop line appears somewhere while dragging
  blocks.

What GPUI (pinned revision) gives:

- **Scroll events** carry a phase: on macOS, `Started` when the fingers
  touch the trackpad, `Ended` when they leave it, `Moved` otherwise. The
  momentum after the fingers leave also comes as `Moved` (macOS's
  `momentumPhase` isn't passed on). A trackpad scrolls by pixels, a mouse
  wheel by lines.
- **No swipe API**: GPUI doesn't hand over macOS's own event, so
  `trackSwipeEventWithOptions` (the API browsers use to slide the page)
  can't be called without changing GPUI.
- **Navigation buttons**: a mouse's back and forward buttons, the
  three-finger swipe (when the system is set so) and the Magic Mouse's
  swipe all come as a `MouseButton::Navigate` press, on macOS and Linux.
  Atelier didn't listen to them.
- **Linux**: scroll events have no phase (always `Moved`): GPUI drops
  Wayland's `axis_stop` event (fingers left the touchpad), and doesn't
  bind Wayland's swipe gestures (only pinch). No haptic feedback exists.
- **Haptics**: AppKit's `NSHapticFeedbackManager` plays "alignment",
  "level change" or "generic" patterns, only on a Force Touch trackpad,
  while a finger touches it, with "Force Click and haptic feedback" on.
  GPUI already depends on `objc2-app-kit` 0.3.2, which wraps it with a
  safe API.

## Options

**Swipe**

1. **Change GPUI** to call `trackSwipeEventWithOptions`: the system's own
   animation, but our own copy of GPUI to keep up to date.
2. **Recognise the swipe in the scroll events**, in the app: its phases
   are enough on macOS.
3. Only the navigation buttons (three-finger swipe).

**Haptics**

1. A direct call to AppKit where each drag needs it.
2. **A small `haptics` module behind a trait**, kept in GPUI's globals:
   the app installs the system's one, the tests a recorder.

## Decision

Swipe option 2 together with the navigation buttons; haptics option 2.

- **Swipe (macOS)**: a two-finger gesture that starts sideways (12 px to
  decide, 1.5 times more sideways than up or down) goes **back** (fingers
  to the right) or **forward** (to the left) once it has travelled
  **140 px**, right away, while the fingers are still down, with a
  **"level change" haptic click**: lifting them first would leave nothing
  to feel. Moving back before that cancels. A round arrow (chevron) slides
  in from the page's edge and fades in with the fingers; nothing shows
  when the history has nowhere to go that way. No sliding of the whole
  page (Alexandre's choice). The momentum is ignored; a mouse wheel never
  swipes. The swipe follows the system's "Swipe between pages" setting
  (`NSEvent::isSwipeTrackingFromScrollEventsEnabled`), read at each
  gesture.
- **Content keeps its scroll**: a database's table or board, an inline
  table and the whiteboard say when an event really moved them sideways
  (`Editor::scroll_moved_content_sideways`); such a gesture never swipes.
  A table already at its edge doesn't move, so the swipe then goes back,
  as in a browser. The whiteboard always takes the gesture.
- **Navigation buttons** (macOS and Linux): back and forward, like the
  Back and Forward commands. Neither they nor the swipe work while a
  screen covers the page (its shortcuts are off then too).
- **Haptics**: `haptics::perform(feedback, cx)` with `Alignment` or
  `Navigation`. An **"alignment" click each time a drag's drop target
  moves to a new place**: the blue line of blocks, of the tree, of a
  board's cards, of a table's rows; a page block or a row of the tree that
  lights up to take a document; reaching the open whiteboard or database.
  Not when it stays put or disappears; on a whiteboard, the card follows
  the pointer freely, so only reaching it clicks.
- **New direct dependency**: `objc2-app-kit` 0.3.2 for macOS only, with
  its `NSEvent` and `NSHapticFeedback` parts (approved on 2026-11-30;
  Zlib OR Apache-2.0 OR MIT). GPUI already compiles it: only the small
  haptic part is new.

## Consequences

- UI tests check each behaviour with GPUI's test window and a recorder
  of haptic requests (`HapticRecorder`): one click per new drop target,
  none when it doesn't change; the swipe goes back and forward with one
  click; a wide table keeps its sideways scroll until its edge; the
  mouse's buttons navigate.
- The system decides whether a click is felt (trackpad, settings): the
  app can't tell, and nothing breaks without it.
- With "natural scrolling" off, the swipe goes the other way: GPUI
  doesn't pass on `isDirectionInvertedFromDevice`. Reading the system's
  `com.apple.swipescrolldirection` setting would fix it if needed.
- **Linux, later** ([big pluses](../product/features/big-pluses.fr.md)):
  the same swipe needs GPUI to turn Wayland's `axis_stop` into an `Ended`
  phase (a small change to propose to Zed); the app's code would then work
  as it is, with `system_allows_swipes` returning `true` there. A timer
  guessing when the fingers leave was rejected as unreliable. The mouse's
  buttons already work on Linux.
- The haptic feedback can later mark other moments (a whiteboard card
  snapping to a guide, a column reaching its minimum width).
