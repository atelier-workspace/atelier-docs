# ADR 0097: Several arrows between two holders, by other points

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0095](0095-what-holds-an-arrow.md) (rule 4, and what a
  pull from a connection point does), [ADR 0096](0096-one-arrow-between-two-holders.md)
  (one arrow between two holders).
- **Implementation**: `atelier-core`: `whiteboard/holding.rs`;
  `atelier-ipad`: `Board/BoardViewController.swift`.

## Context

Used on the iPad, two rules got in the way:

- with an arrow from A to B, pulling one back from B to A by other sides
  moved the first arrow: a loop between two shapes could not be drawn;
- pulling from a connection point that already held an arrow moved that
  arrow's end: the point could not start a second arrow.

## Decision

### 1. No two arrows on the same two points

Two holders can be joined by any number of arrows, as long as no two join
the same two connection points, either way round. An end that chose no side
counts on the side it is drawn on.

- `Whiteboard::add_connector` adds the arrow. If one already joins these
  two points, nothing is added or changed, and it is the one returned.
- `Whiteboard::rebind_connector_end` keeps the table of ADR 0096, but only
  for an arrow on the same two points.

Moving a shape can change the side an end that chose none is drawn on, and
so bring two arrows together. Neither goes: moving a shape deletes nothing.

### 2. A pull from a holder makes an arrow, a pull from an arrow moves it

On the iPad, pulling from a connection point of the element or stroke
selected always makes a new arrow, whatever is held there. To move the end
of an arrow, the arrow is selected, and one of its ends is pulled.

`Whiteboard::connector_end_at` stays in the core for an app that needs it;
the iPad no longer calls it.

## Consequences

- One connection point can hold many arrows.
- Pulling again between two holders no longer moves their arrow to other
  sides: its ends are pulled instead.
