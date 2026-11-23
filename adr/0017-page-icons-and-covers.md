# ADR 0017: Page icons and covers

- **Status**: accepted (2026-11-23)
- **Deciders**: Alexandre, Claude
- **Implementation**: the icon picker is done. The saved shape of covers and
  their table are in place; the cover feature itself comes next.

## Context

A page could only hold an emoji, and only in code: no screen changed it.
Alexandre wants an emoji or a custom icon, ideally the set of Zen Browser's
folders, and a cover image. Both change what a page saves, and there are no
migrations before the first release
([ADR 0009](0009-no-migrations-before-first-release.md)).

## Options

**Where the symbols come from**

1. **Copy Zen's folder**: its files carry Zen's MPL notice, and the same
   repository holds Nucleo icons, which are paid and can't be redistributed.
2. **Ionicons directly**: Zen's `CREDITS.md` names it as the source of its
   picker's icons, under the MIT license.
3. **Lucide**, already used by the interface: a good set, but not the look
   Alexandre pointed to.

**How a page saves its icon**

1. **A text with a convention** (`symbol:airplane` in `icon`): no type says
   what it is, and every reader must parse it.
2. **An enum**, `PageIcon::Emoji` or `PageIcon::Symbol(name)`.

## Decision

- **Ionicons v8.1.1**, option 2: 81 filled symbols in
  `assets/page-icons/`, with their license. Names missing from Ionicons were
  replaced by its closest icon (`flash` for Zen's `lightning`, `gift` for
  `present`), and brand logos were left out.
- **`PageIcon`**: a symbol is saved by its **stable name**, and each app
  draws that name. A name this version doesn't know shows the default icon.
- **The `emojis` crate** in the desktop app ((MIT OR Apache-2.0) AND
  Unicode-3.0) gives the list, names and shortcodes for the search. Emoji
  newer than Unicode 15 are left out, since some systems draw them as boxes.
- **The search is forgiving** (`icon_search.rs`): keywords in English and
  French from [Emojibase](https://emojibase.dev) (MIT, built on Unicode CLDR)
  and Ionicons' tags, plus a few of our own, shipped as data files generated
  by `scripts/generate_icon_keywords.py`, so no new Rust dependency. Case,
  accents and separators are ignored; a word is found from its start or
  inside; typing mistakes are tolerated (`pinguin`, `pengiun`); several words
  are alternatives, and icons matching the most come first.
- **Categories**: the full emoji list is cut by titled bars; search results
  are ordered by relevance instead.
- **The picker** has two tabs (Emoji, Icons), a search, Up/Down/Enter/Escape
  and "Remove". There is **one picker for the whole app**: every place calls
  `Editor::open_icon_picker(page, position)`: the page's icon, "Add icon"
  above a title, the "…" menu in the sidebar, and the right-click menu of a
  sub-page in a page. A change is one undo step.
- **One format change for icons and covers**: page format 7 (`icon` as
  `PageIcon`, `cover` added), database layout 5 (`pages.icon` says its kind,
  table `assets`). `PageCover` holds an `AssetId` and a vertical position
  from 0 to 100. Images live in `assets`, outside pages, so a page stays
  small to load, and inside the encrypted database.

## Consequences

- Workspaces from earlier versions are refused and must be recreated, once.
- Symbol names are part of the saved format: a file is never renamed.
- Symbols are one color (the muted text), and follow the theme.
