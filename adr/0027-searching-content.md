# ADR 0027: Searching the pages' content (omnisearch)

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0003](0003-encrypted-local-database.md) (one
  encrypted SQLite file), [ADR 0009](0009-no-migrations-before-first-release.md),
  [ADR 0018](0018-search-palette-and-workspace-name.md) (the first Cmd+K
  palette, titles only), [ADR 0026](0026-crash-safety.md).
- **Implementation**: `search` module and `Workspace::search` in the core,
  the `search` and `search_rows` tables of `SqlitePageStore`;
  `editor/omnisearch.rs` in the desktop app.

## Context

Searching the pages' content is one of the essentials of the v0 (roadmap,
phase 3). Cmd+K only looked at titles, in memory
(`Workspace::documents_matching`). Alexandre wants one search bar, in the
spirit of Arc's, that by default looks at everything (titles and content of
pages, databases, whiteboards), with keywords turned into filters by Tab,
and the arrows and Enter to pick a result.

The index must stay encrypted, follow every change, survive crashes like the
rest of a save, and stay fast with thousands of pages.

## Options

**The index**

1. **SQLite FTS5, inside the SQLCipher file.** Already compiled into the
   bundled SQLCipher (4.19, SQLite 3.53, `SQLITE_ENABLE_FTS5`): no new
   dependency (public domain). Its tables are in the encrypted file, and
   it is written in the same transaction as the page, so the index can
   never disagree with the pages, even after a crash. Ranking by bm25,
   prefix queries, no typo tolerance.
2. **Tantivy** (MIT). Better ranking and typo tolerance, but 60 to 100
   more crates, an index in files of its own, **unencrypted** unless we
   write an encrypting storage layer for it, a writer that reserves 15 to
   50 MB of memory, and two stores to reconcile after a crash.

**Existing workspaces**

1. **The index is a cache**, rebuilt at opening when missing or outdated:
   existing workspaces keep opening, but a second path to write the index
   and a version row to keep.
2. **A new layout version** (`SCHEMA_VERSION` 9 → 10): older workspaces are
   refused, as ADR 0009 says for every layout change before the first
   release. One way to write the index: the save.

## Decision

- **FTS5** (option 1), and **a new layout version** (option 2): the
  lighter code, and the rule we already follow. Alexandre accepted losing
  the current prototype workspace.
- Two new tables:
  - `search`: an FTS5 table with two columns, `title` and `body`,
    tokenized by `unicode61 remove_diacritics 2` (case and accents
    ignored: "État" finds "etat") with prefix indexes of 2 and 3
    characters (typing "osa" finds "Osaka" quickly);
  - `search_rows`: which FTS5 row holds which document (document ids are
    blobs, FTS5 rows are numbers).
- **What is indexed** (`SearchableText`): the title, and as the body the
  text of every block that has some (inline objects like mentions become
  spaces), the names of files, and a row's text values (text, URL, email,
  phone). Whiteboards have a title only. Documents in the Bin stay
  indexed: the "Bin" filter searches them.
- **Upkeep**: `save_changes` re-indexes every saved document and removes
  the removed ones, in its one transaction. Unsaved documents (at most one
  second old) are searched in memory and replace what the index says
  about them, so results are always current.
- **Matching**: the query is split into words; a document matches when
  every word starts a word of its title or body. Titles are also matched
  in memory as before (anywhere in the title). The content is searched
  from 2 characters on: one character would match nearly everything.
  `MemoryPageStore` follows the same rules without FTS5, for the tests.
- **Ranking**, in tiers:
  1. titles starting with the query;
  2. titles containing it;
  3. titles holding every word of the query;
  4. content matches: unsaved documents first, then by bm25 with the title
     weighing ten times the body.

  Each content result carries an **excerpt**: the line of the first
  match, cut around it, with the matched words highlighted.
- **Filters**: a keyword typed alone, then Tab, becomes a chip in the
  field; Backspace in the empty field removes it. Keywords ignore case.

  | Keyword | Filter |
  |---|---|
  | `db`, `database` | database names only |
  | `page`, `pages` | everything, pages first |
  | `wb`, `whiteboard` | whiteboards only |
  | `title`, `titles` | titles only |
  | `bin` | what is in the Bin |
  | Tab on a highlighted result (when the field is not a keyword) | inside it: its sub-pages, or a database's rows |

  "DB", Tab, Tab is the last rule after the first: the second Tab
  searches inside the highlighted database (the first one by default).
  Searching inside a document, the document itself comes first when what
  is typed matches it (an empty field lists only what it holds).
- **Enter on a result found by its content** opens it at the block where
  it matched: `first_match` (core) finds the first block holding a word
  of the query, the way the excerpt finds its line; the cursor goes to the
  start of that word (the page scrolls to it), and the block flashes: two
  pulses of the accent colour, 600 ms each (`block_flash` in the app). The
  block is found when Enter is pressed, from the page's blocks, rather
  than kept in the index: an index per block would be several times
  larger, for the same result. A result found by its title opens at the
  top; a file block flashes without taking the cursor.
- The palette keeps serving "Move to" and the choice of a data source,
  by title (`documents_matching`); Cmd+K opens the new omnisearch.

## Consequences

- No new dependency for the app; `criterion` joins the core's
  dev-dependencies for the benchmarks (MIT OR Apache-2.0, never shipped).
- Workspaces of layout 9 are refused with the usual error.
- The file grows by about the size of the text plus its index (FTS5 keeps
  a copy of the text, used for the excerpts).
- Saving a page also rewrites its index row: one more statement per saved
  document.
- Later: exact phrases in quotes, opening the closed toggles around a
  matched block (it stays hidden for now), typo tolerance, commands with `>` (command registry),
  recently opened documents when the field is empty.
