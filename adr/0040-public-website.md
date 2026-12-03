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
   JavaScript**, served by GitHub Pages with no build.

## Decision

Option 3.

- **One page** in plain HTML, CSS and JavaScript, with no framework and no
  build step. A generator can come later, if the site grows past three or
  four pages.
- **Served by GitHub Pages from `main`.** Work happens on `proto` like in
  the other repositories; merging into `main` publishes it. The site has
  no release candidates: the freeze of
  [ADR 0036](0036-release-cycle-open-window-and-freeze.md) is for the app.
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
- The sketch of the app must follow the app's look by hand when it
  changes; nothing checks it.
- The download links point to the Releases of `atelier-desktop`, which
  visitors can only reach once that repository is public.
- Inter and Lora still load from Google Fonts; serving them from the
  site, like Lilex, is left for later.
