# ADR 0035: A softer swipe, armed then released

- **Status**: accepted (2026-11-30)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0034](0034-trackpad-gestures-and-haptic-feedback.md)
  (when the swipe navigates, and how its arrow moves).
- **Implementation**: done on 2026-11-30, in `atelier-desktop` only:
  `src/editor/navigation_gestures.rs`, `src/editor/mod.rs`, the
  table, inline table and whiteboard scroll handlers, `src/haptics.rs`
  and `src/theme.rs`.

## Context

Alexandre tried the swipe of ADR 0034: it felt "too linear and maybe too
sensitive", and he asked for something closer to the Zen browser. Two
causes: the arrow followed the fingers pixel for pixel, and the window
changed document as soon as they had travelled 140 px, with no chance to
change one's mind.

He also found a bug: arriving on a database by a swipe, the end of the
fingers' move and macOS's momentum kept scrolling the new database's
table sideways.

## Options

1. Keep navigating mid-gesture, with a higher threshold and a curve.
2. **Arm, then navigate when the fingers leave**, as browsers do: the
   gesture can be taken back until the end.

For the haptic click, AppKit plays it only while a finger touches the
trackpad: at the moment the fingers leave, it may not be felt.

## Decision

Option 2.

- **Armed, then released**: past **180 px** of sideways travel the swipe
  is armed; **lifting the fingers** then goes back or forward. Moving
  back under 180 px before lifting cancels.
- **The haptic click marks the armed point** (the fingers are still
  down, so it is felt): it means "you can let go". Coming back under it
  plays nothing; arming again clicks again. Nothing plays when the
  history has nowhere to go that way.
- **The arrow resists**: it shows only past a 24 px dead zone, then moves
  by `200 × (1 − e^(−travel / 200))`, normalised to reach its armed place
  at 180 px: fast at first, slower and slower, creeping at most 16 px
  further. Armed, it turns blue with a white chevron and grows from 36 to
  40 px. When the fingers leave, it slides back out in 180 ms (ease-out),
  whether the window navigated or not.
- **Stricter direction**: 16 px to decide, and the move must be twice as
  sideways as up or down.
- **The swipe keeps its gesture**: once a gesture is a swipe, it keeps
  the scroll events until fingers touch the trackpad again; the table,
  inline table and whiteboard leave them alone then
  (`SwipeTracker::holds_gesture`). The momentum after a swipe never
  scrolls the document it opened.

Every value is a named constant (`navigation_gestures.rs` and
`theme.rs`), to tune after trying it.

## Consequences

- Tests check: armed then released goes back or forward, one click at
  the armed point and none at the release; coming back cancels; the
  arrow's curve slows down and its exit eases out; a diagonal scroll is
  not a swipe; a database opened by a swipe doesn't scroll with its
  momentum.
- A quick flick shorter than 180 px doesn't navigate; it can be added
  (using the fingers' speed) if the swipe still feels too stiff.
