# ADR 0098: The size of a shape that changes form, and resizing with a finger

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-core`: `whiteboard/element.rs`,
  `whiteboard/editing.rs`, `atelier-ffi/src/shapes.rs`; `atelier-ipad`:
  `Board/SelectionOverlay.swift`, `Board/BoardViewController.swift`.

## Context

Used on the iPad:

- a shape given another form kept its old frame: a square turned into a
  pill looked like a circle;
- a shape was resized by its corners only, freely, so keeping or finding
  again its proportions took care;
- the arrow buttons around a selection sat close to where the sides would
  be grabbed.

## Decision

### 1. A new form takes its own proportions

`set_shape_form` gives the frame the proportions of the new form's default
size (1:1, or the pill's), around the same centre, with the surface the
shape had compared with its old form's default size. It does so even for a
shape that had been stretched. No side gets under `MIN_ELEMENT_SIZE`. It
stays one undo step.

### 2. Corners and sides

`ResizeHandle::drag_guided` is the resize of a finger, which has no
<kbd>Shift</kbd> to hold:

- a **corner** keeps the frame's proportions, until one axis has grown
  15 % more than the other; it then follows the finger;
- a **side** stretches its axis only. On a shape, it is drawn to the
  form's ideal proportions when within 8 %.

While proportions are held, the iPad shows a dashed diagonal. A side too
short on screen has no grip. The arrow buttons sit 48 points from the
selection instead of 22.

## Options considered

- **Resize only shapes that were never stretched** when the form changes.
  Rejected: a new form should look like that form from the start.
- **Keep the longest side** instead of the surface. Rejected: a wide
  rectangle would become a very large square.
- **A key or a button to lock proportions.** Rejected: nothing to reach
  for while the finger drags.

## Consequences

- A stretched shape loses its stretch when its form changes; undo gives it
  back.
- The text is not measured by the core: a lower shape may show less of it.
- The corner and side rules apply to everything the iPad resizes; the
  magnet only to shapes. The desktop keeps <kbd>Shift</kbd>
  (`ResizeHandle::drag`) and can adopt `drag_guided` later.
