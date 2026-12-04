# Open questions

> [Home](../README.md) › [Architecture](README.md)

- [ ] Does GPUI handle IME, accessibility and spellcheck correctly on Linux
      and macOS? (criterion #1 of phase 0)
- [ ] Loro: performance of rich text and of moving blocks between pages.
- [x] Index encrypted at rest vs. rebuilt in memory → FTS5 inside the
      encrypted database ([ADR 0027](../adr/0027-searching-content.md)).
- [ ] Sync granularity: per operation, or batched every N seconds?
- [ ] Sync between devices on different versions of Atelier: a read-only
      view, a fallback preview that never changes shape, changes kept
      until the older device is updated? Ideas in
      [ADR 0039](../adr/0039-several-versions-of-atelier-and-one-workspace.md).
- [x] Markdown export format for databases → the first view as a Markdown
      table, plus a CSV file of every row; row values in front matter ([ADR 0032](../adr/0032-never-lose-anything.md)).
- [ ] Sharing pages between people (beyond read-only): out of scope for now.
