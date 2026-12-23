# ADR 0111: Releases go through a pull request

- **Status**: accepted (2026-12-23)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0036](0036-release-cycle-open-window-and-freeze.md)
  (the release branch is `release/X.Y.Z`, one per version),
  [ADR 0037](0037-data-migrations-from-the-first-release.md) (a patch
  without a new core needs no golden workspace) and
  [ADR 0043](0043-official-versions-and-local-release-candidates.md)
  (`scripts/release.sh` starts a release, GitHub publishes it).
- **Implementation**: in steps. Built on 2026-12-23: the checks of a
  release branch (`scripts/check-release.sh` and `.github/workflows/ci.yml`
  of the core, the docs and the desktop; `core-version`). Left: the rest.
  How it will be used is in
  [Making a release](../guide/making-a-release.md).

## Context

A release is cut by `scripts/release.sh`, on Alexandre's computer: it runs
the checks, merges into `main`, tags and pushes. Three weaknesses:

- **Nothing protects `main`.** A push by mistake is accepted.
- **The checks run on one Mac.** Linux is only tested once `main` has
  changed, when the release is already on its way.
- **The core has no checks on GitHub** of its own; those of the desktop
  app always test it on `proto` or `main`, never on a release branch.

Alexandre asked for: `main` that nobody touches; `proto` to work on; a
branch per release, checked at each push; and, once everything required is
there, a pull request that makes the tag and the release. A patch, the `Z`
of `X.Y.Z`, is a small fix of one app (something that looks wrong, a small
bug), on the desktop or the iPad, which doesn't always need a new core;
today the desktop and the core must have the same version.

What GitHub imposes:

- Rulesets, which protect a branch, are available on public repositories
  with the free plan; on private ones, a paid plan is needed.
- A tag pushed by a workflow with its own token starts no other workflow.
  The release can't be "a workflow makes the tag, the tag starts the build".
- That token only writes to its own repository, and Atelier is released
  from three (core, docs, desktop).
- The author of a pull request can't approve it: asking for an approval
  would block a project with one maintainer.

## Options

1. **`release.sh` does everything**, as today, from a release branch.
   Little to build, but `main` must stay open to pushes from a computer.
2. **`release.sh` starts the release, a pull request per repository ends
   it.** The script prepares and pushes the branches; merging publishes.
   `main` is closed to everyone, and what is required is written in the
   checks.
3. **Publish by itself as soon as the checks pass**, without a person.
   Nothing would wait for the week of daily use of ADR 0036, and a merge
   is the last moment to say no.

## Decision

Option 2.

### What the numbers mean

| | `X.Y.0` | `X.Y.Z`, a patch |
|---|---|---|
| What it brings | Features, changes of saved formats or of the sync | Small fixes of one app |
| Released | Core, docs, desktop, then the iPad | That app; the core only if the fix is in it |
| Cut from | `proto` | The tag it repairs |

**`X.Y` is shared by the core and the apps; `Z` belongs to each of them.**
The desktop can be at `0.2.3`, the iPad at `0.2.1` and the core at `0.2.0`:
an app depends on the `X.Y` of the core, never on its `Z`.

This holds because of one rule: **a patch never changes a saved format, the
sync between devices, or the core's public API in a way that breaks an
app.** So any two apps of the same `X.Y` open the same workspaces and sync,
whatever their `Z`. A fix that can't respect it waits for the next `X.Y`.

A file at the root of each app's repository, `core-version`, says which core
it is built with, so that a release can always be built again: "any `0.2`
core" is what works, not what was shipped. When a patch does need a new
core, the core takes its own next number.

What a workspace records as the version that made or upgraded it is the
core's: it may say `0.2.0` in an app `0.2.1`. That is right, since only the
core decides the format.

### Branches

| Branch | Role | Who writes to it |
|---|---|---|
| `proto` | The work of every day | Us, directly or through `feat/…` |
| `release/X.Y.Z` | One version being settled (the freeze) | Its fixes, notes and version only |
| `main` | What is published | Nobody: only the pull request of a release |

A patch is cut from the tag it repairs, as `proto` has moved on. For `X.Y.0`,
the branch has the same name in every repository; for a patch, each
repository uses its own number.

### `release.sh` starts a release

`scripts/release.sh X.Y.Z`, on a computer, does what was done by hand: it
checks the repositories, creates the release branches, sets the versions,
makes the golden workspace, drafts the release notes, commits, and pushes
the branches once confirmed. For a patch, it only touches the desktop,
unless it is given `--with-core`. The iPad's repository has the same script
for its own releases. It never writes to `main`, makes no tag
and publishes nothing.

### `main` is protected

The same ruleset in each repository, with **no exception, not even
for administrators**: a pull request is required, its checks must pass, it
is merged with a merge commit, and nobody can push to `main`, rewrite it or
delete it. No approval is required. Tags `v*` can't be moved or deleted.

### What is checked

At each push on `release/**`:

| Check | Core | Docs | Desktop |
|---|---|---|---|
| `scripts/check.sh` (macOS and Linux, the links for the docs) | yes | yes | yes, with the core of `core-version` |
| The version in `Cargo.toml` is the branch's | yes | | yes |
| `core-version` has the same `X.Y` as the app | | | yes |
| The golden workspace of the version is there (ADR 0037) | yes | | |
| The release notes are written, not a draft (ADR 0050) | | | yes |
| Every fix of the branch is back in `proto` | yes | yes | yes |
| The core of `core-version` is released (its tag exists), and the checks ran with it; for `X.Y.0`, the docs are released too | | | yes, last |

Until its tag exists, the core of `core-version` is the one of its release
branch. For a desktop-only patch, the tag is there from the start, and the
last check passes with the others.

The iPad has the same checks as the desktop, with its own tools: the app
builds with the core of `core-version`, the version of its `Info.plist` is
the branch's, its release notes are written, its fixes are back in `proto`,
and that core is released.

These checks only run on `release/X.Y.Z`: a pull request to `main` from any
other branch never gets them, so it can't be merged.

### The pull request

When the checks of a repository pass, all but the last of the table, its
workflow opens the pull request to `main`, or leaves the one already open.
It stays open during the freeze.
**The week of daily use can't be checked by a machine: merging is how
Alexandre says it is done.**

### Merging publishes

- **Core and docs**: merging makes the tag `vX.Y.Z` on `main`.
- **iPad**: merging makes the tag, once the app has been built with the core
  of its `core-version`. It is then installed from a Mac, with
  `scripts/install-on-ipad.sh`; publishing it (TestFlight, the App Store)
  is a decision for later.
- **Desktop**, merged last: one workflow builds the macOS and Linux apps
  with the core at that tag, and only when both are built makes the tag and
  the GitHub Release, signs the update feed and tells the website. It is
  today's `release.yml`, started by the merge instead of the tag.

Each repository tags itself, so no secret that writes to another repository
is needed.

## Consequences

- `scripts/release.sh` changes role: it starts a release instead of
  publishing it. Its checks become a script that the workflows and a
  computer both run, with tests.
- Publishing depends on GitHub: while its workflows are down, nothing can
  be released. The builds were already made there.
- The release workflow stops requiring the same version in the core and
  the desktop.
- Candidates are still built and installed locally, from the release
  branch. `install-candidate.sh` reads `core-version` instead of requiring
  the app's version in the core.
- Releasing `X.Y.0` takes three merges in order, and running the desktop's
  last check again after the first two. A desktop-only patch takes one.
- If that last check fails once the core is tagged, that number is spent:
  the fix is released under the next one. The same core was tested before
  its merge, so this should be rare.
- If a build fails after the desktop's merge, nothing is published: the
  workflow is run again.
- Linux is tested before a release, not after.
- To set up by hand on GitHub: the rulesets, and the permission for
  workflows to open pull requests.
- `CLAUDE.md` changes when this is built, not before.
- The iPad never holds back the desktop: it has its own pull request, and
  can follow a few days later. But an iPad still at `0.1` doesn't sync with
  a desktop at `0.2`, so all the devices move to a new `X.Y` together.
- `atelier-ipad` is private: protecting its `main` needs a paid plan, or a
  public repository. Until then the rule holds there by agreement only, and
  its builds on GitHub's Macs use the minutes of the plan.
- The core must refuse, in its tests, a patch that changes a saved format or
  the version of the exchange between devices.
- `atelier-website` is not concerned: it publishes itself from its own
  `main`.
