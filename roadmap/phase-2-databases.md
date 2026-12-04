# Phase 2: Databases

> [Home](../README.md) › [Roadmap](README.md)

Decided in [ADR 0008](../adr/0008-databases.md) (2026-11-17), revised by
[ADR 0023](../adr/0023-data-sources-and-view-blocks.md) (data sources and
view blocks). **Done** on 2026-11-29, except conditional colours.

| Feature | Steps |
|---|---|
| Model | A database is a workspace document; each row is a page whose parent is the database. |
| Properties | Title, text, number (with display formats), select, multi-select, status, checkbox, URL, email, phone, created time, last edited time. Later: date, files, then relations, rollups and formulas. |
| Views | Table → gallery → board. Each view has its own visible properties, sorts and filters. List, calendar and timeline later. |
| Database in a page | After full-page databases: a block showing a view of a database (inline or linked). |
| Performance | Row values loaded with the database, row contents on demand; only visible rows are drawn: 10,000 smooth rows. |
| **Milestone** | **I replace my simple Notion databases.** |

## Steps

| # | Where | What | Who |
|---|---|---|---|
| D1 | core | Ids (`PropertyId`, `SelectOptionId`) and `PropertyValue` | ✅ Started by Alexandre, finished by Claude (2026-11-19) |
| D2 | core | Properties and their settings, the database document, adding rows, setting values, `validate` | ✅ Claude (2026-11-19) |
| D3 | core | Views: visible properties, sorts, filters; the pure "which rows, in which order" function | ✅ Claude: views with hidden properties (2026-11-26), column widths, sorts and filters (2026-11-27) |
| D4 | core | Storage (`row_values` table, last edited time, migration) and undo | Claude |
| D5 | desktop | Full-page database, table view, editable cells, add rows and properties, open a row | Claude |
| D6 | desktop | Sort and filter from the interface | ✅ Claude: sorts and filters (2026-11-27) |
| D7 | desktop | Gallery view, then board view | ✅ Claude: gallery and board, cards dragged between columns (2026-11-27); cover images on cards later |
| D8 | core + desktop | Database views inside a page | ✅ Claude: databases inside a page (2026-11-27); view blocks showing any data source with their own views (2026-11-29, [ADR 0023](../adr/0023-data-sources-and-view-blocks.md)) |
