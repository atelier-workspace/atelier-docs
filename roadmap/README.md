# Roadmap

> [Home](../README.md)

What we build, in which order, in three versions
([ADR 0058](../adr/0058-the-roadmap-in-three-versions.md)). The product
itself (vision, features) is described in
[the product spec](../product/README.fr.md) (French).

**[Where we are](status.md)**: how to pick the work up again, the saved
formats, the releases. **[History](history.md)**: everything built so far,
by date, with its decision.
**[Linux: to do](linux-todo.md)**: proposals to make the app start on
every distribution, waiting for a decision.

## The versions

| Version | Focus | State (2026-12-17) |
|---|---|---|
| [v0](v0.md) | The app used every day, on one computer | 🚧 Everything built, whiteboards and tables included; left: using it every day, then the first freeze |
| [v1](v1.md) | Finishing, sync, whiteboards, web covers, page history, new blocks, Linux notifications, several workspaces | Not started |
| [v2](v2.md) | The iPad, per-page sandboxed AI | Not started |

Pace: solo, part-time, deliberately slow; no dates are promised. The
first five weeks (2026-10-25 to 2026-11-30) built most of the v0; test
releases followed (`v0.0.1-alpha` to `v0.0.6`).

## Open decisions

- [ ] Loro vs Automerge: chosen with a prototype at the start of sync
      (v1); today each document is saved whole (ADR 0007)
- [ ] Technical prefix for our crates: "atelier" is heavily used on
      crates.io (`atelier_core`, `atelier-ws`…)
- [ ] Funding model: donations, paid hosted mailbox, nothing?

Settled: GPUI ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)), the
name Atelier (2026-10-25), several repositories
([ADR 0002](../adr/0002-multiple-repositories.md)), the export format
([ADR 0032](../adr/0032-never-lose-anything.md)), the AGPL licence
(`AGPL-3.0-or-later`).
