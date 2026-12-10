# ADR 0013: Text styles, mentions and backlinks

- **Status**: accepted (2026-11-20)
- **Revised by**: [ADR 0019](0019-rendering-equations.md) (equations drawn as formulas, no longer as their source).
- **Revised by**: [ADR 0057](0057-importing-a-folder-of-markdown-notes.md)
  (a click opens a link; mentions show their page's icon).
- **Deciders**: Alexandre, Claude
- **Implementation**: step 1a (bold, italic, underline, strikethrough,
  inline code), step 1b (Markdown shortcuts while typing, web links),
  step 2 (a serif font per block), step 3 (page mentions and backlinks)
  and step 4 (inline equations, drawn as their source) done on
  2026-11-20. To come: rendering equations (a dependency to choose).
  Step 5 (dates and reminders, then notifications) has its own
  [ADR 0014](0014-dates-and-reminders.md).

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
- Step 1b: typing a closing marker (`**bold**`, `*italic*`, `_italic_`,
  `~~struck~~`, `` `code` ``) removes both markers and styles the text
  between (`Page::apply_inline_shortcut`), with the Markdown rules (no
  space just inside the markers, except in code; `_` not inside a word).
  Web links are a `Link { url }` style, added last: Cmd+K opens a field
  for the address (`https://` added to a bare `example.org`; empty removes
  the link), pasting an address over selected text links it, Cmd+click
  opens it, and only `http`, `https` and `mailto` addresses ever open
  (`is_openable_address`). In Markdown, `[text](address)`. Styles that
  cross without nesting are written nested but may not be read back
  exactly from Markdown (Atelier's own clipboard keeps them).
- Step 2: `Block::font` (`BlockFont::Sans` or `Serif`), page format 6,
  chosen from the block menu's "Font" page for the block or the selection.
  Enter continues the font; a merge keeps the font of the block merged
  into; code is always drawn in a fixed-width font. The serif font is
  Source Serif 4 (Adobe, OFL 1.1), shipped in
  `atelier-desktop/assets/fonts/source-serif-4/`, a placeholder until the
  visual rework chooses for good. Markdown has no fonts.
- Step 3, mentions: a mention is one `INLINE_OBJECT_CHARACTER` (U+FFFC, the
  Unicode "object replacement character") in the text with a
  `Mention { page }` mark on exactly that character, added last to
  `TextStyle`. Only `Page::insert_mention` (the `@` menu) creates one:
  typed or pasted U+FFFC is removed, and `Page::validate` refuses the
  character without its mark or a mark on anything else. The cursor,
  Backspace, Enter and merges treat it as one character, so a mention is
  never cut; two mentions side by side are never joined. Text becoming
  code or merged into the title loses its mentions (`Block::clear_styles`),
  since the page's title can't be known there.
- The editor draws a mention as `@` and the page's current title, so a
  renamed page shows its new name everywhere. While the page is in the
  trash, its mentions read "@Deleted page" (restoring it brings the name
  back). Deleting a page for good removes its mentions from every page
  that has some, in the trash too (`Page::remove_mentions_of`, from
  `Workspace::delete_page`), inside the deletion's undo step: undo brings
  both back. `Workspace::validate` refuses a mention of a page that isn't
  in the index. The drawn text is longer than the stored one: the
  editor maps offsets between the two (`DisplayedText`), and a point inside
  a label goes to the nearer end of the mention. Typing `@` at the start of
  a word opens a menu of pages (`Workspace::documents_matching`: titles
  starting with the query first, no pages in the trash); a click on a
  mention opens its page. Copied text writes a mention as `@Title`
  (`blocks_to_markdown_with_titles`); Atelier's own clipboard keeps it.
- Backlinks: the index entry of each page (`DocumentInfo::mentions`, saved
  in the `pages.mentions` column, SQLite layout 4) lists the pages it
  mentions, kept up to date by `edit_page`. `Workspace::backlinks` scans
  the index, so the backlinks can never drift out of sync with the pages,
  and works without loading any page. Pages in the trash and the page
  itself are left out. The editor lists them under the last block.
- Step 4, equations: mentions and equations are both **inline objects**
  (`TextStyle::is_inline_object`): one `INLINE_OBJECT_CHARACTER` (renamed
  from `MENTION_CHARACTER`) with a mark saying what it is, here
  `Equation { latex }`, added last to `TextStyle` (pages saved before read
  the same, so the page format stays 6). Rejected: equations as a style
  over their source text, like inline code. It was simpler today, but
  once equations are drawn as formulas, the drawn text no longer matches
  the stored one, which objects already handle. The source is one line,
  never blank (`validate` checks it).
  - Cmd+Shift+E on selected text turns it into an equation
    (`Page::turn_into_equation`); with only a cursor, the editor opens a
    field for a new one (`insert_equation`). A click on an equation opens
    the field on its source (`equation_at`, `set_equation`; an empty
    source removes it). Typing `$$x^2$$` makes one, as in Notion
    (`apply_equation_shortcut`).
  - Text that loses its styles (turned into code, merged into the title)
    keeps an equation as its source (`Block::clear_styles`).
  - Markdown: `$x^2$`, both ways. Equations are read before the other
    markers, so `x_1` in a source isn't italic; as in Pandoc, the opening
    `$` is followed by a non-space and the closing one preceded by a
    non-space and not followed by a digit (`costs $5 and $6` stays text);
    `\$` and code spans stay text.
  - Until a renderer is chosen, the editor draws the source in the
    fixed-width font, in the accent color.
- Dates (step 5) will be designed with reminders from the start (a date,
  maybe a time, maybe a reminder), even if notifications come later.

## Consequences

- Workspaces made before are refused (ADR 0009), again with step 3 (SQLite
  layout 4).
- Finding the backlinks reads the whole index: fine for thousands of
  pages; a reverse index can come later if a benchmark asks for it.
- Styles are drawn by cutting the text into runs at each mark's start and
  end (`text_runs` in the desktop).
- Inline code uses the same fixed-width font as code blocks; a font of our
  own comes with the visual rework.
