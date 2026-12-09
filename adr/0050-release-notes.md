# ADR 0050: Release notes

- **Status**: accepted (2026-12-05)
- **Deciders**: Alexandre, Claude

## Context

A release says what is new only through its commits and the "What was
built" table of the docs. Neither is written for people who use the app:
commits name modules and ADRs ("move the page on screen into a Pane"),
and the history is written for us.

The website should have a page of release notes: every version, newest
first, each with its date and a few short lines saying what was added,
improved and fixed, as other apps publish them. It must follow the
release by itself: `scripts/release.sh` already pushes the tags, the
release workflow already publishes the GitHub Release and signals the
website (ADR 0040), and the website already opens a pull request when it
gets that signal.

## Options

1. **Notes generated from the commits only.** No work at release time,
   but the text is the commits' text: technical, about the code, and full
   of refactors and tests a user doesn't care about.
2. **Notes written in the website.** Readable, but far from the code and
   easy to forget: nothing stops a release without them.
3. **A changelog tool** (git-cliff, release-please). Does the grouping
   well, but it is one more dependency for a job a short script does, and
   its output still needs rewriting for users.
4. **A file of notes per version in `atelier-desktop`, drafted from the
   commits and rewritten by hand**, which `release.sh` requires and every
   other step reads.

## Decision

Option 4.

- **One file per version**: `atelier-desktop/release-notes/X.Y.Z.md`, in
  a small, fixed format:

  ```markdown
  # Atelier 0.0.6

  An optional paragraph saying what this release is about.

  ## Added
  - One sentence per change, written for the people who use the app.

  ## Improved
  ## Fixed
  ## Known issues
  ```

  Only these four sections, in this order, each optional; items are
  single bullets; inside them, only `code`, **bold** and links written
  `[text](https://…)`.
  British English, like the app. The format is small on purpose: the
  website reads it with a few lines of Python, without a Markdown
  library.
- **A draft from the commits**: `scripts/release-notes.py draft X.Y.Z`
  lists the commits of the core and the desktop app since the last
  release: `feat` under Added, `perf` and `style` under Improved, `fix`
  under Fixed; `refactor`, `test`, `docs`, `ci`, `build` and `chore` are
  left out. The draft starts with a marker line; it is rewritten for
  users, then the marker is removed.
- **Required by the release**: `scripts/release.sh` runs
  `scripts/release-notes.py check X.Y.Z` and stops if the file is
  missing, still a draft, or outside the format.
- **One text everywhere**: the release workflow puts the notes at the top
  of the GitHub Release. The website's "App release" workflow fetches the
  file at the release's tag, stores it with its date in
  `src/release-notes/`, and its pull request shows it. The website's
  build turns every stored file into one page, `release-notes.html`:
  newest first, an anchor per version (`#v0.0.6`), its date, a "Latest"
  mark, and a link to the GitHub Release and to the changes since the
  version before.

## Consequences

- Writing the notes is a step of every release, before the freeze ends;
  the draft keeps it to a few minutes.
- Notes are about what users see. A change that only matters to us stays
  in the commits and the history.
- The website shows only versions that have a notes file: releases before
  0.0.6 have none unless written by hand.
- A change of the format changes `release-notes.py` (desktop) and
  `build.py` (website) together.

## Update (2026-12-09): topics inside a section

A section may be split into topics with `### Dates` lines. Then every item
is under a topic; a topic has at least one item and appears once per
section. The check (`release-notes.py`) and the website's reader
(`release_notes.py`) enforce it, and the page shows a small heading per
topic. Sections without topics stay as they were.

## Update (2026-12-09): the site reads the notes itself

The website no longer stores a copy of each version's notes. Its build
reads `release-notes/X.Y.Z.md` from `atelier-desktop` at each official
release's tag, with the date of the GitHub Release, and the website
workflow builds the site again when the app is released. A release whose
tag has no such file is left out; a file in the website's
`src/release-notes/` still wins, for versions written before this change
(0.0.5). A build without the network stops, unless
`RELEASE_NOTES_OFFLINE=1` says to use the local files only. The "App
release" pull request now only updates `release.json` and the checklist.
