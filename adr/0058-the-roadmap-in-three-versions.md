# ADR 0058: The roadmap in three versions, and no tasks

- **Status**: accepted (2026-12-10)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0014](0014-dates-and-reminders.md) (tasks and the
  "Upcoming" view are dropped).
- **Implementation**: 2026-12-10, the [roadmap](../roadmap/README.md):
  `v0.md`, `v1.md`, `v2.md` replace the seven phase pages.

## Context

The roadmap was written before the first line of code, in seven phases:
prototypes, core and editor, databases, a complete MVP, sync, big pluses
and a public beta, then a v2. The work did not follow them: phases 0 to 2
and most of phase 3 took five weeks, and many "phase 5" items were built
early (tabs, dark mode, the Notion and Obsidian imports, the website).
Each phase page had become a list of exceptions, and the status page
repeated them.

Tasks had been decided as pages (2026-11-29), then paused. Reminders were
built without them (ADR 0054, ADR 0055), and nothing in daily use asked
for tasks since.

## Options

1. **Keep the phases**, and keep marking which rows are done early. Cheap,
   but the pages keep saying something other than the real order of work.
2. **Three versions, each with its focus**: what the v0 still needs, what
   the v1 is about, what the v2 is. The past goes to the history.

## Decision

Option 2.

- **v0**: everything built so far, plus favourite pages (the next piece
  of work), whiteboard basics (text cards, image cards, arrows) and a
  basic table block. It ends with the first freeze and `0.1.0`.
- **v1**, in this order of focus: finishing what exists (signing and
  notarising on macOS among it), sync with at least two methods,
  whiteboards, covers from a web address, page history, new blocks,
  notifications on Linux.
- **v2**: an iPad version.
- Everything else in the product spec stays there, "not scheduled".
- **No tasks, and no "Upcoming" view.** A reminder on a date, in the text
  or in a Date property, covers what tasks were for. The product spec and
  the roadmap no longer mention tasks.

The old phases map to the versions this way: phases 0 to 3 are the v0,
phase 4 (sync) and most of phase 5 are the v1, phase 6 is split between
the v2 (the iPad) and "not scheduled". Older ADRs that name a phase keep
their words.

## Consequences

- The roadmap is three short pages, plus [where we are](../roadmap/status.md)
  and [the history](../roadmap/history.md).
- The website's roadmap section (phases 0 to 6) no longer matches and has
  to be rewritten in `atelier-website`.
- Whiteboard basics and the table block need their own design (an ADR
  each) before they are built.
