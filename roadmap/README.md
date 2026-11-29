# Roadmap

> [Home](../README.md)

What we build, in which order. The product itself (vision, features) is
described in [the product spec](../product/README.fr.md) (French).

**[Where we are](status.md)**: what was done lately, the next projects,
and how to pick the work up again.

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

## Phases

- [Phase 0: Technical prototypes](phase-0-prototypes.md)
- [Phase 1: Local core and block editor](phase-1-core-and-editor.md) ←
  **in progress**, with parts of phases 2 and 3 done early (see
  [where we are](status.md))
- [Phase 2: Databases](phase-2-databases.md)
- [Phase 3: Complete MVP](phase-3-mvp.md)
- [Phase 4: Sync](phase-4-sync.md)
- [Phase 5: Big pluses and public beta](phase-5-beta.md)
- [Phase 6: v2](phase-6-v2.md)

## Also in this section

- [Landscape](landscape.md): how Atelier compares with existing apps
- [Technologies to explore](technologies.md)

## Open decisions

- [x] GPUI vs GTK4/SwiftUI → **GPUI**, from Zed's repository (2026-10-31):
      [ADR 0006](../adr/0006-gpui-from-zed-repository.md)
- [ ] Loro vs Automerge: decided at the end of phase 0
- [x] Final project name → **Atelier** (2026-10-25)
- [ ] Technical prefix for our crates: "atelier" is heavily used on crates.io
      (`atelier_core`, `atelier-ws`…)
- [ ] License: AGPL (protects against closed forks) vs MPL / Apache (more permissive)
- [ ] Markdown export format: how compatible with Obsidian?
- [ ] Funding model: donations, paid hosted mailbox, nothing?
- [x] One repository or several? → **Several** (2026-10-25), like the Zen
      Browser organization: [ADR 0002](../adr/0002-multiple-repositories.md).
