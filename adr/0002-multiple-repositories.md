# ADR 0002: Several repositories in one GitHub organization

- **Status**: accepted
- **Date**: 2026-10-25
- **Supersedes**: [ADR 0001](0001-single-repository.md)

## Context

ADR 0001 kept the core and the app in one repository. Alexandre prefers the
model of the [Zen Browser organization](https://github.com/zen-browser): one
GitHub organization holding several focused repositories (desktop, docs,
theme store…). Each repository has a clear purpose, its own history, its own
issues and its own releases.

## Decision

### Repositories

| Repository | Folder | Content |
|---|---|---|
| `atelier-core` | `core/` | The Rust library: data model, editing rules, later storage, sync and mobile bindings. No user interface. |
| `atelier-desktop` | `desktop/` | The desktop app (GPUI) for macOS, Linux and Windows. Uses `atelier-core`. |
| `atelier-docs` | `docs/` | Specs, roadmap, architecture, ADRs, developer guide, shared working rules. |

Later: `atelier-mailbox` (self-hosted sync server), `atelier-ios`,
`atelier-android`, `atelier-website`.

They live in the GitHub organization
[Atelier-BrainHelper](https://github.com/Atelier-BrainHelper).

### Local layout

The repositories are cloned side by side in one plain folder (not a git
repository itself):

```
~/Projects/Atelier/
├── CLAUDE.md     # one line: imports docs/CLAUDE.md (not versioned)
├── core/         # atelier-core
├── desktop/      # atelier-desktop
└── docs/         # atelier-docs
```

### How the app uses the core

- **During prototyping**: `desktop/Cargo.toml` points to the core next to it,
  `atelier-core = { path = "../core" }`. A change in the core is immediately
  usable in the app, without publishing anything.
- **Once we release**: the app points to a tagged version of the core,
  `atelier-core = { git = "https://github.com/Atelier-BrainHelper/atelier-core", tag = "v0.1.0" }`, so each app
  release says exactly which core it was built with.
- The crates are never published on crates.io (`publish = false`): the name
  `atelier` is already heavily used there, and we don't need it.

### Branches and rules

- Each repository has the same branches: `proto` for daily work, `main` for
  releases (tagged `vX.Y.Z`).
- Each repository has a `scripts/check.sh` that must pass before a commit.
- The working rules are written once, in `docs/CLAUDE.md`. Each code
  repository's `CLAUDE.md` imports them (`@../docs/CLAUDE.md`) and adds its
  own specifics.

## Consequences

- ✅ The separation between core and UI is now physical: the core repository
  doesn't even know GPUI exists.
- ✅ Each repository can have its own release rhythm, issues and CI.
- ⚠️ A feature touching both the core and the app needs two commits, one per
  repository. We commit the core first, then the app.
- ⚠️ `desktop` can only be built when `core` is cloned next to it (until we
  switch to git tags). This is documented in each README.
- ⚠️ Each repository has its own `target/` build folder, so GPUI is built only
  by `desktop`, and the core builds and tests in seconds.
