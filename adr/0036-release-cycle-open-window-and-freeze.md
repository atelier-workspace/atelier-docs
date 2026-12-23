# ADR 0036: The release cycle, an open window then a freeze

- **Status**: accepted (2026-11-30)
- **Deciders**: Alexandre, Claude
- **Revises**: the "Git workflow" rules of [`CLAUDE.md`](../CLAUDE.md)
  (`main` now receives the release branch, not `proto`).
- **Revised by**: [ADR 0043](0043-official-versions-and-local-release-candidates.md)
  (release candidates are built and installed locally, not tagged and
  published), [ADR 0092](0092-0-1-0-without-a-freeze.md) (`0.1.0` is
  released from `proto`, without a freeze; the first freeze is `0.2`) and
  [ADR 0111](0111-releases-through-a-pull-request.md) (one branch per version,
  `release/X.Y.Z`, and a pull request that publishes).
- **Implementation**: rules only, in `CLAUDE.md`. `scripts/release.sh`
  may later cut the release branch and tag the release candidates.

## Context

Until now, all work went to `proto`, and a release was `proto` merged
into `main` and tagged. Whatever was on `proto` on the day of the tag
shipped, with no time to settle.

Two things made this a problem:

- **The pace.** The day after `v0.0.1-alpha`, about 13,000 lines had
  already been added on `proto` (5,787 in `atelier-core`, 7,283 in
  `atelier-desktop`). Most of it is written by Claude, and Alexandre
  works on the project a few hours a week: nobody can review that much
  code in that time.
- **The first real release is close.** It settles the saved formats
  ([ADR 0009](0009-no-migrations-before-first-release.md)). From then on,
  a bug no longer means making a new test workspace: it reaches
  Alexandre's real notes.

The discussion started from a message Linus Torvalds sent to a kernel
maintainer who had brought a very large batch of fixes, found with an AI,
in the middle of a release candidate phase. Its points, which hold for
Atelier too:

1. A project's time has two phases: one where changes come in, and
   one, several weeks long, where things calm down.
2. A fix is a change, and any change can add a bug.
3. The subtler the bug (old, rare, unnoticed until now), the subtler
   its fix, and the riskier.
4. Volume is a risk in itself: new work and big batches of tests go on
   a separate branch and come in at the right time.

## Options

1. **Keep things as they are**: everything on `proto`, tag when it
   feels ready. Simple, but nothing ever settles.
2. **A release branch with a freeze**, as the kernel does with its
   merge window and release candidates.
3. **Only feature branches**, merged into `proto` once reviewed. It
   limits the size of each change but still gives no settling time
   before a release.

## Decision

Option 2, with option 3's habit of separate branches for big work.

### Two phases

- **Open window** (the usual state): features, refactors and changes to
  the saved formats come into `proto`, as before.
- **Freeze**: when the features of a release are in, we cut
  `release/vX.Y` from `proto` in every repository and tag
  `vX.Y.0-rc.1`. From then on, that branch only takes the fixes listed
  below. Work goes on meanwhile on `proto` or on `feat/…` branches; it
  ships in the next release.

### What comes in during a freeze

Only, each with its failing test:

- a **regression**: something that worked in the last release, or
  earlier in this release candidate, and no longer does;
- a **loss or corruption of data**;
- a **crash**;
- a **security or privacy problem** (encryption, keys, what leaves the
  computer);
- a **broken build or release** (signing, packaging, CI);
- documentation.

Everything else waits for the next window, even when it is a real fix:
an old, subtle bug that loses no data, polish, a refactor, a new test
suite. **No saved format or database layout changes during a freeze**;
if a loss of data can only be fixed that way, Alexandre decides it
explicitly, and the release candidates start again.

### Release candidates and settling time

- Each fix on the release branch gives a new candidate (`-rc.2`,
  `-rc.3`…). The fixes are merged back from `release/vX.Y` into `proto`.
- A candidate becomes the release (`vX.Y.0`, merged into `main` and
  tagged) once Alexandre has used it **every day for a week** with no
  new fix needed. Patch releases (`vX.Y.1`) follow the same rules, on
  the same branch.

### Size, said out loud

- Every walk-through of a change gives the size of its diff (lines
  added and removed, `git diff --shortstat`).
- **Past about 500 changed lines**, a change is split into smaller
  steps, or goes to its own branch (`feat/…`, `test/…`) and is merged
  when it has been read and tried.
- Big batches of tests (a new `proptest` suite, a fuzzing pass) go on a
  `test/…` branch. The tests themselves are harmless; the fixes they
  bring are not, so they come in during an open window, in small steps.
- A fix is never called safe because it is "just a fix" or because the
  tests pass: its walk-through says whether the bug is a regression or
  an old one, and what the fix could break.

### Values to tune

The settling time (a week) and the size limit (about 500 lines) are
first guesses, to change after the first freeze.

## Consequences

- The first freeze comes when the features of the v0 are in (favourites,
  reminders and tasks; see [where we are](../roadmap/status.md)): it
  will be `release/v0.1`.
- Each fix made during a freeze lives on two branches (the release
  branch, then `proto` by a merge). Conflicts between them are dealt
  with when merging back; it is the price of a calm release.
- `main` only receives merges from release branches.
- Shipping slows down a little; the releases are calmer.
