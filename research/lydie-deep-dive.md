# Lydie, in depth: developer docs and source

> [Home](../README.md) › [Research](README.md)

- **Date**: 2026-12-14
- **Sources**: [developers.lydie.co](https://developers.lydie.co/) (read as
  its `.md` pages), [lydiehq/lydie](https://github.com/lydiehq/lydie)
  (`main`, README, `AGENTS.md` files, CI, `check-boundaries.ts`)
- **Question**: Lydie's architecture looks close to ours. What can we take
  from how it is built?
- **Follows**: [Fibery, Lydie and Grape](fibery-lydie-grape.md), which covers
  the product. This page covers the engineering. Everything here comes from
  reading docs and `AGENTS.md` files, not from running the code. Lydie is an
  alpha: some of it may change.

## Why it is worth a second look

Lydie is built like a core with thin shells, which is also our shape. The
language is different (TypeScript, Bun, Electron), but most ideas are about
*structure and rules*, not about the language.

## 1. One list of operations, many doors (the "contract")

The `contract` package (no internal dependencies, MIT) defines every
user-visible action once, as an **operation** with typed input and output.
From that single list they *generate*:

- the REST API (OpenAPI 3.1),
- the MCP tools for agents,
- the CLI commands.

Rules enforced by tests:

- every operation must have a REST, MCP and CLI form, or say why it is
  `internal`;
- **every operation that changes data must declare its undo**: either
  "inverse" (the handler records the previous value) or "none", and then it
  must be marked destructive;
- generated files are committed, and a check fails if they drift;
- inputs holding secrets must be declared, so logs and journals redact them.

Their motto: anything the app can do, a script or an agent can do too, and
every change can be undone.

**For Atelier**: this is the idea we already have ("edits go through
commands", "the apps talk to the core only through its public API"), made
stricter. Two cheap rules to steal: *every command declares its undo*, and
*one list of commands feeds every outside door* (CLI, a local MCP server, a
future API). See "What to take" below.

## 2. Boundaries enforced by a script

A table in `AGENTS.md` lists, for each package, "may depend on". A script
(`check-boundaries.ts`, run by CI) fails if an import breaks it. It also
forbids UI and plugin code from touching the filesystem or SQLite, and checks
that nothing depends on a private repository.

**For Atelier**: same spirit as our `check.sh` that keeps UI libraries out of
the core, but finer: *a table of allowed edges between our own crates*, so
the architecture is checked, not just described. In Rust, Cargo already
refuses cyclic dependencies; the table would add "this crate may not depend
on that one". A small `cargo metadata` script could do it.

## 3. Undo for people and for agents are separate

- The runtime keeps one undo stack per **scope** (tab or window), 200 steps
  each. One step is one operation or one transaction.
- Agents run under their own scope, so their changes **never land on the
  user's Cmd+Z stack**. Undoing an agent means reverting its whole
  *session* (newest change first, skipping changes someone else touched
  since), as one step.
- A session is the changes made with the same credential; it ends after 30
  minutes without a change, or after an undo.
- Text typing keeps its own history in the editor. Structural actions
  (rename, move, properties) go through the operation stack.
- Every change records **who** did it: `local`, a user, or
  `agent:<app>:<id>:<user>`; the page header shows it.
- Not undoable by design: purging a document, emptying the Bin.
- The activity log merges repeated changes to the same thing by the same
  actor within 10 minutes.

**For Atelier** (AI v2 and automations): separate stacks per actor, sessions
of agent work that can be reviewed and undone in one click, and an `author`
field on every change. Good match with Grape's confirm-before-destructive
pattern from the previous study.

## 4. The folder format, written as a spec

The most reusable document. Highlights (version 1):

- A workspace is a folder. A page is `Name.md`; a page with children is
  `Name.md` plus a `Name/` folder.
- Properties are YAML frontmatter keys. Writes change **only the keys that
  changed**; other bytes, comments and key order are kept. Unknown keys
  survive.
- A database is a folder with a `Name.base` file inside; its rows are the
  notes in the folder. The `.base` file uses Obsidian's own keys (`filters`,
  `formulas`, `properties`, `views`) and puts Lydie-only details under
  `lydie:` keys, so Obsidian still opens it.
- Ids: a UUID in frontmatter if present, else a recorded one, else an id
  **derived from the path** (so a vault never touched by Lydie still gets
  stable ids). Small sync-safe JSON files in a `.lydie/` folder hold what
  cannot live in notes (ids, manual order, trash records, attachment records).
- Relations are stored as `[[wiki links]]` in a property; a link to a missing
  page is kept and resolves later; renames rewrite links in other files.
- Attachments are stored once per hash (SHA-256).
- The Bin is a `.trash/` folder with a record file.
- Names are sanitised on write (`What? A/B` becomes `What- A-B.md`), Windows
  device names are avoided, duplicates get ` 1`, ` 2`.
- Formulas and rollups are **not stored in rows**, only their definition in
  the `.base`.
- Exports are a zip of the same folder; reopening it gives the same workspace.

**For Atelier**: even if we keep our own store, this is the best available
description of what a *good Markdown export (and import)* of pages and
databases looks like, and it is Obsidian-compatible. It is also the answer to
our open question "mirror or not" (see the previous study): it shows the
exact edge cases we would have to handle. It would feed our Obsidian importer
([study](import-obsidian.fr.md)) directly: `.base` files are what Obsidian
Bases writes.

## 5. Byte-exact Markdown round trip

The `markdown` package parses Markdown into the editor's document and writes
it back with a rule: **"100% no-op identity"**: opening and saving a file that
was not edited changes no byte (CRLF, BOM, tabs, final newline kept). Saving
splices only the blocks that changed. If a file was edited outside the app
while open, a **three-way merge** (last agreed version, disk, editor) gives
either a clean result or conflict markers. They test against the public
Obsidian help vault as a corpus.

**For Atelier**: only matters if we read or write the user's own Markdown
files (importers, a mirror). If we do, a "fidelity corpus" test (real vaults
from Obsidian, Anytype, AppFlowy exports, byte-for-byte on untouched files) is
a strong idea and fits our property-based tests.

## 6. Plugins from day one, even if only built in

Almost every feature is a plugin (33 built-in: trash, backlinks, outline,
slash menu, import Notion, Mermaid, quick switcher…). The app itself "has no
features of its own": it hosts layout, tabs, the command palette and undo.
A plugin calls `definePlugin({ id, permissions, activate })` and registers
commands, views, sidebar sections, panels, settings pages, slash items,
importers… Each registration returns a disposer; if `activate` fails,
everything it registered is removed. Plugins only see the plugin API, never
the store. Third-party plugins are not allowed yet, and the "permissions" are
described as least privilege among built-ins, *not* a security boundary.

**For Atelier**: no need for a plugin system now. But the *habit* is cheap:
registering features (commands, importers, slash items, sidebar sections)
through one registry instead of hard-wiring them keeps features separable,
and it is the natural base for our v2 sandboxed AI. Importers as plugins
matches our importer order (Notion, then Obsidian…).

## 7. Local database and sync

- One SQLite database per workspace, through the PowerSync client.
- Search is SQLite FTS5 with prefix matching and a trigram fallback for typos.
- Derived tables (search, link index, property index) are **rebuildable** and
  versioned, so a bug there is fixed by rebuilding, not migrating.
- Migrations are append-only, checked by a test with fixture databases; a
  *newer* database refuses to open (same spirit as our ADR 0009).
- Two ways to keep data in step: live text bodies use a CRDT (Yjs); structured
  data uses an **operation log** replayed by the server, with a list of
  rejected changes and a conflicts table. Sync is **off** today in the code.
- Two implementations of the storage interface (SQLite and in-memory) must
  pass the **same parity test** on every operation.

**For Atelier**: the operation log as the unit of sync fits our command
engine. The "rebuildable derived data" and the "parity test between two
storage implementations" are directly reusable in Rust (a trait with a real
and an in-memory implementation, one shared test suite).

## 8. Testing and CI

- A test must "catch a realistic bug no other test catches"; scratch tests
  are deleted before a commit; the store is **never mocked** (a real store on
  a temporary or in-memory database; only network, clock and platform are
  mocked); no fixed sleeps; a flaky test is fixed or deleted the same day;
  expected values are computed by hand, not by the code under test.
- CI: format, types, tests (only the **affected packages** on a PR, everything
  on `main`), boundaries, generated files up to date, **a check that tracked
  files name no private repository or real home folder**, a secret scanner
  (gitleaks), Windows tests, and end-to-end tests of the web and Electron
  apps on Linux, Windows and macOS.
- `bun run check` is their `check.sh`.

**For Atelier**: three ideas for `check.sh`/CI: a gitleaks-style secret scan,
a "no private path in tracked files" check, and "affected crates only" tests
once the workspace grows. The "expected values by hand" rule is a good
addition to our [testing rules](../CLAUDE.md).

## 9. `AGENTS.md` in every package

A root file (package table, commands, CI, test bar, style) plus one file per
package with its own "may depend on", rules, public API and tests. It tells
the agent what *not* to do ("never hand-edit generated files", "check the
boundary table before importing", "disclose AI assistance in the PR").
Contributions are steered to plugins, connectors and importers, and an issue
must precede a large PR.

**For Atelier**: our `CLAUDE.md` is shared and global. A short `CLAUDE.md`
per crate (what it owns, what it may depend on, how to test it) would keep the
rules next to the code. Also, steering outside contributors to importers is a
good open-source habit for later.

## 10. API and MCP design details

Worth copying when we have an API:

- **Date-based API version** in a header (`Lydie-Version: 2026-11-12`), none
  in the URL.
- One error shape: `code`, `message`, `hint`, `details`; clients branch on
  `code`. A `warnings` array on success.
- **Optimistic concurrency**: reading a page returns a `version`; writing
  sends it back as `expectedVersion`; a stale write is a conflict.
- **Precise edits instead of whole-body writes** (`replace`, `insertBefore`,
  `insertAfter`, `append`; all or nothing; the text to replace must match
  exactly once), so an agent never overwrites what a person just typed.
- **MCP tools are per task, not per operation**: about 60 tools, each one
  task, each either a read or a write, destructive ones labelled. Names work
  as well as ids (and ambiguous names fail with the candidates); unknown input
  keys are errors with a hint.
- Permanent deletion, member administration, token management are
  **deliberately not available to agents**.
- Tokens: shown once, only a hash stored, scopes `docs:read`, `docs:write`,
  and a **capture-only scope** (`inbox:write`) that can add to an inbox but
  read nothing; refresh tokens rotate and reuse revokes the grant.
- Docs are published in a machine-readable form (`llms.txt`, `.md` mirror of
  every page, OpenAPI).
- A **local MCP server** on `127.0.0.1` from the desktop app, same tools
  minus the hosted ones.

## 11. Things to be careful about

- **Licences**: AGPL for the app, MIT for some packages. One MIT package
  (`plugin-api`) depends on an AGPL one, which is awkward. If we ever split
  licences between crates, check the dependency direction.
- **Stale paths in their docs** (`client/...`): a repository extracted from a
  bigger one. We avoid this by keeping docs in `atelier-docs` and checking
  links.
- **No sandbox for plugins** and no E2EE in cloud mode: their model assumes
  trust in the app and the server. Ours does not.
- Sync is not switched on yet, so the hardest part (conflicts at scale) is
  untested in public.

## What to take, in order

| # | Idea | Where | Size | Decision needed |
|---|---|---|---|---|
| 1 | Every command declares its undo; undo stack per actor; sessions of agent work | Command engine, AI v2 | Medium | ADR |
| 2 | `author` on every change (local, person, agent) | Core model | Small | With #1 |
| 3 | A table of allowed dependencies between crates, checked in `check.sh` | `check.sh` | Small | No |
| 4 | Secret scan and "no private path" check | `check.sh` | Small | No |
| 5 | Folder format spec as the reference for Markdown export/import (incl. `.base`) | Importers, export | Medium | Link to the "mirror or store" ADR |
| 6 | Fidelity corpus: real vaults, byte-exact on untouched files | Importer tests | Medium | No |
| 7 | Rebuildable derived data (search, links) and a storage trait with a real and an in-memory implementation, one shared test suite | Core storage | Medium | No |
| 8 | One registry for commands, importers, slash items | Core and desktop | Medium | Later |
| 9 | Local MCP server, tools per task, precise edits, no permanent delete for agents | After the public API | Medium | ADR |
| 10 | Date-based API version, one error shape, `expectedVersion` | Public API | Small | With #9 |
| 11 | A short `CLAUDE.md` per crate | Docs | Small | No |
| 12 | "Expected values computed by hand" in the testing rules | `CLAUDE.md` | Tiny | Yes (house rule) |

## Could not verify

- `packages/markdown/SPEC.md`, the UI, CLI, connectors and sync integration
  docs, any plugin's code, `RELEASING.md`, per-package licence files.
- Two files (`plugin-api` and `runtime` `AGENTS.md`) were partly summarised
  by the fetch tool: their last sections are less certain.
- `AGENTS.md` says "oxlint lints" in one section and "no lint packages" in
  another; the real lint setup is unclear.
- How the code behaves: no build, no run. Worth cloning it (`bun run
  dev:web`) to try folder mode on a real Obsidian vault.
