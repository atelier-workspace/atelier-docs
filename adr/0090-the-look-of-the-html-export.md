# ADR 0090: The look of the HTML export

- **Status**: accepted (2026-12-18)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0032](0032-never-lose-anything.md) (the HTML export:
  "blocks are one element each, indented by a CSS variable"; a database
  view block is a link).
- **Builds on**: [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)
  (the app's colours and dark mode),
  [ADR 0051](0051-view-settings-in-page-format-15.md) (a view
  block's card size, column colours, database name),
  [ADR 0080](0080-linked-images.md) (an image's width and place).
- **Implementation**: done (2026-12-18), `atelier-core`:
  `export/html_files.rs` (the page, the cover, the breadcrumbs, the
  index), `export/html_files/blocks.rs` (the blocks as a tree),
  `export/html_files/values.rs` (property values),
  `export/html_files/views.rs` (tables, boards, galleries, tabs),
  `export/html_files/style.css`, and `export/mod.rs` (the rows' covers
  of a gallery among a page's attachments).

## Context

A sample HTML export, opened in a browser, looked far from the app:

- lists were paragraphs with a bullet drawn by CSS: wrong numbers in
  nested lists, and copying a list pasted plain lines;
- toggles and toggle headings always showed their children;
- the cover was a small image shrunk to fit, leaving an empty band;
- a database view block was only a link to the database;
- property values were plain text ("Yes", "Home, Work");
- a block's font (Serif, Mono) and an image's width and place were lost;
- the colours, fonts and spacing were not the app's, and there was no
  dark mode and no print layout.

The export must stay static (ADR 0032): no script, nothing fetched from
the network, readable offline for years.

## Options considered

1. **Keep one element per block, styled harder.** Simple to write, but
   a browser can't number, fold or copy a list it doesn't know is one.
2. **Rebuild the tree of blocks** from their depths (ADR 0004) and use
   the HTML elements that mean the same thing: `<ul>`/`<ol>`, `<details>`.
   Chosen.
3. **Add a small script** for toggles and view tabs. Refused: ADR 0032
   keeps the export script-free, and `<details>` and radio buttons do
   the same without one.

## Decision

A mockup of one page (every block, a database with three views) was
agreed before the code.

- **Blocks are a tree.** Consecutive bulleted, numbered or to-do items
  make one `<ul>` or `<ol>`, each item holding its children. Numbers
  are decimal at every level and restart after another block, bullets
  change shape with depth, as in the app. A toggle or toggle heading is
  a `<details>` holding its children, open or closed as saved. A
  callout shows the app's 💡 beside its text and its children. Any
  other block is followed by its children, indented.
- **What a block keeps**: its font (a class for Serif and Mono), an
  image's saved width and alignment (left, centre, right, full).
- **The cover** is a band across the window, 220 pixels high as in the
  app, the image filling it and showing the part of its height the
  page saved (`object-position`). The patterns are drawn in CSS. The
  icon overlaps the cover's bottom edge.
- **Property values** are drawn as in the app: options as chips of
  their colour, a checkbox as a box, web addresses (only those a
  browser opens safely), mail addresses and phone numbers as links,
  numbers aligned, dates as `<time>`. A row's properties are a list
  under its title.
- **Database views are drawn in the page**: a view block shows its
  views (a table, a board with a column per option, a gallery of cards)
  with their filters, sorts and shown properties, and the database's
  name when the block shows it. Several views are **tabs made of radio
  buttons**: the style sheet shows the checked one's panel, so a click
  switches views with no script. The style sheet has a rule for each of
  the first 12 tabs; views past them are left out. A browser without
  `:has()` (older than 2023) and a printed page show every view under
  its name. A database's own page shows all its views the same way.
  Under each view: how many rows it shows and a link to the CSV file.
- **The theme** is the app's "Blue" tint, light and dark: the same
  OKLCH colours as `atelier-desktop/src/theme/`, written as CSS
  `oklch()`, the dark mode following the computer
  (`prefers-color-scheme`). Text is 708 pixels wide, indents 26 pixels.
  Fonts are named (Lora for Serif, Lilex for Mono) and used when the
  computer has them; otherwise close system fonts. The export doesn't
  carry font files.
- **Print**: no breadcrumbs, every toggle open, every view shown.
- **Breadcrumbs** end on the page itself, with icons. **The index**
  lists the documents as a tree, with their icons.

## Consequences

- Copying a list from an exported page pastes a list; toggles fold.
- `style.css` is a file of its own in the core's source, read with
  `include_str!`, so it can be edited as CSS.
- Text colours, highlights, per-callout icons and image captions are
  not exported: the app doesn't keep them yet. They will come with
  them.
- A page drawing a database in a gallery writes its rows' covers
  among its attachments (`export/mod.rs`, `links_for`), so the cards
  show them even when the rows' pages aren't exported.
- A whiteboard keeps its own light colours in dark mode: its shapes'
  colours are drawn for a light background.
