# ADR 0080: Images shown from a web address

- **Status**: accepted (2026-12-17). Alexandre chose to keep the address and
  a light copy instead of downloading every image. Built on 2026-12-17.
- **Deciders**: Alexandre, Claude
- **Revised on 2026-12-22**: "Turn into" offers URL on linked images only,
  and `/url` is gone: a pasted address already becomes a link in the text.
- **Builds on**: [ADR 0022](0022-tidying-up-when-the-app-quits.md)
  (unused assets are tidied up), [ADR 0038](0038-updating-the-app.md) (the
  app's only HTTP client), [ADR 0024](0024-importing-from-notion.md) (the
  core has no network).
- **Implementation**:
  - on `feat/blocks-and-page-menu`. `atelier-core`: `block/kind.rs`,
    `page/linked_images.rs`, `storage/migrations/layout_18.rs`, the
    exports;
  - `atelier-desktop`: `network/mod.rs` (`fetch_image`),
    `editor/linked_images.rs` (adding, loading, the light copy, drawing,
    the keep-full-size lines, the Settings rows), `preferences.rs`.

## Context

A page can show an image only from a file of the computer: it is copied,
encrypted, into the workspace. People also want to show an image from a
web address. Downloading every one would grow the workspace, its backups
(up to 17 copies of it, ADR 0032) and one day the sync: 200 photos of a few
megabytes make a gigabyte.

## Options considered

- **A. Download a copy** (an ordinary image block). Simple, works offline,
  no format change. But the workspace grows by the full size of each image.
- **B. Keep only the address.** Light, but empty offline, slow, and every
  opening of a page tells the image's server who is looking.
- **C. Keep the address and a light copy** (chosen).

## Decisions

### A linked image is a block of its own
`BlockKind::LinkedImage { preview, full }`, added last. The address
(HTTPS, at most 2,048 bytes) is the block's **text**, like a file's name
(`BlockKind::holds_address`): the kind stays `Copy`, and no new field is
added to `Block`. `preview` is the light copy, `full` the full-size copy
the user asked to keep. Both are ordinary assets, encrypted in the
workspace, counted by the tidying of ADR 0022 as the block's assets.

### What is shown
The light copy first, at once; the image from the web replaces it when it
arrives (a page asks for each address once per session: the last 12
pictures fetched stay in memory). Offline or at a dead address, the light copy stays; with no copy
yet, a frame says it can't be loaded, with "Retry". With a `full` copy the
block shows it and never goes to the web. The light copy is made the first
time the image loads: at most 1,600 px on its longer side, a JPEG at quality
80 (a PNG when the picture has transparency), made with the `image` crate we
already use (no new dependency). **It is never heavier than the original**:
when re-encoding would not make the file smaller, the original is the light
copy, and nothing is said.

### Which addresses are accepted
`check_image_address`, in the core, so every app applies one rule: `https://`
only; no spaces or control characters; no name and password in the address;
no `localhost`, private network (`10.x`, `172.16–31.x`, `192.168.x`,
link-local, shared address space), names without a dot or ending in
`.local`, `.internal`…, no numeric IPv6. The core only reads the text of the
address: the app checks again the real network address where it connects,
after redirects (step 2). Only the user adds a linked image: no importer
creates one, so a page that comes from outside never makes the app go to
the web by itself.

### Adding one
- **`/image from link`** opens a small field under the block to paste the
  address (`https://` is added to a bare `example.org/a.png`).
- **Pasting** the address of an image (`.png`, `.jpg`, `.jpeg`, `.gif`,
  `.webp`, before any `?` or `#`) with the cursor in an **empty paragraph**
  shows the image at once (`image_address_in_text`, in the core). Over
  selected text the address is still a link, and in other text it is text:
  pasting must never surprise.
- **Whiteboards stay as they are**: an image on a board is always a copy
  (ADR 0067), whether it comes from a file or from an address, which Cmd+V
  and the board's image tool already download once. They now fetch through
  `fetch_image`, with its checks. A linked image on a board would change
  the whiteboard's saved format for a gain that boards don't need: they are
  few and hand-made.
- **Covers**: the cover picker's "Link" tab is still "later" (see below).

### Privacy and the web
- Showing the image from the web tells its server, at each opening, the
  address of the computer and the time. This is the default Alexandre
  chose. Two choices of **this device** (the preferences file, not the
  workspace, so no saved format changes): "Load from the web" (on by
  default; off, no request is ever made) and "Keep full-size copies" (off by
  default; on, every image keeps its original as it loads). They are in
  Settings, section "Linked images".
- **"Keep full-size copy" / "Use light copy only"** are lines of the block
  menu on a single linked image. Keeping fetches the original again, then
  the block never goes to the web; letting it go forgets it (the tidying of
  ADR 0022 frees it when the app quits).
- **`NetworkClient::fetch_image`** is the only way an image is fetched. It
  follows redirections by hand (5 at most) and, at each step, applies the
  core's address rule and refuses a server whose network addresses are not
  all public (loopback, private, link-local, shared, IPv6 unique-local,
  IPv4 hidden in IPv6). **One gap remains**: a name that answers with a
  public address to this check and a private one a moment later when the
  connection is made (DNS rebinding). Closing it needs a resolver of our
  own inside the HTTP client; it is noted in "To watch".

### Exports
An export holds what the page shows: the full-size copy, else the light
one, else the address itself.

### Files stay copies
A light copy means nothing for a PDF or an archive. **Not built**: a
"From link" for `/file` that downloads a copy (50 MB at most), like a file
chosen on the computer. The images came first; the files wait for a
decision about their download progress and cancelling.

### Covers
The cover picker's **Link** tab takes an address like `/image from link`.
The picture is fetched once and **becomes the cover as a light copy** (at
most 1,600 px, a banner needs no more); the page keeps the address
(`Page::cover_address`), shown again in the tab. Unlike an image block, a
cover is never replaced by the picture from the web and has no
"keep full size": its asset tracking (one image per cover) stays as it is.
Choosing another cover or removing it forgets the address. The Notion
import's web covers (ADR 0024) can use the same fetch later.

### Layout and origin of images and files
Every image, linked image and file block can be **aligned** (left, centre,
right, full width) and **resized by its width** (the height of an image
follows its proportions), by a pill at the block's top-right corner while
the pointer is over it, like the whiteboard previews (ADR 0078). The pill
also has **Save a copy…** and, on a linked image, the keep-full-size toggle;
its "more" menu has copy, duplicate, delete and a small card of **details**:
the size in bytes and pixels, what the workspace keeps (full size, light
copy), and the source. The source of a linked image is its address, a
click opens it; the source of a file or an image added from the computer
is **its name and the name of the computer** it was added on, never its
folder (a path is personal, and means nothing on another computer).
Saving a linked image whose full size is not kept fetches it again; offline
the light copy is saved and the notice says so.

**Dragging from a web page.** A browser drops its image as a temporary file
that carries the address it came from (the "where from" tag macOS keeps).
When that address is a valid image address and linked images are on, the
drop makes a **linked image** (its light copy is the dropped file, made
lighter) instead of a copy; otherwise it is a copy as before. "Turn into"
text (or paragraph) on a linked image leaves its address as text, and
the layout is dropped with the image.

**URL block** (`/url`, or "Turn into" › URL): a one-line text block holding
a web address, drawn as a link (Cmd+click or "Open link" in the block menu
opens it; a plain click edits it). "Turn into" on a linked image gives
one with the image's address. It has no styles and, in the HTML export, is
a link only for an `http(s)` address. It is the last `BlockKind`, so the
format does not change.

**Pasting and dropping.** An image copied from a browser (or any app) and
pasted in a page becomes an image block (a copy: the clipboard holds no
address); a format the workspace doesn't keep is refused with a notice.
Files copied in the Finder are pasted as when dropped. Files dragged anywhere over a
page (margins and the room below the last block included) show the same
blue drop line as a dragged block, and land there; below the last block they
go after it. Over the title's area or the cover there is no line: an image
dropped there becomes the cover, and "Add cover" lights up only while the
dragged files hold an image the workspace keeps. Once dropped or pasted,
a block out of view is brought in, a little below the top of the view so
that some of the text above it still shows.
"Turn into" text on an image (a copy) writes `[Image] "its file name"`.

**Imports.** Every reader turns the web content of another app the same
way (`import/web_blocks.rs`): an image shown from an `https` address
becomes a linked image (fetched when the page is shown), a bookmark, an
embed shown as its bare address, or a Markdown line that is only an
address becomes a URL block. A cover the other app kept on the web is
listed in `ImportReport::web_covers`: the core never goes to the web, so
the app fetches each after the import (when linked images are on) and
keeps its light copy and address, in one step of the import's own.

**Replace image** (in the pill's "…" menu, for images and linked images)
keeps the block's place and width: an image asks for a file, a linked
image for an address. The full-size toggle lives on the pill only, not in
the menu. A cover that arrives (fetched or decoded) fades in.

How the app says things: every pill button has a caption (a tooltip); work
in progress (saving a copy, keeping the full size) is shown in a small
**status bar** at the bottom-left of the window; the result of keeping or
dropping a full-size copy, and of a save, is a **toast**; only failures go
to the notice bar. A cover being fetched shows a quiet placeholder in its
frame, not a banner.

All of this is one optional field of the block, `Block::media`
(`BlockMedia`: alignment, width, source file name, computer name), kept
only when it differs from the defaults (natural size, left, unknown).

## Format

- **Page format 17 → 18** (`PAGE_FORMAT_VERSION`): the new block type,
  last; `Block::media` after `table`; `Page::cover_address` after `cover`.
  One byte more per block ("no media").
- **Database layout 17 → 18** (`SCHEMA_VERSION`): `storage/migrations/layout_18.rs`
  rewrites each page with its new version, from a frozen copy of the
  format 17 page and block. An older Atelier refuses the workspace (the
  step doesn't keep older readers). Format 18 is not released yet, so the
  media and the cover address joined it rather than taking format 19.
- Another change of the same window (the page history) may raise these
  numbers too: whichever branch is merged second takes the next ones.

## Consequences

- The workspace grows by tens of kilobytes per image, not megabytes.
- A page opened online goes to the web for each linked image that has no
  full-size copy: that is the chosen default, and the setting of step 3 turns
  it off.
- The light copy is lossy: it is what is exported if the user never keeps
  the original.
