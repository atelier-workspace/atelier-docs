# Research

> [Home](../README.md)

Studies of other projects, libraries and techniques, written before we
decide something. Each study says what we looked at, what we learned, and
what we could reuse. Decisions themselves go in [ADRs](../adr/README.md).

- [Landscape](landscape.md) (mid-2026): how Atelier compares with existing
  apps.
- [Technologies to explore](technologies.md): candidate libraries for each
  part of the app.
- [FigCraft and VectorCraft](figcraft-vectorcraft.md) (2026-10-30): native
  Rust design and illustration apps; vector rendering, stylus pressure,
  performance.
- [Is GPUI right for Atelier's interface?](gpui-evaluation.md) (2026-10-31):
  text quality, whiteboard, stability, native look, transforms, VoiceOver,
  measured with GPUI from Zed's repository.
- [Fibery, Lydie and Grape](fibery-lydie-grape.md) (2026-12-14): three apps
  close to Atelier; what to learn and reuse.
- [Lydie, in depth](lydie-deep-dive.md) (2026-12-14): its developer docs
  and source; operations contract, folder format, undo for agents, CI.
- iPad spikes (2026-12-18/19, throwaway, behind [ADR 0093](../adr/0093-the-ipad-app.md)):
  [Swift over the core](ipad-spikes/swift-over-the-core.md) (UniFFI, the core's
  thread, the cost of calls), [PencilKit and strokes format 2](ipad-spikes/pencilkit-and-strokes-format-2.md)
  (a bit-for-bit round trip), [handwriting in a page](ipad-spikes/handwriting-in-a-page.md),
  [PencilKit over the whiteboard's elements](ipad-spikes/pencilkit-over-elements.md)
  (60 fps, coordinates, selection, undo, measured on an iPad Air M1).
- [Importing from Obsidian](import-obsidian.fr.md) (2026-12-10, in French):
  what a vault holds and how to read it.
- [Importing from Anytype](import-anytype.fr.md) (2026-12-10, in French):
  export formats and what each one keeps.
- [Importing from AppFlowy](import-appflowy.fr.md) (2026-12-10, in French):
  the workspace backup against the Markdown and CSV exports.
