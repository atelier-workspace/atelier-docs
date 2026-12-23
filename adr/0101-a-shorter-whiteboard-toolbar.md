# ADR 0101: A shorter whiteboard toolbar, and sticky notes on the desktop

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-desktop`: `editor/whiteboard_tools.rs`,
  `whiteboard_spawn.rs`, `assets/icons/sticky-note.svg` (branches
  `feat/whiteboard-shape-tools`, `feat/whiteboard-sticky-notes`,
  `feat/whiteboard-document-menu`).

## Context

The toolbar had one button per kind of thing, all the same size: shapes and
documents took most of its width, and the shapes used all the time were no
easier to reach than the others. Sticky notes existed on the iPad
([ADR 0093](0093-the-ipad-app.md)) but no desktop tool made them.

## Options

1. **One button per group, each with its menu.** The shortest bar, but two
   clicks for a square.
2. **A menu, plus the usual tools drawn small beside it** (FigJam's way).
   One click for the usual ones, one more for the rest.
3. **A bar people arrange themselves.** More settings, for a need nobody has
   yet.

## Decision

Option 2.

- **Shapes and arrows**: four small buttons in a square: square, circle,
  arrow, and **the last other shape taken** (a diamond at first). An arrow
  beside them opens the list of the seven shapes, the arrows, the line and
  "Auto snap".
- **Sticky notes**: a big button drawn as a small pile of notes, shortcut
  **N**. A note is yellow and typed in at once. It is also offered at the
  end of an arrow released over nothing.
- **Documents**: one button. Pointing at it shows "New page", "New
  database" and "New whiteboard". A click keeps the list open, for touch
  screens. The link tool (`@`) stays apart: it shows a document that lives
  elsewhere, it doesn't make one.

## Consequences

- The fourth small shape changes with use: it is remembered until the app
  is closed, not saved.
- No change to the saved format: a sticky note is `ShapeForm::StickyNote`,
  there since layout 25.
