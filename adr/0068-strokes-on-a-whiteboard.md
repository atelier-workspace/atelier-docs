# ADR 0068: Strokes on a whiteboard

- **Status**: accepted (2026-12-14)
- **Revised by**: [ADR 0093](0093-the-ipad-app.md) (strokes format 2:
  inks, free colours, the engine's values; format 1 still read).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0007](0007-saving-pages.md) (tiles, decided then),
  [ADR 0005](0005-undo-with-page-snapshots.md) (undo by snapshots),
  [ADR 0067](0067-elements-on-a-whiteboard.md) (elements).
- **Implementation**: built on 2026-12-14, on `feat/whiteboard-elements`.
  `atelier-core`: `whiteboard/strokes.rs`, the table `whiteboard_strokes`,
  `benches/strokes.rs`. `atelier-desktop`: `editor/whiteboard_strokes.rs`.

## Context

The computer now draws with the mouse and the trackpad. A tablet will come
later (v2), with a pen that gives its pressure and its tilt. What is saved
today must suit it, and must be readable by every app: not a format that
belongs to one system.

## Decisions

### What a stroke keeps

The tool (pen or highlighter), a colour, a width, a layer, and its points
in order. A point is a place in sixteenths of a canvas unit, the time since
the stroke started, and, when the device gives them, the pressure and the
tilt. Whole numbers are exact and small once saved.

Keeping only the drawn outline was rejected: smaller, but the pressure, the
order and the times would be lost for good.

### Tiles

The canvas is cut into squares of 1,024 units. A stroke belongs to the tile
of its first point, whole. Each tile is a row of its own in the encrypted
database: a new stroke rewrites one tile, not the board.

Tiles and strokes are shared between a board and its undo steps: a step
costs a pointer per untouched tile.

**Every tile is read when the board opens**, unlike what ADR 0007 planned
(only the visible ones). Measured at 20,000 strokes, reading them takes
about 12 ms: loading by parts would add states ("not there yet") to
selecting, erasing and undoing, for nothing one could feel. The saved
format allows it later without a change.

### Drawing

The triangles of a stroke are made when it is first seen, and kept;
moving and recolouring reuse them. Only the strokes on screen are drawn.
Seen from afar, they are drawn with fewer points, never more than half a
pixel away from the real line: with all of them, a whole board needs more
memory than the renderer takes ([performance](../architecture/performance.md)).

### Erasing

The eraser takes whole strokes. Cutting a stroke in two is left for the
tablet, if it is missed.

### Handwriting to text: nothing to build now

Copying handwriting as text will need recognition, which works from the
order and the times of the points: both are kept from today, so what is
written now can be read later. The recognised text will be kept apart from
the strokes, as it can always be made again. No place is reserved for it:
adding it later is one more table.

## Measures

On a Mac, release build, 20,000 strokes (about 40 pages of handwriting):

| What | Time |
|---|---|
| Reading every stroke (core) | 11.8 ms |
| Adding a stroke and saving it (core) | 5.4 ms |
| Finding what is under the pointer (core) | 4.3 ms |
| Panning and zooming for 600 frames at 60 Hz | 1 late frame (33 ms) |
| One step of dragging an element, in a test window | 4.3 ms |
| One step of drawing a line, in a test window | 2.3 ms |
| Opening the board in the app | 107 ms |

Opening is above the app's 50 ms budget for a page: 20,000 strokes is a
very full board, so it is left as it is until it is felt.

## Consequences

- The mouse and the trackpad give no pressure: their strokes have an even
  width.
- A stroke is drawn over tiles it doesn't belong to: what is visible is
  found from the strokes' bounds, not from the tiles.
