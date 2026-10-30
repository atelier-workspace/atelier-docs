# Desktop interface

> [Home](../README.md) › [Architecture](README.md)

- **"Commands" layer**: each action (create a page, convert a block…) is a
  command registered with an id, a label, a shortcut and an icon. Menus, the
  Cmd+K palette and shortcut tooltips are all generated from this single
  registry.
- **Design tokens** from the start (colors, spacing, type, radii, animation
  durations), in light and dark variants. Today: `desktop/src/theme.rs`.
- **Performance budget**, measured continuously:

| Measure | Target |
|---|---|
| Cold start → page displayed | < 300 ms |
| Keystroke → display | < 16 ms (60 fps), ideally 8 ms (120 Hz) |
| Opening a page | < 50 ms |
| Memory at rest (average workspace) | < 150 MB |
| Cmd+K search | < 30 ms |
