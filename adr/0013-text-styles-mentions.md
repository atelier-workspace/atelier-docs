# ADR 0013: Text styles, mentions and backlinks

- **Status**: accepted (2026-11-20)
- **Deciders**: Alexandre, Claude
- **Implementation**: step 1a (bold, italic, underline, strikethrough,
  inline code) done on 2026-11-20. To come, in this order: 1b (Markdown
  shortcuts while typing, web links), 2 (a serif font per block), 3 (page
  mentions and backlinks), 4 (inline equations), 5 (dates and reminders,
  then notifications).

## Context

A block's text was plain text. Daily notes need bold, italic, underline,
strikethrough and inline code (Cmd+B, Cmd+I, Cmd+U, Cmd+Shift+S, Cmd+E, as
in Notion), links, and mentions of pages (`@Page`) with backlinks (which
pages mention this one).

## Options

1. **Plain text with marks**: the text stays a string; beside it, a list of
   marks, each a byte range and a style (the model of ProseMirror, Tiptap
   and Google Docs). The cursor, words, text input (IME), search and
   Markdown keep working on plain text; only the marks follow each edit.
2. **Styled spans**: the text becomes a list of pieces, each with its
   style. Every existing editing rule (Enter, Backspace, merging, pasting)
   would have to handle the borders between pieces: a rewrite.
3. **Markdown inside the text**: what is shown and what is stored differ at
   every offset (the cursor would skip the `**`), and every rule would have
   to parse.

## Decision

Option 1.

- `Block::marks: Vec<TextMark>` (`range`, `style`), page format 5. Marks
  are **normalized**: none empty, two marks of the same style never overlap
  nor touch, sorted; `Page::validate` checks it. The title and code blocks
  have none (`BlockKind::holds_styles`).
- Every edit moves the marks (`block::marks`): typing right after styled
  text continues the style (not after inline code), Enter splits them,
  merging joins them, a Markdown shortcut removing its prefix shifts them,
  turning text into code drops them.
- `Page::toggle_style` (a selection), `toggle_style_on_blocks` (selected
  blocks), `set_style` and `styles_at` (what typed text would take). In the
  editor, a shortcut with only a cursor turns a style on or off for what is
  typed next, until the cursor moves.
- Markdown: `**bold**`, `*italic*` (`_italic_` read too), `~~struck~~`,
  `` `code` ``, both ways; underline has no Markdown and is left out
  outside Atelier (copying inside Atelier keeps it, through the blocks on
  the clipboard). A marker only opens before text and closes after text,
  so `2 * 3 * 4` stays as typed.
- Mentions (step 3) will be a special character in the text (U+FFFC) with
  a mention mark, drawn as the page's current title, so a renamed page
  shows its new name everywhere; backlinks will come from an index of
  mentions kept beside the pages' index.
- Dates (step 5) will be designed with reminders from the start (a date,
  maybe a time, maybe a reminder), even if notifications come later.

## Consequences

- Workspaces made before are refused (ADR 0009).
- Styles are drawn by cutting the text into runs at each mark's start and
  end (`text_runs` in the desktop).
- Inline code uses the same fixed-width font as code blocks; a font of our
  own comes with the visual rework.
