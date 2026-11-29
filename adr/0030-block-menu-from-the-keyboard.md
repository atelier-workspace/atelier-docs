# ADR 0030: The block menu from the keyboard

- **Status**: accepted (2026-11-29)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0010](0010-block-selection.md) (selecting whole
  blocks), [ADR 0012](0012-block-menu-clipboard-code.md) (the block menu),
  [ADR 0028](0028-collapse-to-page.md) (the cards' menu on a whiteboard).
- **Implementation**: done on 2026-11-29, in `atelier-desktop` only (the
  core already had every rule): the `OpenBlockMenu` action in
  `editor/mod.rs` (`bind_keys`), `editor/block_menu.rs`
  (`toggle_block_menu_from_keyboard`, `TextPlace`) and
  `editor/whiteboard_view.rs` (`toggle_card_menu_from_keyboard`).

## Context

An essential of the v0 (roadmap, item 12): while typing in a block, one
shortcut selects the block and opens its menu, the one a click on the ⋮⋮
handle or a right-click opens. Alexandre types on a French AZERTY Mac
keyboard and wants **Cmd+:** there.

The app's shortcuts are written for a US (QWERTY) keyboard and adapted to
the user's layout the way macOS adapts menu shortcuts: GPUI looks the key
up in the table of "key equivalents" macOS uses for each layout (the
`true` given to `KeyBinding::load` in `bind_keys`). That is how Cmd+[
(back) becomes Cmd+^ on AZERTY.

## Options

1. **Write `cmd-:`.** On QWERTY, ":" is Shift+; so the shortcut would be
   Cmd+Shift+;, and the table of the French layout turns ":" into "°":
   AZERTY would get Cmd+°. Wrong on both.
2. **A physical key** (the key right of ";" on QWERTY, as the roadmap first
   suggested): no other shortcut of the app works that way, and the label
   would differ from what the key shows.
3. **Write `cmd-/`.** In the French table, "/" becomes ":": AZERTY gets
   Cmd+: (the ":" key, no Shift), QWERTY gets Cmd+/, the usual shortcut of
   this menu in block editors, and Windows and Linux get Ctrl+/. Neither
   the app nor macOS uses it already.

## Decision

Option 3: `OpenBlockMenu` is bound to Cmd+/ (Ctrl+/ outside macOS), adapted
to the layout like every other shortcut.

What it does:

- **While typing**: selects the cursor's block (as Escape does), remembers
  where the cursor was and which text was selected, and opens the block
  menu. Nothing happens in the title, which can't be selected, nor while a
  field or the sidebar's tree has the keyboard.
- **With blocks already selected**: opens the menu for all of them.
- **Where**: as from the first selected block's handle (left of the block,
  under it without room), worked out at each frame from the page's layout.
- **The keyboard drives it** as before: Up/Down, Right/Left for the
  sub-menus, Enter, typing fills "Search actions".
- **Escape** closes a sub-menu first, then the menu. Opened while typing,
  closing it (Escape, or Cmd+/ again) puts the cursor and the selected text
  back: typing goes on. Opened on blocks already selected, they stay
  selected, as with the mouse.
- **After an action**: "Turn into", "Font" and "Copy" leave the block in
  place, so a menu opened while typing puts the cursor back afterwards.
  "Delete", "Duplicate", "Paste" and "Collapse to page" behave as from the
  mouse.
- **On a whiteboard** with selected cards: Cmd+/ opens the cards' menu
  under the last selected card, its line ("Collapse to page") highlighted;
  Enter picks it, Escape closes the menu and keeps the selection. Opened
  with a right-click, the line is highlighted by Up or Down first. Without
  a selected card, nothing happens.

No other place shows the shortcut for now: the app shows shortcuts only
beside menu lines, and no line opens this menu. The command registry
(roadmap, item 7) will show it in tooltips and the Cmd+K palette, labelled
from the binding itself so that AZERTY reads Cmd+:.

## Consequences

- The block menu's state remembers where to put the cursor back
  (`BlockMenu::return_to`); a cursor that no longer fits the page is not
  put back.
- The cards' menu has a highlighted line, and Up, Down and Enter reach a
  whiteboard when that menu is open.
- GPUI's test platform has no layout table, so UI tests press Cmd+/; the
  AZERTY key is checked by hand in the app.
