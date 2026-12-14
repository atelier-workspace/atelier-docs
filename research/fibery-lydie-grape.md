# Fibery, Lydie and Grape

> [Home](../README.md) › [Research](README.md)

- **Date**: 2026-12-14
- **Sites**: [fibery.com](https://fibery.com/), [lydie.co](https://lydie.co/),
  [grape.cool](https://grape.cool/)
- **Question**: three apps close to Atelier's idea. What do they do well, where
  do they differ from us, and what could we reuse?
- **Method**: public marketing pages, pricing, changelogs and docs, read on
  2026-12-14. Nothing was installed or run: every point below is a vendor
  claim, and what we could not verify is listed at the end.

## At a glance

| | Fibery | Lydie | Grape |
|---|---|---|---|
| Idea | Build-your-own relational work platform | Notion alternative on plain Markdown files | "Second brain" notes app, all platforms |
| Audience | Teams (product, agencies, startups) | Small teams, freelancers, Obsidian users | One person, students |
| Licence | ❌ Proprietary SaaS | ✅ AGPL-3.0 app, closed cloud | ❌ Closed source |
| Desktop | macOS, Windows (tech unknown) | Electron (Mac, Linux, Windows early) | macOS, Windows, Linux (tech unknown) |
| Mobile | iOS, Android | ❌ (browser only) | ✅ iOS, iPad, Android, Watch |
| Local-first | ❌ Cloud only | ✅ Folder mode (files) + cloud mode | ✅ Local database, sync opt-in |
| E2EE | ❌ | ❌ (cloud readable) | ⚠️ Locked notes only |
| Self-host | ❌ | ❌ (unverified) | ❌ (own WebDAV/Dropbox on Lifetime) |
| Databases | ✅✅ The core of the product | ✅ Collections, 5 views, relations, rollups, formulas | ⚠️ Table and board notes |
| Whiteboard / stylus | ✅ Whiteboards (paid) | ❌ | ✅ Drawing canvas, handwriting, OCR |
| AI | Credit-metered, fixed providers, MCP | None built in: bring your own (MCP, API, CLI) | Chat and agent over notes, any provider, local models |
| Price | Free, then €12–40 per user per month | Free today; Plus $8 later | Free, then $3–19 per month; $49 lifetime |
| Maturity | Established | Alpha (v2, Nov 2026) | Beta-ish (0.47) |

## Fibery: what we can learn

Not a competitor for individuals, but the best example of a **strict
relational model**.

1. **A clear hierarchy**: Workspace › Space › Database › Entity › Field.
   Relations work across Spaces. Our "data source" and "view block" map well to
   Database and View; our glossary has no equivalent of a Space (a folder of
   databases for one subject).
2. **One database, many views**: board, table, list, gallery, calendar,
   timeline, Gantt, feed, form, map, chart. The list of views is a good
   roadmap order for us (see "To reuse" below).
3. **Per-entity layouts**: each record can have its own page layout, chosen by
   rules. For us: the *card* page of a data source could have its own template.
4. **Whiteboards can contain real records** (entities placed as cards), in both
   directions. Same idea as our planned whiteboard with page links, but the card
   shows live data.
5. **Action buttons and no-code automations**. A button runs a set of changes.
6. **Hidden pre-filled form fields** and "access templates": sharing a whole
   hierarchy in one click.
7. **MCP server on every plan** (OAuth, 50+ tools), while the built-in AI is
   metered by credits.

What we should *not* copy: the steep learning curve (they admit it), the heavy
plan gating, and the cloud-only model. Their own words: formulas are slow on
big databases. A reminder that formulas need a performance budget from day one.

## Lydie: the closest to us, and the most useful

Same promise as Atelier (Notion-like pages and databases, local data, no
limits), different bets: Electron, Markdown files as the storage, a cloud for
teams.

1. **Folder workspace = plain Markdown files + `.base` files for databases.**
   Obsidian can open them, git can version them. This is the opposite of our
   single encrypted store, and shows what users like (no lock-in, files they
   can see). We should decide it explicitly. See "Questions" below.
2. **Undo covers everything an agent or an automation did**, with the author
   shown in the page header ("Edited by Claude for Maya"). Directly useful for
   our per-page AI in v2.
3. **Bring your own AI, no AI built in**: API + MCP server + CLI. Cheap for
   them, and it fits users who already pay for an assistant. A cheap first
   step for Atelier too (a local MCP server over the core's public API).
4. **Notion importer that shows what will come in before writing anything.**
   It brings pages, collections, relations and files; views and formulas must
   be rebuilt. Good model for our importer preview.
5. **Charts as a view** (bar, line, donut, number, heatmap), embeddable in other
   pages with `![[Books.base#Pages per month]]`: a *view of a data source
   embedded by name*.
6. **Buttons and automations on collections** (when status becomes Done, fill
   the "Completed" date; one undo reverts all).
7. **Business conduct**: 90 days' notice before any price or limit change,
   nothing locks when you exceed a limit, public changelog with screenshots.
8. **Machine-readable docs** (`llms.txt`, OpenAPI). Cheap, and useful once we
   have a public API.

Their weaknesses are our selling points: Electron, no E2EE ("our servers can
read it"), alpha quality, no mobile, closed cloud.

## Grape: the closest on audience, strongest on capture and AI

A single-person app: "a library for one person", like Atelier.

1. **Local-first, database location chosen by the user**, sync opt-in. Sync can
   be through the user's own WebDAV, Dropbox or Drive (lifetime plan). That
   matches our "P2P or self-host" idea, with a simpler first step: sync a
   folder through a service the user already has.
2. **Locked notes**: E2EE per note, with a recovery key; locked notes never
   reach the AI. We plan E2EE for everything, but "this page never reaches
   the AI" is a strong rule to keep for our v2 sandbox.
3. **AI safety pattern** (the best part): before a destructive action (delete,
   empty Bin, move to a shared folder) the agent names the change and waits for
   Allow / Don't allow; a version is saved before each AI edit; a backup is
   taken before the Bin is emptied; every step is visible in a trail; answers
   link to the source note or PDF page; one switch turns AI off everywhere;
   memory is an editable list.
4. **AI scope**: chat over one note, one folder or the whole library; any
   provider including Ollama and LM Studio (local), or any OpenAI-compatible
   endpoint.
5. **Capture**: voice notes, system-audio recording of calls and lectures
   without a bot, scans with on-device OCR, web clipper, quick-capture
   shortcut into a chosen folder, share sheet, email-in.
6. **Handwriting**: infinite drawing canvas inside a note, hold the pen still to
   snap a shape, OCR of handwriting, PDFs embedded with in-place annotation.
   Relevant to our stylus and whiteboard plans.
7. **Same data, two shapes**: a board and a table are one toggle; a note can
   *be* a whole table or board, opened full screen.
8. **Import breadth**: Evernote, Apple Notes, Keep, Markdown folders, Anki,
   CSV. **Export**: one note as Word, PDF, HTML or Markdown; the whole library
   as a ZIP of Markdown files with folders as directories; export works on the
   free plan.
9. **Workspaces** (Personal / Work / School), each with its own daily notes and
   Bin.
10. Markdown view of any public page by adding `.md`.

Their weaknesses: five confusing pricing tiers, an AI upsell on every page,
closed source, E2EE only for locked notes, undocumented database format.

## What it means for Atelier

### Confirms our bets

- Local-first and plain-data portability are what both Lydie and Grape lead with:
  this is a selling point, not a niche.
- Nobody combines native Rust performance, E2EE and databases. Lydie is
  Electron without E2EE; Grape has weak databases; Fibery is cloud-only.
- Undo and attribution for AI edits, and confirmation before destructive AI
  actions, are becoming the standard. We planned a sandbox; these two
  patterns should be written into the v2 AI design.

### To reuse (ideas, each needs its own decision)

| Idea | From | Where it fits | Size |
|---|---|---|---|
| Import preview ("what will come in") | Lydie | Importers (Notion, Obsidian…) | Small |
| Undo and author label for AI and automation changes | Lydie | AI v2, command engine | Medium |
| Confirm destructive AI actions, version before each AI edit | Grape | AI v2 | Medium |
| "This page never reaches the AI" flag | Grape | AI v2, E2EE | Small |
| Local MCP server over the core's public API | Lydie, Fibery, Grape | After the public API | Medium |
| Chart view, embeddable by name | Lydie | Views roadmap | Medium |
| Per-record card template | Fibery | Data sources | Medium |
| Whiteboard cards showing live records | Fibery | Whiteboards | Large |
| Action buttons | Fibery, Lydie | Automations (later) | Medium |
| Sync through the user's WebDAV / Dropbox / Drive folder | Grape | Sync | Large |
| Snap-to-shape with the stylus, handwriting OCR | Grape | Whiteboards / stylus | Large |
| Voice capture, quick-capture shortcut | Grape | Capture, much later | Large |
| 90-day notice before any change of price or limit | Lydie | Product principles (if we ever charge) | None |

### Questions to settle (nothing decided here)

1. **Files or a store?** Lydie shows the appeal of Markdown + `.base` files
   (Obsidian and git compatible). Our encrypted store gives E2EE and speed.
   Could we offer an automatic Markdown *mirror* (export folder kept in
   sync, one way) without giving up the store? This deserves an ADR.
2. **Space-like level** above databases (Fibery) or workspaces (Grape) in our
   glossary?
3. **Built-in AI or bring-your-own?** Lydie ships none, Grape ships both,
   Fibery meters credits. For a free app, bring-your-own plus a local model
   looks the most coherent. To compare with the v2 plan.
4. **Capture** (voice, scan, clipper) is Grape's strong point. Is it in scope
   for an individual-first Atelier, and when?

## Could not verify

- Editor internals of all three (block types, CRDT or not, framework of the
  Fibery and Grape desktop apps), formula syntax in Fibery.
- Lydie: Windows status (pages disagree), self-hosting of the cloud, local
  database engine, real-time implementation.
- Grape: pricing page (yearly prices come from a model-written summary),
  database format, sync protocol and cipher, any licence text.
- Fibery: export scope per plan, API limits, AI terms.
- Real behaviour and quality of any of them: a hands-on test of Lydie (free,
  AGPL, folder mode) and Grape (free plan) is worth an hour.
