# Making a release

> [Home](../README.md) › [Developer guide](README.md)

> **Not built yet.** This page describes the way decided in
> [ADR 0111](../adr/0111-releases-through-a-pull-request.md). Until it is built, `main` isn't protected, and today's
> `scripts/release.sh` (in `atelier-desktop`) merges into `main`, tags and
> publishes by itself.

## In short

```mermaid
flowchart LR
    proto["proto<br/>everyday work"] -->|cut| release["release/X.Y.Z<br/>fixes, notes, version"]
    release -->|each push| checks{"Checks"}
    checks -->|something is missing| release
    checks -->|all there| pr["Pull request<br/>to main"]
    pr -->|a week of use,<br/>then merge| main["main<br/>protected"]
    main --> tag["Tag vX.Y.Z<br/>and GitHub Release"]
    release -->|fixes merged back| proto
```

- **`proto`** is where we work.
- **`release/X.Y.Z`** is one version being settled. It only takes the fixes
  allowed in a freeze ([ADR 0036](../adr/0036-release-cycle-open-window-and-freeze.md)).
- **`main`** is what is published. Nobody pushes to it.

## Which number, which repositories

| | `X.Y.0` (`0.2.0`) | `X.Y.Z`, a patch (`0.2.1`) |
|---|---|---|
| What it brings | Features, changes of saved formats or of the sync | Small fixes of one app, desktop or iPad |
| Repositories | Core, docs, desktop, then the iPad | That app; the core only if the fix is in it |
| Cut from | `proto` | The version it repairs |

**`X.Y` is shared, `Z` belongs to each app.** For example:

| | Version | Built with the core |
|---|---|---|
| Core | `0.2.0` | |
| Desktop, after three small fixes | `0.2.3` | `0.2.0` |
| iPad, after one | `0.2.1` | `0.2.0` |

They open the same workspaces and sync together, because they are all `0.2`.
The file `core-version` of each app says which core it is built with.

Can it be a patch?

| The change | |
|---|---|
| A colour, a margin, a text, a shortcut, a small bug of one app | Yes, that app alone |
| A small bug of the core that changes no format | Yes, with `--with-core` |
| A saved format, or what devices send each other | No: the next `X.Y.0` |
| A new feature | No: the next `X.Y.0` |

## Step by step

The example releases `0.2.0`.

### 1. Start it from your computer

In `atelier-desktop`:

```bash
scripts/release.sh 0.2.0
```

The script checks the three repositories, creates `release/0.2.0` in each,
sets the versions, makes the golden workspace of the core, drafts the
release notes, commits, then pushes the branches once you confirm. It
publishes nothing and never touches `main`.

### 2. Write the release notes

In `atelier-desktop`, `release-notes/0.2.0.md`: rewrite each line of the
draft for the people who use the app, and remove the draft's marker. It is
the one thing the script can't do.

Merge the branch back into `proto`, then push both: the checks refuse a
release branch holding something `proto` doesn't have.

### 3. Let the checks run

Each push on the release branch runs them on GitHub, on macOS and Linux.
Once everything is there, the pull request to `main` opens by itself.

### 4. Use the candidate for a week

In `atelier-desktop`, on the release branch:

```bash
scripts/install-candidate.sh 0.2.0-rc.1
```

It replaces the installed app and opens **your real workspace**: make a
backup first when the version changes the saved format.

A bug allowed in a freeze is fixed on the release branch, with its failing
test, and merged back into `proto`. Then install `-rc.2`, and the week
starts again.

### 5. Merge, in this order

1. The pull request of **`atelier-core`**: its tag `v0.2.0` is made.
2. The pull request of **`atelier-docs`**: the same.
3. In **`atelier-desktop`**, run the last check again (it waits for the two
   tags), then merge. The apps are built, then the tag, the GitHub Release
   and the update feed are published.

4. In **`atelier-ipad`**, whenever it is ready: the same steps, from its own
   `scripts/release.sh 0.2.0`. Its merge makes the tag; then install it with
   `scripts/install-on-ipad.sh`.

An iPad still at `0.1` doesn't sync with a desktop at `0.2`: update all the
devices together.

The installed desktop apps update themselves, and `atelier-website` receives a pull
request with the new version.

## A patch

For a small fix of one app, in its repository (here the desktop):

```bash
scripts/release.sh 0.2.1
```

`release/0.2.1` is cut from `v0.2.0` in the desktop only, and the app keeps
the core `0.2.0`. Bring the fix with its failing test, write the notes, merge
back into `proto`: one pull request, one merge. The other app doesn't move.

If the fix is in the core, add `--with-core`: the core gets a release branch
with its own next number, `core-version` names it, and the core's pull
request is merged first. The other app takes that core with its own next
patch, if it needs the fix.

A patch is used every day for a week like any version, unless it repairs
something that can't wait: Alexandre decides.

## When something goes wrong

| What happens | What to do |
|---|---|
| A check is red | Fix it on the release branch and push: the pull request follows |
| "Every fix is back in `proto`" is red | Merge the release branch into `proto`, push, run the check again |
| The build fails after the merge | Nothing is published: run the workflow again |
| The code itself is wrong after the merge | Release a patch, `0.2.1` |
| A published version has a serious bug | Release a patch: a tag is never moved |

## Setting GitHub up, once

In each repository (public, or in a paid plan: `atelier-ipad` is private):

- a ruleset on `main`: pull request required, no approval, the checks
  required, merge commits only, no force push, no deletion, and nobody on
  the list of exceptions;
- a ruleset on the tags `v*`: no change, no deletion;
- in Settings › Actions › General: allow workflows to create pull requests.
