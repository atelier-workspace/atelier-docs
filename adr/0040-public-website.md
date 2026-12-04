# ADR 0040: A public website, in its own repository

- **Status**: accepted (2026-12-03)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0002](0002-multiple-repositories.md) (one repository
  per role).

## Context

Atelier has no page that explains it to someone who doesn't know it: what
it is, where it is going, how it differs from the apps people already use,
and where to download it. Alexandre wants a small site for that, hosted on
GitHub, with the site of the Zed editor as its main inspiration.

## Options

1. **A folder in `atelier-docs`**, served by GitHub Pages. One repository
   less, but the docs are written for us (and partly in French), not for
   visitors, and their links check would mix with the site's.
2. **A static site generator** (Zola, Astro…). Templates and Markdown
   pages, but a build step and a dependency to keep up to date for what
   is one page today.
3. **Its own repository, `atelier-website`, in plain HTML, CSS and
   JavaScript**, served by GitHub Pages.

And for what GitHub Pages serves:

- **the sources as they are**: nothing to build, but one long page that
  is hard to read, or several files the browser fetches one by one;
- **a compressed copy committed to a `gh-pages` branch**: a second
  history full of unreadable files, easy to forget to update;
- **a copy built by GitHub Actions from readable sources**, never
  committed. The tools: the Python standard library to assemble the page,
  and [minify](https://github.com/tdewolff/minify) to compress it (one
  program with no dependencies, MIT licence). esbuild was set aside: it
  doesn't compress HTML and needs Node.

## Decision

Option 3.

- **One page** in plain HTML, CSS and JavaScript, with no framework. A
  generator can come later, if the site grows past three or four pages.
- **Two versions of the site.** `src/` is the readable one we edit,
  split into short files (the page, three stylesheets, three scripts, one
  file per icon). `scripts/build.sh` assembles them into one page, keeps
  only the icons it uses, and compresses it with minify, in `dist/`.
- **Published by GitHub Actions when `main` changes**: it runs the checks,
  builds `dist/` and deploys it; `dist/` is never committed. Work happens
  on `proto` like in the other repositories. The site has no release
  candidates: the freeze of
  [ADR 0036](0036-release-cycle-open-window-and-freeze.md) is for the app.
- **A release of the app asks for an update of the site.** The version
  and the date the site shows live in `src/release.json`. When
  `atelier-desktop` publishes a release (not a release candidate), its
  release workflow sends an `app-released` signal to `atelier-website`,
  saying whether `src/theme.rs` changed since the previous release. The
  site's "App release" workflow records the version on a branch and opens
  a pull request to `proto`, with a list of what a person must check: the
  roadmap, the sketch of the app, the comparison. A daily check of the
  releases from the site was set aside: up to a day late, and it needs a
  token all the same, as `atelier-desktop` is private.
- **Light files**: the paper's grain is the app's texture reduced to one
  channel and its transparency, at half size (75 KB instead of 410 KB);
  Lilex is the plain web font (72 KB), not the Nerd Font the app ships.
- **The repository is public**, as GitHub Pages needs for a free
  organisation.
- **The look is the app's**: the "Ice" paper with its dot grid and grain,
  the app's blue, Lora for titles, Inter for text, Lilex for code, Lucide
  icons. The structure (fine rules, framed sections, a large view of the
  product) follows Zed's site.
- **The first screen shows a working sketch of the app** in HTML, not a
  screenshot: a page, a database and a whiteboard, opened from the
  sidebar, with cards that can be dragged. Its colours and sizes come from
  `atelier-desktop/src/theme.rs`. On Linux it draws GTK window buttons
  instead of the macOS ones.
- **The comparison with other apps is honest and dated**: "Coming
  from …?" says what a visitor keeps, gains and doesn't have yet, for one
  app at a time; a full table opens on demand.

## Consequences

- A fourth repository, cloned next to the others, with the same `proto`
  and `main` branches and its own `scripts/check.sh`.
- Building the site locally needs `minify` (`brew install minify`); the
  workflow downloads a pinned release and checks its checksum.
- GitHub Pages' source is "GitHub Actions", not a branch.
- The signal needs a fine-grained token that may only write to
  `atelier-website`, kept as the `WEBSITE_DISPATCH_TOKEN` secret of
  `atelier-desktop`, and the organisation must let GitHub Actions open
  pull requests. Without the token, a release still succeeds and warns;
  the "App release" workflow can then be run by hand.
- The sketch of the app must follow the app's look by hand when it
  changes; nothing checks it.
- The download links point to the Releases of `atelier-desktop`, which
  visitors can only reach once that repository is public.
- Inter and Lora still load from Google Fonts; serving them from the
  site, like Lilex, is left for later.
