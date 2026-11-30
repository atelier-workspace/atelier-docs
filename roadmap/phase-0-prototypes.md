# Phase 0: Technical prototypes

> [Home](../README.md) › [Roadmap](README.md)

> **Done** (October and November 2026), except the CRDT prototype, which
> moved to [phase 4](phase-4-sync.md): documents are saved whole for now
> ([ADR 0007](../adr/0007-saving-pages.md)). What follows is the summary
> written at the time. Split into repositories `atelier-core`, `atelier-desktop`
> and `atelier-docs` (ADR 0002). First GPUI block editor in `atelier-desktop/`, model
> in `atelier-core/`: basic blocks, `/` menu, Markdown shortcuts,
> "Turn into…", IME, mouse, keyboard navigation. Code and docs in English,
> working rules in `CLAUDE.md`, guide in `guide/`. Storage approach decided
> (ADR 0003). Core split into one module per object (`block/`, `page/`,
> `text`, `caret`, `ids`); new block types Heading 4, Toggle and Callout.
> Model test suite in place: unit, doc, integration and property tests
> (`proptest`), which already found and fixed two bugs.
> Undo / redo done (ADR 0005). Pages, sub-pages and page deletion. Editor
> virtualized (only visible blocks drawn) and measured (`--stress`,
> `--scroll-test`). Motion and whiteboard prototypes. **GPUI validated**
> (2026-10-31, ADR 0006): from Zed's repository, with the Inter font.
> Still to do: multi-block selection, inline formatting, blinking
> cursor, CRDT and storage prototypes, UI tests for the editor.

| Topic | Steps | Success criteria |
|---|---|---|
| UI ✅ | Mini rich-text editor in GPUI. **Done**: GPUI kept (ADR 0006), no GTK4 prototype needed. | Smooth typing, selection, IME (accents, Japanese), copy-paste, < 16 ms per frame |
| CRDT ⏭ | Moved to phase 4. Model a page of blocks in Loro. Benchmark with 10,000 blocks. | Correct merge between 2 devices, loading < 100 ms |
| Storage ✅ | Encrypted SQLite (SQLCipher), one snapshot per document ([ADR 0003](../adr/0003-encrypted-local-database.md), [ADR 0007](../adr/0007-saving-pages.md)); the change log comes with sync. | Nothing readable in plain text on disk |
| Whiteboard ✅ | Small infinite canvas in GPUI: pan, zoom, draggable cards (text, page links), and display of pressure-varying strokes recorded elsewhere (handwriting is drawn on iPad and Android, not on desktop, see [whiteboards](../product/features/whiteboards.fr.md)). GPUI from Zed's repository has pinch events (ADR 0006). **Prototype done (2026-10-31, `cargo run --release --example whiteboard`)**: draw, pan, pinch; smooth with 2,000 strokes, memory to reduce when thousands are on screen. | 5,000 strokes at 60 fps, smooth zoom and pan, smooth card dragging. (GPUI kept: the remaining work is memory with many strokes on screen.) |
| Decision ✅ | Write the ADRs (architecture decisions) in `adr/`. | Stack frozen for phase 1 |
