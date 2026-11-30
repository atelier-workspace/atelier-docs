# ADR 0012: Block menu, copying blocks, Markdown and code blocks

- **Status**: accepted (2026-11-20)
- **Extended by**: [ADR 0028](0028-collapse-to-page.md) ("Collapse to page" in the block menu), [ADR 0030](0030-block-menu-from-the-keyboard.md) (the block menu from the keyboard).
- **Deciders**: Alexandre, Claude
- **Implementation**: done on 2026-11-20. Core: `markdown.rs`,
  `clipboard.rs`, `Page::paste_blocks` (`page/groups.rs`), the code block
  rules (`block/kind.rs`, `page/editing.rs`). Desktop: `editor/block_menu.rs`,
  copy and paste in `editor/block_selection.rs` and `editor/mod.rs`.

## Context

The block functions of phase 1 lacked a menu on a block, copying and pasting
real blocks (and Markdown from other apps), and a code block. `@` mentions
are left for later: they need formatted text inside blocks, like bold and
links, which deserves its own decision.

## Decision

### Block menu

A click on the ⋮⋮ handle (a press and release without moving more than a
few pixels; a longer move is a drag) or a right-click on a block selects it
(or keeps the selection it belongs to) and opens a menu: "Turn into" (a
second page with every type that holds text), "Duplicate", "Copy",
"Delete". Up/Down, Enter, Right/Left (in and out of "Turn into") and
Escape drive it. What the menu holds is kept apart from how it is drawn,
for the visual rework. Cmd+/ (Cmd+: on AZERTY) opens it without the mouse
([ADR 0030](0030-block-menu-from-the-keyboard.md)).

### Copying and pasting blocks

- **Copy** puts two things on the clipboard: the blocks as **Markdown**
  (what other apps paste), and, as the entry's metadata, the **blocks
  themselves** (`atelier-blocks/1:` then postcard in hexadecimal). Pasting
  in Atelier gives them back exactly; an unknown version is ignored (the
  Markdown is pasted), since a clipboard never outlives the app.
- **Paste**: copied blocks, or text of several lines read as Markdown (one
  block per non-empty line, as Notion does), go where Enter would put a new
  block after the cursor's block; an empty paragraph there is replaced. One
  line of text still goes inside the cursor's block; in a code block, text
  keeps its lines. Pasted blocks get new ids; titles and page blocks are
  left out.
- **Markdown**: two spaces per level; `#`…`####`, `-`, `1.`, `- [ ]`,
  `- [x]`, `>`, `---`, fences for code. Markdown has no toggle nor
  callout: they are written as a list item and a quote (copying inside
  Atelier loses nothing).

### Code block

- `BlockKind::Code`, added **last** (saved pages keep their bytes, no new
  format version); ```` ``` ```` at the start of a paragraph, or `/code`.
- The only type whose text holds line breaks (`\n`; never `\r`):
  `Page::validate` checks it. Enter adds a line; Enter on an empty last line
  leaves the block; Tab types four spaces; it has no children.
- Leaving code: "Turn into" another type puts each line in its own block;
  merged into a one-line block, its lines are joined by spaces; Backspace
  at its start only turns an empty code block into text.
- Fixed-width font (the system's for now), no syntax highlighting yet.

## Consequences

- The property tests found two cursor bugs while writing this (the cursor
  hidden in a pasted closed toggle, and on a pasted divider), fixed with
  named tests; and that Enter in code adds a character, which the "Enter
  never loses text" property now leaves aside.
- A code block's language, syntax highlighting and a monospace font of our
  own come later, with the visual rework.
