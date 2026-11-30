# Phase 3: Complete MVP

> [Home](../README.md) › [Roadmap](README.md)

| Feature | Steps |
|---|---|
| Omni search (E7) | Local, incremental index, Cmd+K palette (pages, content, commands). ✅ Pages, databases, whiteboards and content done on 2026-11-29, with SQLite FTS5 instead of Tantivy ([ADR 0027](../adr/0027-searching-content.md)); commands ✅ on 2026-11-30: "cmd" then Tab lists them, with their shortcuts ([ADR 0033](../adr/0033-command-registry-and-keyboard-layouts.md)). |
| Backlinks (E10) | Link index, "Mentioned in" panel. ✅ Done early, with page mentions (2026-11-20, ADR 0013): a list under the last block. |
| Reminders (E5) | Date mentions (✅ 2026-11-22), reminders, system notifications, "Upcoming" view ([ADR 0014](../adr/0014-dates-and-reminders.md)). ⏸ Paused on 2026-11-30, with a proposal ([where we are](status.md#the-paused-project-reminders-and-tasks)). |
| Export (E8) | Markdown (with databases as CSV) and static HTML. ✅ Done on 2026-11-29, with automatic backups ([ADR 0032](../adr/0032-never-lose-anything.md)). |
| Dark mode (B4) | Design tokens (colours, spacing, type) from phase 1. ⏭ The dark theme moved to the "big pluses" on 2026-11-29. |
| Favourites | Favourite documents in the sidebar, kept in the core. To do (their row is hidden until then). |
| Shipping | A signed macOS app, a checked Linux build, a changelog, the saved formats settled. 🚧 A test release exists (`v0.0.1-alpha`). |
| **Milestone** | **Alpha I use every day. All "Essentials" are there.** |
