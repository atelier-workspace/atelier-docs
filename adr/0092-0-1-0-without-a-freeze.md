# ADR 0092: 0.1.0 is released from `proto`, without a freeze

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0036](0036-release-cycle-open-window-and-freeze.md)
  (the first freeze, `release/v0.1`, is skipped) and
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (the first
  golden workspace is made at `0.1.0`, not at `0.1.0-rc.1`).
- **Implementation**: `scripts/release.sh 0.1.0` from `proto`, like the
  `0.0.x` releases; the golden workspace `tests/fixtures/workspaces/v0.1.0/`
  committed in `atelier-core` before it.

## Context

ADR 0036 and the [v0 roadmap](../roadmap/v0.md) planned `0.1.0` as the end
of a freeze: cut `release/v0.1` from `proto`, install `0.1.0-rc.1`, use it
every day for a week, fix only regressions and losses of data, then
release. ADR 0037 made the first golden workspace at `0.1.0-rc.1`.

On 2026-12-18, `0.0.10` was ready on `proto` (whiteboards, simple tables,
sync between devices on the local network, page history, Atelier files),
checked by `release.sh --dry-run`. Alexandre chose to call it `0.1.0`: it
is the first release that holds everything Atelier was meant to be for
its first users. `release.sh` only releases from `proto`; it doesn't know
release branches yet.

## Options

1. **Release `0.0.10` now, freeze `release/v0.1` next.** Follows ADR 0036;
   `0.1.0` comes a week later, after daily use.
2. **Release `0.1.0` now, from `proto`.** The features reach users at
   once, under the version that says what they are; no week of use first.

## Decision

Option 2. `0.1.0` is released from `proto` with `scripts/release.sh`, the
same way as the `0.0.x` releases, with no release branch, no release
candidate and no week of daily use. Its golden workspace is made at
`0.1.0` and committed in the core before the release.

The freeze of ADR 0036 starts with the next minor version, `0.2`.

## Consequences

- From `0.1.0` on, ADR 0037 applies: a change of a saved format needs a
  migration step and a golden workspace of the release that ships it;
  refusing an older workspace is no longer an option.
- The formats of `0.1.0` (page 18, whiteboard 3, property values 3,
  database layout 23) are kept readable from now on, including those of
  features merged a few days or hours before (sync, Atelier files,
  whiteboards). A flaw found in them is fixed with a migration.
- A fix to `0.1.0` is released as `0.1.1` from `proto`, until
  `release.sh` can release from a release branch.
