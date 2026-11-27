# Phase 1: Local core and block editor

> [Home](../README.md) › [Roadmap](README.md)

| Feature | Steps |
|---|---|
| Data model | Workspace → pages (tree) → blocks. Stable ids. CRDT from day one. |
| Local encryption (E9) | Workspace key derived from the recovery phrase, stored in the keychain. Everything encrypted at rest. |
| Nested pages (E1) | Tree in the sidebar, create, move, delete with a trash. ✅ Moving by drag and drop, copying and duplicating (2026-11-23), sub-pages deleted with their link (2026-11-24). |
| Basic blocks (E3) | Text, headings, lists, to-do, quote, callout, code, divider, toggle. |
| Block functions (E4) | `/` menu, `@` mentions (pages ✅ 2026-11-20; dates ✅ 2026-11-22, [ADR 0014](../adr/0014-dates-and-reminders.md)), drag & drop, "Turn into…". |
| Shortcuts (E6) | Central command registry (shortcut + label), automatic tooltips, command palette. |
| Media (E3) | Images, files, simple embeds. Encrypted storage of attachments. Encrypted image storage ✅ (2026-11-24, page covers, ADR 0017); image blocks and file blocks ✅ (2026-11-27); equations rendered next. |
| **Milestone** | **I can write my daily notes in the app.** |
