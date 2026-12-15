# ADR 0024: Importing from Notion

- **Status**: accepted (2026-11-29). Alexandre validated the proposed
  conversions and the two dependencies; the HTTP client is decided
  later, on its own.
- **Revised by**: [ADR 0057](0057-importing-a-folder-of-markdown-notes.md)
  (one import window; a reader per format),
  [ADR 0062](0062-the-import-report-as-a-page.md) (the report is a page),
  [ADR 0074](0074-simple-tables-in-a-page.md) (simple tables stay tables).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0023](0023-data-sources-and-view-blocks.md) (data
  sources and view blocks), [ADR 0008](0008-databases.md) (databases).

## Context

Atelier's first alpha (v0.0.1) should let people bring their notes from
the app they leave. Notion comes first: it is the most common, and the
closest to Atelier. The import was planned for the beta (roadmap B8); it
moves to v0.0.1. The menu is meant to welcome other apps later (Anytype,
AppFlowy, Obsidian, Craft).

Notion exports pages as a `.zip`, in **HTML** or in **Markdown & CSV**
(Notion's help: "Export your content"). We studied real exports of a test
workspace (2026-11-28): a page using almost every block type, a database
with almost every property type, and a page showing that database through
a linked view.

What we learned:

- **The whole-workspace export** first gave an empty archive (22 bytes,
  2026-11-28); it worked the next day (see "The whole-workspace export"
  below). Exporting **a page with its sub-pages** works too.
- **HTML holds much more than Markdown & CSV.** Markdown loses page icons,
  toggles (they become headings and bullets), colours (of text, blocks
  and options), dates in text, and every property type (a CSV cell is
  formatted text: `US$12,000.00`, `03/24/2025`). HTML keeps them through
  `data-notion-*` attributes, the classes of blocks, `<time datetime>` in
  ISO form, option colours (`select-value-color-yellow`), and the **type
  of every property** on each row page (`property-row-number`,
  `property-row-select`…). Markdown's only extra is a CSV listing the
  columns a view shows.
- **Structure**: each page is `Title <32-character id>.html`; its files and
  sub-pages sit in a folder named after it. Links to pages carry the
  page's id (`data-notion-page-id`).
- **A linked view** is exported with a full copy of its database: the same
  rows, with the same ids, and the database's id in the names of its CSV
  file and folder. The view's filters, sorts and columns are not exported,
  nor are any database's views: a table only.
- Some blocks arrive already flattened to text by Notion (bookmarks,
  synced blocks, meeting notes).
- The archive points outside: Notion's own icons
  (`app.notion.com/icons/…`), avatars, scripts for code colouring. The
  files of the pages themselves (images, PDFs…) are inside the archive.

### The whole-workspace export (studied 2026-11-29)

It holds every top-level page and database of the workspace (including
the ones the exporting app makes by itself), with the same HTML blocks as
a page export, but:

- everything sits in one more folder (`Export-<id>/`), and files (images,
  PDFs…) are gathered in a shared `attachments/<id>/` folder, each once,
  linked from the pages that use them: **files are found through the
  pages' links**, not by folder, in both kinds of export;
- a database's page only links to its CSV (`Title <id>_all.csv`): no
  table, no option colours there. Its rows come from the row pages (which
  keep each property's type and the option colours) and the CSV;
- a page showing a database links to the database's page itself (with its
  id), which makes linked views easier to find;
- some databases list their view's filters and sorts ("Metadata: Filters &
  Sorts"), which a page export leaves out;
- it **leaves out** formula, relation, rollup, button and verification
  properties (not even their column), the names in person properties, and
  some sub-pages (meeting notes). A page export keeps them: the report
  says what a workspace export couldn't bring.

None of this changes the decisions below: the reader takes both, and the
report tells the difference.

## Options

For the format:

1. **HTML** (chosen): everything above, at the cost of an HTML reader.
2. Markdown & CSV: simpler to read, but types, colours, icons and
   toggles would have to be guessed or lost. Kept for later importers
   (Obsidian's notes are Markdown).
3. Notion's API: needs the user to create an integration and a token,
   and the network. Not for a local-first app's first import.

For where the code lives:

1. **A reader per app, one shared writer** (chosen): each importer turns
   its export into a neutral tree (`ImportedTree`: pages, blocks,
   databases, files), and one writer creates the documents in the
   workspace. Rules like "a database met twice is created once" or "every
   conversion is reported" live once, in the writer.
2. One importer per app writing straight into the workspace: each would
   repeat the same rules.

## Decision

### What is imported

- **Pages and databases**, from **a whole-workspace export** or from one
  or several `.zip` files of page exports (several can be chosen at
  once), with the same reader.
- Into the workspace's top level, keeping the exported tree (a page and
  its sub-pages, a database and its rows).
- Everything runs in the **core** (`atelier-core`, module `import`), with
  no interface: it is tested on export files. The app only chooses the
  files, shows the progress, and shows the report.

### Blocks

| Notion | Atelier |
|---|---|
| Text, headings 1 to 3, bulleted and numbered lists (nested), to-do (ticked or not), quote, divider, code (its language is kept for later), equation (inline and block, from its LaTeX source) | The same block |
| Heading 4 | Heading 4 |
| Toggle | Toggle, open or closed as exported |
| Toggle heading 1 to 4 | Toggle heading of the same level, open or closed as exported |
| Callout, with its icon | Callout (its icon when Atelier's callout gets one; reported until then) |
| Bold, italic, underline, strikethrough, inline code, link | The same style |
| Text colour and highlight, block background | Dropped (reported) until Atelier has colours |
| Date mention (`<time datetime>`) | Date mention |
| Page mention or link to a page | Mention of the imported page; text if the page isn't in the import (reported) |
| Image | Image block, the file copied (encrypted) into the workspace |
| File, PDF, audio, video, HTML embed | File block, the file copied |
| Sub-page | Sub-page |
| Database shown in the page (inline database, linked view) | View block (ADR 0023) on the database, created once |
| Simple table | A table block once Atelier has one; until then, a bulleted list per row (reported) |
| Columns | Their blocks one after the other (reported) |
| Tabs | A toggle per tab, holding its blocks (reported) |
| Table of contents | Dropped (Atelier will compute its own; reported) |
| Bookmark, synced block, meeting notes | Already text in the export: imported as text |
| Comments | Not imported (reported) |

### Databases

- Each database is created **once per import**, keyed by its Notion id
  (from its file names and its rows' ids). Every other place showing it
  becomes a view block on it (ADR 0023). Two separate imports of the same
  database create two databases; no Notion id is kept in the workspace.
- Its view is a table (views aren't exported). A view block copies it.
- The **type of each property** comes from the row pages' classes; when
  the database has no row, from the icons of its columns, else text.

| Notion property | Atelier |
|---|---|
| Title, text, number, select, multi-select, status, checkbox, URL, email, phone, date, created time, last edited time | The same type |
| Number formats | Number, percent, or a currency Atelier knows (€, $, £, ¥, CHF); other currencies become plain numbers (reported) |
| Option colours | The same colour |
| Status groups (not exported) | "Not started" → To-do, "In progress" → In progress, "Done" → Complete; other options go to To-do (reported) |
| Formula, rollup | Their value, frozen as text (reported) |
| Relation | The related pages' titles, as text (reported) |
| Person, created by, last edited by | The names, as text (reported) |
| Files | The file names as text, and the files as file blocks at the top of the row's page (reported) |
| Auto-increment ID | Number |
| Place | Text |
| Button, verification | Dropped (reported) |
| Database templates (the untitled page in a database's folder) | Not imported (reported) |

Every line marked "(reported)" was validated by Alexandre (2026-11-29):
an object Atelier doesn't have is decided together. A new case found
while coding is asked the same way.

### Icons and outside resources

- An emoji icon stays an emoji. A Notion icon (`/icons/iterate_blue.svg`)
  becomes the **closest symbol** among Atelier's (a table of names, kept
  in the importer), else a default emoji (reported).
- Files inside the archive are copied into the workspace. Resources
  outside it (avatars, images inserted by address) are **kept as links**
  and reported, for now. Downloading them needs an HTTP client, which
  Atelier will use for more than the import (actions to define together):
  it gets its own decision later, and the import will then download what
  it can.
- Notion's scripts and styles are ignored.

### The report

The import ends with a report listing **every** conversion, page by page:
what was converted, dropped, or downloaded, and what failed. It is shown
by the app and can be copied. Nothing is dropped silently.

### New dependencies (to approve)

| Crate | What for | Licence | Alternatives |
|---|---|---|---|
| `zip` | Reading the `.zip` exports | MIT | Asking the user to unzip first (worse for them); the system's `unzip` (not on every system, and a process per file) |
| `scraper` (on `html5ever`, from the Servo project) | Reading the HTML into a tree and finding elements by class or attribute | ISC; `html5ever` MIT or Apache-2.0; `selectors` and `cssparser` MPL-2.0 (file-level copyleft: only changes to their own files must be shared; we use them unchanged). Accepted by Alexandre 2026-11-29 | `html5ever` alone (lower level: more code for us); a hand-written reader (Notion's HTML is regular, but HTML has many traps: entities, unclosed tags) |

Licences are checked again when each crate is added.

## Steps

1. **Reading the archives** (core): open one or several `.zip`, list the
   pages and their files, build the tree of pages from their links and
   ids. No content yet. Test fixtures: the studied exports, cleaned of
   personal data and of the copyrighted avatar image.
   Done 2026-11-29 (module `import`): `ExportFiles` opens one or several
   `.zip` (an archive inside an archive too), lists their files and reads
   one on demand; a path met twice keeps its first version. A file
   `Title <32 hex>.html` is a page, a `.csv` of the same name makes it a
   database (even without its HTML, `_all.csv` too); a page's sub-pages or
   rows are in the folder named after it. `read_page_export` gives an
   `ImportedTree`: each id once, its kind, title, children and content
   path. It reads a whole-workspace export too (its extra folder belongs
   to no page, so its pages come at the top). The tree is built from paths
   alone: the real order of sub-pages, telling a database's rows from its
   templates, and the files (found through the pages' links) need the
   content (steps 2 and 3). Fixtures in
   `atelier-core/tests/fixtures/notion/` (243 KB, a whole-workspace
   export among them): the name and avatar replaced (in file names too),
   the workspace id zeroed, a screenshot replaced by a placeholder image.
2. **Pages and blocks** (core): the blocks table above, files copied, the
   report. In two parts:
   - **2a, reading** (done 2026-11-29): `read_page_content` reads a page's
     HTML (with `scraper`) into an `ImportedPage`: its title (from the
     content), icon (an emoji, or the app's symbol name for step 4),
     cover, blocks and notes. A block is either ready (`Block`, styles,
     dates, equations, mentions and sub-page blocks already pointing to
     the import's documents: each `ImportedDocument` gets its workspace id
     when the export is read), a file of the export to add (image or
     file), or a database view. The conversions follow the table above;
     each leaves one note per page ("tabs became toggles"…). Files are
     found through the page's links (`%20` read back, paths resolved),
     in a page export as in a workspace export's `attachments/`; a linked
     view finds its database by its link, its rows, or its title. A line
     break at the end of a block, or a block of line breaks only, is the
     export's layout and is dropped. The real order of sub-pages is the
     order of their page blocks.
   - **2b, writing** (done 2026-11-29): `Workspace::import_export` reads
     the tree, builds every document in memory, then adds them together
     after the top-level documents (one undo step with the app's). Pages
     get their blocks, icon (emoji) and cover; files go into the
     workspace (an image Atelier can't show becomes a file; one too big or
     unreadable is left out, with a note). Memory: the archive is read file
     by file, pages are light, and **each file is written to the disk as
     soon as it is read** instead of waiting in memory for the next save,
     so a workspace of gigabytes of attachments never needs that much
     memory. Files of an import that stops before its pages are added are
     used by nothing: the tidying when the app quits deletes them (ADR
     0022). Progress, cancelling and running in the background come with
     the app's import screen (step 5). A page block for a page placed
     elsewhere becomes a mention; sub-pages the content doesn't link get a
     page block at the end; depths the page rules refuse are flattened. A
     database shown by a view block of its parent page moves to the top
     level, marked as made in a page (ADR 0023). Databases get their
     title, icon and cover only: their rows and values come in step 3.
     The result is an `ImportReport`: the documents created, and the notes
     of each page.
3. **Databases** (core): properties, values, rows, created once; view
   blocks for inline databases and linked views. Done 2026-11-29:
   `read_database_content` takes the columns and the rows' order from the
   database page's table (a page export) or its CSV (a workspace export,
   rows matched to pages by title), each property's type from the row
   pages' tables, and the values and option colours from the same
   tables; a page of the database's folder that neither lists is a
   template, left out. Numbers get their format from how a value is
   written (`US$12,000.00` → dollars, `75%` → percent, `5,000` →
   thousands); statuses are grouped by name; the conversions follow the
   table above, each with its note. The writer gives each database its
   properties (its title property renamed after the first column) and
   rows, each row page its values, and the files of its file properties
   at its top. A column no row shows becomes text. Bug found by the
   tests: in a page export, a linked view's table links its rows first;
   only a database can be a view's target now. Not imported yet: the
   view's filters and sorts that a workspace export lists.
4. **Icons** (core): Notion icons to Atelier's symbols. Downloads come
   with the HTTP client's own decision. Done 2026-11-29: `closest_symbol`
   drops the colour at the end of the name (`iterate_blue` → `iterate`)
   and looks its words up in a table (about 200 words, the most precise
   first: "calendar" → `time`, "groups" → `people`, "iterate" → `layers`,
   "chart" → `stats-chart`…), giving one of Atelier's 81 symbols; a name
   nothing matches leaves the icon out. Each case has its note in the
   report. `IMPORT_SYMBOLS` lists every symbol the table gives: the
   desktop app's tests check that it has each one.
5. **The app**: an "Import" entry (Settings, and the sidebar), choosing
   files, progress, the report. Done 2026-11-29, as Alexandre decided:
   - a **whole workspace** from Settings ("Import a Notion workspace…"),
     to the top level; **a page and its sub-pages** from any page's menu
     ("Import from Notion…"), **under that page**. Several `.zip` can be
     chosen at once;
   - the core's `ImportJob` works **a few milliseconds per frame** (8 ms
     every 16 ms) on the interface's thread: the workspace and its
     database are only changed from that thread, so splitting the work
     keeps the app responsive without sharing them. Nothing reaches the
     tree before `finish`, which adds everything as **one undo step**;
   - the progress sits **at the bottom of the sidebar** ("Importing… 120 /
     400" and a bar), so the user keeps working; its "×" asks before
     stopping ("Stop the import?"), and stopping adds nothing;
   - while it runs, **the page receiving the import and its ancestors
     can't be moved, binned or deleted** (`ImportJob::protects`): the app
     says so in a notice. If that page is gone anyway, the import goes to
     the top level and the report says so;
   - at the end, "Import finished · View report" opens the report: what
     was imported, then every conversion page by page (a click opens the
     page), with "Copy report" and "Done".
   A simple version with the existing components, for Alexandre to
   refine with a mock-up. Later: reading the HTML on another thread (the
   heaviest part), if big imports need it.

6. **More of a database's table view** (core). Done 2026-12-08, from the
   HTML export alone:
   - the sorts listed in "Metadata: Filters & Sorts" go to the table view
     (view blocks copy it). Its filters come with an empty condition:
     each is reported, not imported;
   - when the columns come from a CSV (alphabetical), they take the order
     of the row pages' tables of properties, the title staying first. A
     page export's table keeps its own order;
   - a database's description is reported as left out: Atelier's
     databases have none;
   - a page export gives each column's width as a share of the table.
     The most frequent share (the title aside) counts as the app's default
     width (200 px) and the others are scaled from it, within a view's
     bounds (80 to 800 px). An approximation, accepted as one; no width is
     taken when no share repeats;
   - the report says once that the export describes neither views (names,
     layouts) nor hidden columns.

   A database exported without its own page takes its columns' order and
   widths from the table of a page showing it (the rows still come from
   the CSV, as that view may be filtered). Comments on a database's page
   are reported.

   No saved-format change.

## Consequences

- People coming from Notion keep their pages, databases and files, with
  the structure, and know exactly what changed.
- Two new dependencies in the core, both permissive.
- The neutral tree prepares the other importers: only their readers are
  new.
- Notion's export format may change: the fixtures and their tests will
  show it, and the reader follows.

## Open points

- ~~Whether the app offers "Import here" in a page's menu~~: yes, decided
  2026-11-29 ("Import from Notion…" in a page's menu imports under it).
