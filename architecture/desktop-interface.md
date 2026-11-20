# Desktop interface

> [Home](../README.md) › [Architecture](README.md)

- **"Commands" layer**: each action (create a page, convert a block…) is a
  command registered with an id, a label, a shortcut and an icon. Menus, the
  Cmd+K palette and shortcut tooltips are all generated from this single
  registry.
- **GPUI**, from Zed's repository at a pinned commit
  ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)): one design for every
  OS, drawn by GPUI, with the **Inter** font shipped in the app. Native: menu
  bar, file dialogs, alerts, notifications, window blur.
- **Design tokens** from the start (colors, spacing, type, radii, animation
  durations), in light and dark variants. Today: `atelier-desktop/src/theme.rs`.
- **Performance budget**, measured continuously:

| Measure | Target |
|---|---|
| Cold start → page displayed | < 300 ms |
| Keystroke → display | < 16 ms (60 fps), ideally 8 ms (120 Hz) |
| Opening a page | < 50 ms |
| Memory at rest (average workspace) | < 150 MB |
| Cmd+K search | < 30 ms |

Measured on 2026-10-30 (Apple M4, release build, `--timings`):

| Case | First frame | Memory at rest |
|---|---|---|
| `--stress`: 2,002 pages, 235,000 blocks (start page small) | 503 ms, of which 248 ms building the workspace | 139 MB |
| `--bench 1000`: one page of 1,000 blocks | 188 ms | 143 MB |
| `--bench 10000` | 798 ms | 563 MB |
| `--bench 50000` | 3.7 s | 2.6 GB |

The number of pages cost little; the size of the **open page** cost a lot
(about 50 KB of memory per block), because the editor laid out every block
of the page on every frame, even off screen.

**After virtualization** (2026-10-31): the editor draws its blocks through
GPUI's `list` element, which builds and lays out only the visible blocks
(blocks within 800 px of the screen are measured, never drawn late).
`--scroll-test` scrolls the page by itself at about 3,600 px/s and prints
the frame intervals.

| Case | First frame | Memory | Fast scroll (600 frames, 60 Hz screen) |
|---|---|---|---|
| `--bench 1000` | 149 ms | 125 MB | 0 late frames |
| `--bench 10000` | 165 ms | 130 MB | 0 late frames |
| `--bench 50000` | 194 ms (was 3.7 s) | 164 MB (was 2.6 GB) | 0 late, worst 18 ms |
| `--bench 200000` | 319 ms | 227 MB | 0 late frames |
| `--stress` (2,002 pages) | 373 ms | 182 MB | 0 late, worst 18 ms |

Undo on a page of 50,000 blocks: 1.3 ms to start a step (a copy of the
page), 0.03 ms per key typed inside a word. Idle CPU: 0%.

**Typing, with saving to disk** (2026-11-17, `--typing-test`: 250 keys at
16 keys per second, the way keys arrive from the keyboard):

| Case | Handling a key | Key to screen | Saves while typing |
|---|---|---|---|
| Welcome workspace, saved to SQLite | 0.03 ms | 26 ms average, 33 ms worst | 0.4 ms each |
| Page of 10,000 blocks | 0.1 ms median, 5 ms worst (undo copy at each new word) | 26 ms average, 36 ms worst | 3 ms each |
| Same welcome workspace, autosave turned off | — | 26 ms average, 33 ms worst | — |

Saving costs nothing visible: key to screen is the same with and without
autosave. "Key to screen" is measured until the start of the frame after
the one that shows the key, so it includes up to two frames of a 60 Hz
screen (16.7 ms each): the key appears about one frame after it is typed.

