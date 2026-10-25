# ADR 0001: One repository, with a strictly separated core

- **Status**: superseded on 2026-10-25. Alexandre chose several
  repositories (like the Zen Browser GitHub organization). The new layout
  is described in [ADR 0002](0002-multiple-repositories.md).
- **Date**: 2026-10-18

## Context

Brain2 has a core (data model, editing rules, later storage, sync, AI) and
apps that use it (desktop now, mobile later). We want the core to live on its
own: its own API, its own tests, buildable without any user interface. The
question was whether to put the core and the app in two separate git
repositories.

## Options

### A. Two repositories (`brain2-core`, `brain2-app`)

- ✅ The separation is physical: the core cannot accidentally import the UI.
- ❌ Every feature touching both sides needs two branches, two commits, two
  reviews, kept in sync by hand.
- ❌ The app must pin a version (or a git commit) of the core. Changing the
  core means: commit, push, bump the version in the app, then test. Slow
  while the API changes every day, which is the case during prototyping.
- ❌ Two places for issues, CI, docs and releases.

### B. One repository, one Cargo workspace, enforced boundary

- ✅ A change to the core and to the app is one commit, tested together.
- ✅ One `cargo test --workspace` runs every test.
- ✅ Cargo already treats each crate as a separate unit: `brain2-model` has
  its own `Cargo.toml`, its own dependencies and its own tests, and builds on
  its own (`cargo test -p brain2-model`).
- ⚠️ The boundary must be guarded: nothing stops someone from adding `gpui` to
  a core crate. → An automatic check (`scripts/check.sh`) fails if any crate
  in `crates/` depends on `gpui`.

## Decision

**Option B.** One repository with:

- `crates/`: the core. Libraries only, never depending on the UI.
- `apps/`: the programs (desktop, later the mailbox server). They use the core
  only through its public API.
- `scripts/check.sh`: runs formatting, lints, tests and the boundary check.
  Must pass before every commit.

Releases for each operating system are built from this same repository (by a
CI pipeline, later) and tagged on `main`.

## Consequences

- Moving fast during the prototype phase stays easy.
- If one day the core must be used by other projects, or the mobile apps live
  in their own Swift/Kotlin repositories, we can publish the core crates on
  crates.io or split the repository then. The strict boundary makes that split
  cheap: `crates/` can be moved out as is.
