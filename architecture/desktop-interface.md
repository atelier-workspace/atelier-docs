# Desktop interface

> [Home](../README.md) › [Architecture](README.md)

How `atelier-desktop` is built, as the code is on 2026-11-30. File names
are in `atelier-desktop/src/`; the full list is in
[code layout](code-layout.md), the words in the [glossary](../glossary.md).
The core it calls is described in [how the core works](core.md).

- **GPUI**, from Zed's repository at a pinned commit
  ([ADR 0006](../adr/0006-gpui-from-zed-repository.md)): one design for
  every OS, drawn by GPUI on the GPU. Native: menu bar, file dialogs,
  alerts, window blur.
- **Fonts**: San Francisco (the system font) on macOS, Inter on Linux;
  Lora for serif blocks, Lilex for code and the Mono font (`fonts.rs`,
  `theme/fonts.rs`, [design](../product/design.fr.md)).
- **Design tokens** (colours, spacing, type, radii, animation durations)
  in the `theme/` module. Colours form a palette computed from the tint
  and the mode, light or dark
  ([ADR 0044](../adr/0044-a-flat-visual-system-with-tints-and-dark-mode.md)).
- Targets: **macOS and Linux** (Wayland and X11). Windows is a "big plus"
  for later.

## The app only draws

Every rule lives in the core. The desktop app turns input into calls to
the core, then draws what the core holds. Nothing it draws is kept apart
from the workspace: the next frame reads it again.

```mermaid
flowchart LR
    IN["Keyboard, mouse, IME"] --> G["GPUI<br/>key bindings → actions"]
    G --> H["Editor handler<br/>(enter, replace_text_in_range,<br/>a click…)"]
    H -->|"start_undo_step +<br/>edit_page(page.split(caret))"| CORE["atelier-core<br/>Workspace, Page"]
    CORE -->|"new caret"| H
    H --> N["cx.notify()"]
    N --> R["Editor::render()<br/>reads the workspace"]
    R --> S["schedule_save()"]
    R --> P["GPUI layout + paint<br/>(only the visible blocks)"]
    P --> OUT["Frame on screen"]
```

## The window

```mermaid
flowchart TB
    MAIN["main.rs<br/>log, startup, fonts, bind_keys"] --> START{"startup.rs<br/>open_from_args()"}
    START -->|"Ready"| ED
    START -->|"ShowPhrase · AskPhrase ·<br/>DatabaseMissing"| KEY["key_screens.rs<br/>(recovery phrase, restore)"]
    KEY --> ED
    START -->|"AlreadyOpen · WrongDatabase · Failed"| MSG["message window"]

    subgraph ED["Editor (editor/mod.rs), one GPUI entity"]
        WS["workspace: Workspace<br/>(owned: the only copy)"]
        NAV["history: NavigationHistory<br/>shown_page"]
        CARET["caret, selection,<br/>block_selection"]
        WBV["whiteboard: optional WhiteboardView"]
        SBM["sidebar_motion"]
        UI["open menus and panels:<br/>block menu, palette, settings,<br/>pickers, notices…"]
    end

    ED --> SIDEBAR["sidebar.rs<br/>tree and top bar"]
    ED --> PAGE["the page: blocks as a virtual list,<br/>tables, galleries, boards"]
    ED --> BOARD["whiteboard_view.rs"]
```

- **One `Editor` for the whole window.** The operating system sends text
  input to one place, so one entity receives it all and routes it to the
  block holding the cursor ([design choices](../guide/design-choices.md)).
- **The page is a virtual list**: GPUI's `list` element builds and lays
  out only the blocks near the screen, so a page of 200,000 blocks opens in
  a third of a second ([performance](performance.md)).
- The editor is split into one module per feature (`block_menu.rs`,
  `omnisearch.rs`, `table.rs`, `whiteboard_view.rs`…); each adds methods
  to the same `Editor`.

## From a key to the disk

```mermaid
sequenceDiagram
    actor U as You
    participant G as GPUI
    participant E as Editor
    participant W as Workspace (core)
    participant P as Page (core)
    participant S as SqlitePageStore

    U->>G: type "a"
    G->>E: replace_text_in_range (IME)
    E->>W: start_undo_step(EditKind::Typing)
    E->>W: edit_page(…)
    W->>P: replace_text, then the Markdown<br/>and inline shortcuts
    P-->>E: new caret
    E->>G: cx.notify()
    G->>E: render()
    E->>E: schedule_save(): revision changed,<br/>timer restarted (1 s)
    G-->>U: the letter on screen (next frame)
    Note over E: 1 s without typing
    E->>W: save_changes()
    W->>S: one transaction (pages, content, search)
```

Saving, quitting and crashes are drawn in detail in
[saving, backups and crashes](saving-and-crashes.md); the same road for
Enter, step by step, is in the guide
([what happens when you press a key](../guide/keystroke-walkthrough.md)).

## The sidebar

The sidebar and the top bar read **only the workspace's index** (titles,
icons, children), never a document's content, and build only the rows
on screen: they stay cheap with thousands of documents
([ADR 0015](../adr/0015-sidebar-hidden-floating-pinned.md)).

```mermaid
stateDiagram-v2
    [*] --> Hidden
    Hidden --> Peek: pointer at the left edge
    Peek --> Hidden: pointer leaves (250 ms)
    Peek --> Pinned: Cmd+S
    Hidden --> Pinned: Cmd+S
    Pinned --> Hidden: Cmd+S
```

`sidebar_motion.rs` holds the state and the springs, without drawing, so
every rule is tested without a window. The tree is changed by dragging
(`sidebar_drag.rs`), the keyboard (`sidebar_keyboard.rs`), and documents
carried between the tree and the open document (`document_drop.rs`,
[ADR 0029](../adr/0029-dragging-documents-to-and-from-the-tree.md)).

## The whiteboard view

A whiteboard is shown instead of the page when the open document is one
(`Editor::whiteboard`). It lies on the app's background, not on the
page's sheet ([ADR 0025](../adr/0025-whiteboard-skeleton.md)).

```mermaid
flowchart LR
    P["a press on the canvas"] --> G["whiteboard_gestures"]
    G -->|"element_at"| WB["Whiteboard (core)"]
    G -->|"while dragging"| PV["preview: a changed copy"]
    G -->|"on release, one undo step"| EW["Workspace::edit_whiteboard"]
    T["whiteboard_tools<br/>the tool in hand"] --> G
    WB --> D["DrawnBoard<br/>order and strokes' triangles,<br/>kept between frames"]
    PV --> D
    D --> DR["whiteboard_elements · documents ·<br/>text · strokes"]
```

Elements hear no press themselves: the canvas asks the core what is under
the pointer, so what is drawn in front is what is taken. While a gesture
runs, the window draws a copy of the board with the change applied; strokes
are shared, so the copy costs little. Escape forgets the copy
([ADR 0067](../adr/0067-elements-on-a-whiteboard.md)).

A text being typed lives in a field and is written on the board when the
field is left: a press elsewhere, Escape, another document, quitting.

Whatever goes over every stroke is kept until the board changes (the
drawing order, the triangles, the board centre): a frame must not cost more
on a big board. `--stress-whiteboard [strokes]` opens a generated one
([performance](performance.md)).

The camera (where the view is, and its zoom) is remembered per board for
the session (`whiteboard_cameras`), not saved.

The board's dots keep about the same spacing on screen at any zoom, so
the screen always holds about the same number of them (a few thousand
quads): `DotSpacing` doubles or halves the page's 18-pixel pitch to stay
between 12 and 24 pixels apart, and the dots in between fade out before
the spacing doubles, so nothing pops. GPUI rounds each edge of a shape
to the device pixels on its own, which made dots at uneven places come
out in mixed sizes; `material::paint_background_dot` gives every dot a
whole number of device pixels and puts its corner on one.

The zoom menu (`whiteboard_zoom.rs`) sits in the board's bottom-right
corner: the zoom alone, opening on hover into a button back to the board
centre, a logarithmic slider (10 % to 400 %, snapping to 100 %) and the
zoom, which a click sets back to 100 %. The board centre comes from the
core (`Whiteboard::centre`: the square of two by two patches of the canvas
holding the most cards) and is marked by a small accent cross. Going back
to it glides there at 100 %; scrolling or pinching stops the glide. Both the board and the page
under it are kept in memory while it is shown (`set_pages_in_view`).

How the view moves
([ADR 0089](../adr/0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md)):
`board_scroll` turns a scroll into a move or a zoom. A scroll by pixels
comes from a trackpad and moves the board (Cmd zooms); a scroll by lines
comes from a mouse's wheel and zooms (Shift and Option move). Space held
while the board has the keyboard, or the middle button, starts a
`BoardGesture::Pan` (`whiteboard_panning.rs`): the camera follows the
pointer, and `board_hand_cursor` sets the open or closed hand over the
whole window. `+`, `-` and `0` are commands of the registry that zoom by
the steps of `theme::WHITEBOARD_ZOOM_STEPS`.

## The command registry

Every action with a shortcut is a line of `commands::COMMANDS`: its GPUI
action, a name, a group, its default shortcuts written for a US keyboard,
and whether the Cmd+K palette lists it
([ADR 0033](../adr/0033-command-registry-and-keyboard-layouts.md)).

```mermaid
flowchart LR
    T["COMMANDS<br/>(commands/mod.rs)"] --> B["bind_keys(cx)"]
    L["KeyboardLayout::current<br/>(GPUI on macOS; French, Belgian,<br/>German tables on Linux)"] --> B
    B -->|"adapt each shortcut"| K["GPUI key bindings"]
    B --> LB["labels: what the user types<br/>(⌘: on AZERTY)"]
    LB --> M["menus"]
    LB --> TT["tooltips (tooltip.rs)"]
    LB --> PAL["Cmd+K 'cmd' filter"]
    LB --> LIST["Keyboard shortcuts list<br/>(shortcuts_screen.rs)"]
    CH["keyboard layout changes"] --> B
```

The labels and the bindings come from the same table, so the app always
shows what the user actually types.

## Performance budget

Measured continuously with the benchmark options of the app; the
measurements and what they changed are in [performance](performance.md).

| Measure | Target |
|---|---|
| Cold start → page displayed | < 300 ms |
| Keystroke → display | < 16 ms (60 fps), ideally 8 ms (120 Hz) |
| Opening a page | < 50 ms |
| Memory at rest (average workspace) | < 150 MB |
| Cmd+K search | < 30 ms |
| Scrolling a page with whiteboard previews (`--stress-previews 12 --scroll-test`, one preview in four of a 20,000-stroke board) | no late frame at 60 Hz; worst frame < 25 ms |
| Memory with 12 such previews | < 250 MB (a preview of an ordinary board adds about 5 MB) |
