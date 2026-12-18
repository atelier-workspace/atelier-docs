# ADR 0033: The command registry and keyboard layouts

- **Status**: accepted (2026-11-30)
- **Revised by**: [ADR 0089](0089-moving-around-a-whiteboard-with-a-mouse-and-the-keyboard.md)
  (a symbol typed alone, like `+` on a whiteboard, is bound to its
  character, never adapted).
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0027](0027-searching-content.md) (the omnisearch and
  its filters), [ADR 0030](0030-block-menu-from-the-keyboard.md) (Cmd+/,
  Cmd+: on AZERTY).
- **Implementation**: done on 2026-11-30, in `atelier-desktop` only (the
  core has no rule to add): `src/commands/` (`mod.rs`, `keyboard.rs`,
  `linux_layouts.rs`), `editor/tooltip.rs`, `editor/shortcuts_screen.rs`,
  and the "Commands" filter in `editor/omnisearch.rs` and
  `editor/page_palette.rs`.

## Context

Roadmap, item 7: one list of every action of the app and its shortcuts,
so that every place showing a shortcut (menus, hover tooltips, the block
menu, the Cmd+K palette) shows the same one, **as the user types it on
their own keyboard** (AZERTY, QWERTY, QWERTZ…) and **in their system's
words** (⌘ ⌥ ⌃ ⇧ on macOS, Ctrl Alt Shift on Linux). Targets: macOS and
Linux. Until now, shortcuts were written in `bind_keys`, and menus wrote
their own labels (`Shortcut::Command("C")`), so the two could disagree.

What GPUI (pinned revision) gives:

- **macOS**: the layout's id and name, and the table of "key equivalents"
  macOS uses to adapt menu shortcuts, for about sixty layouts (`/` becomes
  `:` on AZERTY, `[` becomes `ö` on QWERTZ). The app already used it
  (`KeyBinding::load(…, true, …)`).
- **Linux**: only the layout's name ("French"). A key pressed with a
  modifier is reported by the character it types without Shift (`&` for
  the AZERTY key labelled 1), by its name outside ASCII (`eacute`), or by
  the US character at its place for a dead key (`[` for AZERTY's `^`).
  Nothing is adapted: on AZERTY, Ctrl+Alt+1 and Ctrl+/ needed Shift.
- GPUI's own labels (`^` for Control on macOS, `ctrl-` on Linux) don't fit
  the app.

## Options

1. **Keep GPUI's adaptation on macOS, nothing on Linux.** Linux AZERTY
   users keep needing Shift, and the label shows keys they don't press.
2. **Read the layout from `xkbcommon` on Linux** (MIT): GPUI keeps the live
   keymap to itself, and on Wayland the compositor holds it. A new
   dependency for little.
3. **One table of commands; the app adapts each shortcut itself**, with
   GPUI's table on macOS and its own small tables on Linux, then binds the
   adapted keys and keeps their label.

## Decision

Option 3, with no new dependency.

- **The registry** (`commands::COMMANDS`): one line per action, with its
  name (British English), its group, its default shortcuts written for a
  US keyboard (`secondary-alt-1`, per system when they differ), where it
  works (the editor, or the whole app), and whether the Cmd+K palette lists
  it. Its identity is the action's GPUI name (`editor::Copy`), which stays
  the same from one version to the next.
- **Adapting** (`KeyboardLayout::adapt`): a key typed differently on the
  layout is replaced by the key the system reports; the label shows what
  the key's cap shows. **Digits keep their label**: on AZERTY, Cmd+Option+1
  is typed on the `&` key and shown as `⌥⌘1` (Alexandre's choice, easier to
  read). Labels: `⌃⌥⇧⌘K` on macOS (the order of its menus), `Ctrl+Alt+Shift+K`
  on Linux; arrows on both.
- **Linux tables**: French, Belgian (with or without dead keys) and German
  (also Austria), only for the non-letter keys the shortcuts use. They
  follow macOS where they can, so a shortcut sits on the same key on both
  systems. Any other layout keeps the US keys (shortcuts work by typing
  their character, Shift included, and show the US key). Spanish, Italian,
  Swiss and the UK come later, checked on a real keyboard.
- **Binding** runs at launch and again when the layout changes; it also
  keeps the labels and the layout's name for the interface.
- **Where it shows**:
  - menus (page menu, block menu) ask the registry for an action's label;
  - **hover tooltips** on the sidebar's buttons (sidebar, back, forward,
    Settings: name and shortcut; New page, New whiteboard, New database:
    name only) and the Search field's shortcut;
  - **the Cmd+K palette**: "cmd" (or "command", or ">"), then Tab, lists
    the commands (a "Commands" chip), each with its group and shortcut;
    words typed match the starts of the words of a command's name or
    group ("turn head 2"); Enter runs it from the window, as its shortcut
    would; Backspace in the empty field goes back to documents. Commands
    are **only listed under this filter**, never mixed with documents
    (Alexandre's choice). Moving the cursor, deleting a character and text
    styles are not listed: they only make sense from the keyboard or on
    selected text;
  - **the list of shortcuts**: "Keyboard shortcuts" in Settings or in the
    palette opens a window with every shortcut of this system, by group,
    as typed ("For your keyboard: French"); Escape, "Done" or a click
    outside closes it. Read-only for now. While it is open, **the page
    takes no typing and no shortcut** (the editor's key context becomes
    `CoveredEditor`, and it accepts no text); only Escape and the app-wide
    shortcuts (Quit) work. The export window
    ([ADR 0032](0032-never-lose-anything.md)) covers the page the same way
    (Escape closes it too), and the Settings page will
    (`Editor::screen_covers_the_page`).
- **Conflicts** are checked by tests, on every system and every known
  layout (US and AZERTY on macOS; US, French, Belgian, German on Linux):
  no two commands share an adapted shortcut, every adapted shortcut reads
  back the same, no layout types two US keys on one key, and every action
  of the app is in the registry once.

## Consequences

- A new shortcut is one line of the table; menus, tooltips, the palette
  and the list follow.
- Ready for later, not built:
  - **custom shortcuts** and their import and export
    ([settings](../product/features/settings.fr.md)): a file mapping
    action names to keys, read before `bind_keys`; the conflict check
    then runs on the user's keys too;
  - **shortcut suggestions** ([big pluses](../product/features/big-pluses.fr.md)
    no. 10): a mouse action that has a command can ask the registry for its
    label and suggest it;
  - a search field in the list of shortcuts (the palette's "cmd" filter
    covers it for now).
- The Linux tables are written from GPUI's code and the layouts' charts,
  not yet tried on a Linux machine: to check with AZERTY and QWERTZ there.
- Text in the registry (names, groups) is user-facing, kept in one file
  for the coming translations.
