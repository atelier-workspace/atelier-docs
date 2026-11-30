# ADR 0017: Page icons and covers

- **Status**: accepted (2026-11-23)
- **Revised by**: [ADR 0022](0022-tidying-up-when-the-app-quits.md) (unused images are removed when the app quits, not when it opens a workspace).
- **Deciders**: Alexandre, Claude
- **Implementation**: the icon picker (2026-11-23) and covers (2026-11-24)
  are done, with repositioning and dropped files. Dropping a web link
  comes later (it needs an HTTP library, a dependency to choose). The
  cover picker and pattern covers (2026-11-26) are done.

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

### Covers (2026-11-24)

- "Add cover" (next to "Add icon", on hover above the title) opens the
  system's file dialog; an image file can also be dropped on the title area
  or on the cover. Over the cover, "Change cover", "Reposition" and
  "Remove". Each change is one undo step. The cover spans the page's whole
  width, 220 px high.
- **Never cropped**: the image keeps its proportions and fills the frame,
  which shows a band of it. "Reposition" lets the user drag it up or down,
  then "Save position" (Escape cancels); `PageCover::vertical_position`
  keeps the choice from 0 (top) to 100 (bottom). To place it, the core reads
  the image's size from its header (`image_size`), without decoding it.
- **HEIC** (iPhone photos): GPUI can't draw them, so on macOS the app turns
  them into JPEG with the system's own `sips` tool before keeping them; no
  new dependency. Other systems refuse them with a notice for now.
- GPUI only receives dropped **files**: a link dragged from a web page
  isn't delivered yet.
- The core checks the file (PNG, JPEG, GIF or WebP, read from its first
  bytes; at most 20 MB) and keeps it **as given**, in the `assets` table of
  the encrypted database. No resizing, so no image library in the core.
- Later, a menu with tabs will choose where the image comes from (a file,
  a link, a gallery) and say which format and size suit a cover best (done on 2026-11-26 for
  patterns and files, see below).
- An image never changes once added; undo only changes which image a page
  points to, so undo steps hold an id, never the image.
- **Memory** (2026-11-24): the workspace keeps only images not saved yet;
  saved ones are read from the database when asked for. The editor keeps
  decoded only the open page's cover (and its tiny blurred copy).
- **Cleanup** (2026-11-24): the page index holds each page's cover image
  (database layout 6, so workspaces are recreated once), and
  `Workspace::remove_unused_images` deletes the images no page uses, in the
  tree or the trash. The app calls it when opening a workspace, before
  anything can be undone. (Since ADR 0022, this happens when the app quits
  instead, with `Workspace::close`, and the space goes back to the disk.)

### The cover picker and pattern covers (2026-11-26)

Alexandre wants a cover that is a plain pattern, a dot grid or graph
paper, sharp whatever the window's size, and a menu with tabs instead of
the file dialog.

**How to draw a pattern**

1. **Generate an image** (PNG) and keep it as an asset: blurred on a Retina
   display or when the window grows, and an image to store per page.
2. **An SVG file** drawn by GPUI's `svg()`: GPUI turns it into pixels at one
   size, in one color, and repeating it as tiles is awkward.
3. **Paint it at each frame** with GPUI's rectangles (`canvas` and
   `paint_quad`), like the app's dotted background.

**Decision**: option 3. The pattern is drawn at the screen's resolution, on
whole pixels (a 1-pixel line is never spread over two), with the theme's
colors. Its pitch is fixed in pixels (18): a wider window shows more of it,
never a stretched one. About a thousand rectangles for a wide cover, which
costs the GPU nothing.

- **`PageCover` becomes an enum**: `Image { image, vertical_position }` or
  `Pattern(CoverPattern)`, with `CoverPattern::DotGrid` and `GraphPaper`. A
  pattern is saved **by its name**, like a symbol icon: a page stays tiny
  and each app draws it its own way. New patterns are new variants, last.
- **Page format 8**: older workspaces are refused (ADR 0009). The database
  layout doesn't change: `pages.cover` holds the image's id, empty for a
  pattern, so an image replaced by a pattern is removed at the next
  cleanup.
- **The cover picker** (`cover_picker.rs`), one for the whole app
  (`Editor::open_cover_picker`), opens from "Add cover" and "Change cover".
  Tabs: **Pattern** (a card per pattern, with a preview drawn by the same
  code and a check mark on the page's pattern), **Local** (a dashed area:
  drop an image, or click for the file dialog) and **Link** (shown, says it
  comes later). It opens on Local when the page has an image, on Pattern
  otherwise. Choosing a pattern is one undo step and closes it; Escape or a
  click outside closes it. Dropping a file on the title or the cover still
  works without it.
- "Reposition" is offered for images only; the frosted floating sidebar has
  no blurred copy to show for a pattern.

## Consequences

- Workspaces from earlier versions are refused and must be recreated, once
  (again with page format 8, for pattern covers).
- Symbol names are part of the saved format: a file is never renamed.
- Symbols are one color (the muted text), and follow the theme.
- A large photo makes the database larger by its full size.
- The frosted floating sidebar doesn't show covers through it yet (ADR
  0015 notes it would need a blurred copy of the image).

## Update 2026-11-27: images inside a page

- `BlockKind::Image { image }`, added last (pages keep their format
  version), shows an image of the workspace's assets inside a page. It
  holds no text; it is placed like a page block (an empty paragraph is
  replaced, otherwise it goes below).
- The index of each page lists the images its blocks show
  (`DocumentInfo::images`, a new `pages.images` column), so
  `Workspace::remove_unused_images` keeps them without loading any page.
  The database layout goes to version 7: a version 6 workspace is refused
  (ADR 0009) and must be created again.
- In the desktop app: `/image` (a file dialog) and image files dropped on
  a block (they go below it; the title's area keeps making covers). An
  image is drawn at its own width, at most the text's, never cropped.
  Images are decoded when their block is drawn, and the editor keeps at
  most 24 decoded, forgetting the ones drawn longest ago.

## Update 2026-11-27: files inside a page

- `BlockKind::File { file, size }`, added last, attaches a file of any
  kind, kept encrypted in the workspace (`Workspace::add_file`, at most 50
  MB: the workspace grows by that much). A link to a local file was
  rejected: it breaks when the file moves, and on another device once
  sync comes. The block's text is the file's name, shown and never edited
  (`BlockKind::holds_file_name`).
- The index lists the assets of a page's blocks, images and files
  (`DocumentInfo::block_assets`, column `pages.block_assets`): the
  database layout goes to version 8.
- In the desktop app, "Open" writes a decrypted copy in a folder of the
  system's temporary folder, emptied when the app starts, and opens it
  with the system's app; "Save a copy…" writes it where the user says.
  Files dropped on a block become image blocks or file blocks.

