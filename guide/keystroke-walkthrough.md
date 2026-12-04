# What happens when you press a key

> [Home](../README.md) › [Guide](README.md)

Example: the cursor is at the end of a bulleted item, and you press **Enter**.

```mermaid
sequenceDiagram
    actor U as You
    participant OS as macOS / Linux
    participant G as GPUI
    participant E as Editor (editor/mod.rs)
    participant W as Workspace (atelier-core)
    participant M as Page (atelier-core)

    U->>OS: press Enter
    OS->>G: key event
    G->>G: "enter" is bound to the Enter action
    G->>E: Editor::enter()
    E->>W: start_undo_step(), then edit_page(…)
    W->>M: page.split(caret)
    M-->>W: new caret (start of the new bullet item)
    W->>W: update the index, mark the page unsaved
    W-->>E: new caret
    E->>E: set_caret(), cx.notify()
    G->>E: render() builds the element tree
    G->>G: layout + paint on the GPU
    G-->>U: new frame on screen
    Note over E,W: a second later, the editor saves<br/>(Workspace::save_changes)
```

Typing a letter takes a different road: it goes through the operating
system's text input system (the IME), which calls
`Editor::replace_text_in_range`. That's what makes accents, emoji and
Japanese input work.

The save that follows, and what happens on a crash, are drawn in
[saving, backups and crashes](../architecture/saving-and-crashes.md); the
whole desktop app in [desktop interface](../architecture/desktop-interface.md).
