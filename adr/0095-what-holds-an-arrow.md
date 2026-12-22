# ADR 0095: What holds an arrow, and what becomes of it

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0067](0067-elements-on-a-whiteboard.md) (arrows: what
  happens when an element goes).
- **Revised by**: [ADR 0096](0096-one-arrow-between-two-holders.md) (moving
  an end never leaves two arrows between the same holders),
  [ADR 0097](0097-several-arrows-between-two-holders.md) (several arrows can join
  two holders, by other points).
- **Builds on**: [ADR 0069](0069-scenes-in-pages-and-arrows-that-snap.md)
  (arrows that snap), [ADR 0082](0082-storing-documents-in-loro.md) (sync),
  [ADR 0093](0093-the-ipad-app.md) (the iPad app and its ink).
- **Implementation**: `atelier-core`: `whiteboard/holding.rs`,
  `crdt/whiteboard.rs`; `atelier-ffi/src/workspace.rs`.

## Context

Using arrows on the iPad showed three gaps:

- pulling again on the end of an arrow, or between two elements already
  joined, made a second arrow, or nothing;
- deleting a shape left its arrows behind, pointing at an empty place;
- an arrow could not point at something drawn by hand.

## Decision

### 1. An end moves, the arrow stays

`Whiteboard::rebind_connector_end` changes what holds **one** end of an
arrow: another element or stroke, another side, or a free point. The arrow
keeps its id, label, colour, route, layer and scenes. A target that is
missing, a section or an arrow is refused, and nothing changes.

`Whiteboard::connector_end_at(holder, side)` says which end is held at a
connection point, so an app knows whether a pull moves an end or starts an
arrow. An end that chose no side counts on the side it is drawn on. When
several arrows share the point, the answer is the one drawn in front (the
highest layer, then the highest id); when both ends of that arrow are
there, the one it goes to.

### 2. An arrow goes with what held it, unless it has a label

When a removal takes what holds an arrow:

| The arrow | loses one end | loses both ends at once |
|---|---|---|
| has no label | goes | goes |
| has a label | stays, that end free where it was | goes |

- A label of spaces only counts as none: it shows nothing.
- **"At once" means in one removal.** A labelled arrow that loses one end,
  then the other later, stays as a free arrow. Its label is something
  somebody wrote, and after the first removal nothing tells an end that was
  freed from one that was drawn free. Letting every labelled arrow go with
  its last holder was rejected: a labelled arrow drawn from an empty place
  to a shape would disappear with the shape.
- The rule holds however something leaves the board: deleted, erased, sent
  to the Bin from the sidebar, moved to another document, left out of a
  paste. It joins the undo step of the removal.
- It is written once, in `Connector::outlives_its_holders`.

### 3. Ink holds arrows like an element does

Strokes and elements already share one kind of id, so an end held by a
stroke is saved exactly like one held by an element: **the saved format
does not change**. The arrow holds on the middles of the sides of the
rectangle the stroke covers, and follows the stroke.

- A drawing made of several strokes is not a new object: the app picks one
  stroke.
- A stroke replaced under its id (moved by the iPad's lasso) keeps its
  arrows. A stroke that becomes a shape hands them to the shape, by the
  same side.
- A stroke cut by the eraser is a stroke gone and new ones made: rule 2
  applies.

### 4. A new arrow between two joined holders moves the one they have

An arrow joins A and B, and the user pulls a new one from A to B, or from
B to A. No second arrow is added: `Whiteboard::add_connector` moves the
ends of the existing arrow to the sides just pulled. It stays the same
arrow, with its **direction**, label, colour and route, in one undo step.
When several arrows already join the two, the one in front moves.

The rule is about pulling a new arrow, not about what a board may hold.
Moving an end (rule 1), a merge, or a board made earlier can still leave
two arrows between the same holders; none is taken out, as each may have
its own label. Free ends join nothing: such an arrow is always added.

### Merging two devices

A merge applies rule 2 to an arrow whose holder was removed on another
device, when the board is read, so every device sees the same board. The
end of a labelled arrow is freed at the **centre** of where its holder last
was: the side it was drawn on can't be known for sure any more.

An element taken out keeps its value in the sync copy. A stroke does not,
so its last place is now written beside it when it is erased
(`stroke_last_places`, one point per erased stroke). It is an addition to
the sync copy only; copies without it read as before.

## Alternatives rejected

- **A new kind of end for strokes**: a new saved format, and two ways to
  say the same thing.
- **Freeing the end of every arrow**, as before: a board fills with arrows
  that point at nothing.
- **A second arrow between the same two holders**: pulling again is how
  one asks for other sides. The cost: A and B can't be given two opposite
  arrows, each with its label, by pulling them.
- **An index of the strokes by id**: it would be copied at each undo step.
  Looking for the holders of all arrows goes over the strokes once, and
  not at all when only elements hold arrows.

## Consequences

- A build from before this decision, but with the same database layout (a
  development build), refuses a board where ink holds an arrow. No released
  version is concerned: 0.1.0 already can't open these workspaces
  (layouts 24 and 25).
- A card sent to the Bin then restored comes back without its unlabelled
  arrows; undo brings everything back.
- `Whiteboard::anchors_near` now offers ink too: the desktop will snap to
  it, and must draw its dots with `Whiteboard::anchor_of`.
