# Roadmap

> [Home](../README.md)

What we build, in which order. The product itself (vision, features) is
described in [the product spec](../product/README.fr.md) (French).

**[Where we are](status.md)**: how to pick the work up again, the saved
formats, and what is left for the v0. **[History](history.md)**: everything
built so far, by date, with its decision.

## Schedule

Assumption: **solo development, part-time, deliberately slow pace.** Durations
are indicative; we'll adjust them after phase 0. Each phase ends with a usable
milestone.

```
Phase 0  Technical prototypes      ██░░░░░░░░░░░░░░░░░░  ~2-3 months
Phase 1  Local core + editor       ░░████░░░░░░░░░░░░░░  ~4-6 months
Phase 2  Databases                 ░░░░░░███░░░░░░░░░░░  ~3-4 months
Phase 3  Complete MVP (own alpha)  ░░░░░░░░░██░░░░░░░░░  ~2-3 months
Phase 4  Sync                      ░░░░░░░░░░░███░░░░░░  ~3-4 months
Phase 5  Big pluses + public beta  ░░░░░░░░░░░░░░███░░░  ~3 months
Phase 6  v2 (mobile, AI, whiteboard…) ░░░░░░░░░░░░░░░░░███  ongoing
```

In practice, phases 0 to 2 and most of phase 3 took five weeks
(2026-10-25 to 2026-11-30): the estimates above are kept as written.

## Phases

| Phase | State (2026-11-30) |
|---|---|
| [0: Technical prototypes](phase-0-prototypes.md) | ✅ Done, except the CRDT prototype (moved to phase 4) |
| [1: Local core and block editor](phase-1-core-and-editor.md) | ✅ Done; simple embeds left |
| [2: Databases](phase-2-databases.md) | ✅ Done; conditional colours left |
| [3: Complete MVP (the v0)](phase-3-mvp.md) | 🚧 **In progress**: favourites, reminders and tasks, shipping |
| [4: Sync](phase-4-sync.md) | Not started |
| [5: Big pluses and public beta](phase-5-beta.md) | Notion import done early |
| [6: v2](phase-6-v2.md) | Not started |

The phases were written before we started; the work did not follow them
in order (some phase 5 items were done early), so each phase page says
which of its rows are done.

## Also in this section

- [Landscape](landscape.md): how Atelier compares with existing apps
- [Technologies to explore](technologies.md)

## Open decisions

- [x] GPUI vs GTK4/SwiftUI → **GPUI**, from Zed's repository (2026-10-31):
      [ADR 0006](../adr/0006-gpui-from-zed-repository.md)
- [ ] Loro vs Automerge: postponed to phase 4 (today each document is
      saved whole, ADR 0007)
- [x] Final project name → **Atelier** (2026-10-25)
- [ ] Technical prefix for our crates: "atelier" is heavily used on crates.io
      (`atelier_core`, `atelier-ws`…)
- [ ] License: AGPL (protects against closed forks) vs MPL / Apache (more permissive)
- [x] Markdown export format → Markdown files with relative links,
      databases also as CSV, readable by Obsidian (2026-11-29):
      [ADR 0032](../adr/0032-never-lose-anything.md)
- [ ] Funding model: donations, paid hosted mailbox, nothing?
- [x] One repository or several? → **Several** (2026-10-25), like the Zen
      Browser organization: [ADR 0002](../adr/0002-multiple-repositories.md).
