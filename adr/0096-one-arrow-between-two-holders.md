# ADR 0096: One arrow between two holders

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0095](0095-what-holds-an-arrow.md) (rule 4: moving an
  end could leave two arrows between the same holders).
- **Revised by**: [ADR 0097](0097-several-arrows-between-two-holders.md) (the rule is
  about two connection points, not two holders).
- **Implementation**: `atelier-core`: `whiteboard/holding.rs`;
  `atelier-ipad`: `Board/ElementsView.swift`,
  `Board/BoardViewController.swift`.

## Context

ADR 0095 moved the existing arrow when a new one was pulled between two
joined holders, but let the end of another arrow be moved there. On the
iPad this gave two arrows on the very same points, one hiding the other.

An arrow's label was also written over its line, which made it hard to
read.

## Decision

### Moving an end leaves one arrow

When `Whiteboard::rebind_connector_end` makes an arrow join two holders
that another arrow joins, either way round:

| The labels | What happens |
|---|---|
| the other arrow has none, or both are the same | the other goes, the moved one stays as it is |
| only the other arrow has one | the other goes, the moved one takes its label |
| both have one, and they differ | the move is refused, nothing changes |

A label is something somebody wrote: it is never lost by moving an end. It
is all one undo step. `Whiteboard::add_connector` applies the same rule to
arrows already lying together: the one in front moves and the others go,
unless their labels differ.

### The line stops at the label

On the iPad, the line of an arrow is cut on each side of its label. No
plate is drawn behind the words, so what is under the arrow stays visible.

## Alternatives rejected

- **Refusing only two arrows on the same two points**: arrows between the
  same holders by other sides would stay possible by moving an end, but not
  by pulling a new arrow.
- **Taking out doubles when a board is read**: opening a board would change
  it. A merge or an older board can still hold two arrows, until one of
  them is pulled.
