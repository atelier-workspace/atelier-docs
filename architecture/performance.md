# Performance measurements

> [Home](../README.md) › [Architecture](README.md)

The journal of every speed and memory measurement, oldest first, with
what each one changed. The targets are the performance budget of the
[desktop interface](desktop-interface.md#performance-budget). Every
benchmark option (`--bench`, `--stress`, `--stress-databases`,
`--stress-previews`, `--scroll-test`, `--typing-test`, `--timings`) is described in the
`atelier-desktop` README.

## Pages: virtualization (2026-10-30 and 31)

Measured on 2026-10-30 (Apple M4, release build, `--timings`):

| Case | First frame | Memory at rest |
|---|---|---|
| `--stress`: 2,002 pages, 235,000 blocks (start page small) | 503 ms, of which 248 ms building the workspace | 139 MB |
| `--bench 1000`: one page of 1,000 blocks | 188 ms | 143 MB |
| `--bench 10000` | 798 ms | 563 MB |
| `--bench 50000` | 3.7 s | 2.6 GB |

The number of pages cost little; the size of the **open page** cost a lot
(about 50 KB of memory per block), because the editor laid out every block
of the page on every frame, even off screen.

**After virtualization** (2026-10-31): the editor draws its blocks through
GPUI's `list` element, which builds and lays out only the visible blocks
(blocks within 800 px of the screen are measured, never drawn late).
`--scroll-test` scrolls the page by itself at about 3,600 px/s and prints
the frame intervals.

| Case | First frame | Memory | Fast scroll (600 frames, 60 Hz screen) |
|---|---|---|---|
| `--bench 1000` | 149 ms | 125 MB | 0 late frames |
| `--bench 10000` | 165 ms | 130 MB | 0 late frames |
| `--bench 50000` | 194 ms (was 3.7 s) | 164 MB (was 2.6 GB) | 0 late, worst 18 ms |
| `--bench 200000` | 319 ms | 227 MB | 0 late frames |
| `--stress` (2,002 pages) | 373 ms | 182 MB | 0 late, worst 18 ms |

Undo on a page of 50,000 blocks: 1.3 ms to start a step (a copy of the
page), 0.03 ms per key typed inside a word. Idle CPU: 0%.

## Typing with saving to disk (2026-11-17)

**Typing, with saving to disk** (2026-11-17, `--typing-test`: 250 keys at
16 keys per second, the way keys arrive from the keyboard):

| Case | Handling a key | Key to screen | Saves while typing |
|---|---|---|---|
| Welcome workspace, saved to SQLite | 0.03 ms | 26 ms average, 33 ms worst | 0.4 ms each |
| Page of 10,000 blocks | 0.1 ms median, 5 ms worst (undo copy at each new word) | 26 ms average, 36 ms worst | 3 ms each |
| Same welcome workspace, autosave turned off | — | 26 ms average, 33 ms worst | — |

Saving costs nothing visible: key to screen is the same with and without
autosave. "Key to screen" is measured until the start of the frame after
the one that shows the key, so it includes up to two frames of a 60 Hz
screen (16.7 ms each): the key appears about one frame after it is typed.


## Databases and images (2026-11-28)

**Databases and images** (2026-11-28, Apple M4, release build, 60 Hz
screen, `--stress-databases <rows> [--layout …] [--open …] --scroll-test`).
The big database has a status, a select, a multi-select, a number, a
date, a checkbox and a text; "filtered" keeps urgent and high tasks whose
notes contain "plan", sorted by two properties. "Views per frame" is the
time spent computing which rows and columns are shown, at each frame.

| Case | One view computed | Fast scroll (600 frames) | Views per frame | Peak memory |
|---|---|---|---|---|
| 10,000 rows, table | 0.8 ms | 0 late | 0.8 ms | — |
| 10,000 rows, filtered table (1,503 shown) | 4.6 ms | 0 late | 4.7 ms | 436 MB |
| 10,000 rows, board | 1.2 ms (columns) | never finished: every card drawn | — | 1.7 GB |
| 10,000 rows, gallery | 0.4 ms | never finished: every card drawn | — | 1.8 GB |
| 50,000 rows, table | 7 ms | 0 late, worst 19 ms | 5.2 ms | 641 MB |
| 50,000 rows, filtered table (7,429 shown) | 26 ms | under 600 frames in 28 s: about 2 frames out of 3 lost | — | 550 MB |
| 24 pictures of 2000 × 1500 (generated PNG) | — | 0 late | — | 1.2 GB |

What these numbers say (before any change):

- **Tables hold up**: virtualized like pages, they scroll without a late
  frame at 50,000 rows, as long as the view is cheap to compute.
- **Full-page boards and galleries draw every card** at every frame (they
  are one item of the block list, not virtualized): from a few thousand
  cards they freeze and take gigabytes.
- **Views are computed at every frame**, sometimes several times (see the
  cleanup list): a filter and a sort over 50,000 rows cost 26 ms, more
  than a frame.
- **`Workspace::open_database` walks all the rows at every call**, even
  when their values are in memory, and the editor calls it at every frame.
- **Unsaved pages never leave memory**, and each page access walks the
  list of recently used pages: creating many rows before a save is
  quadratic (10,000 rows: 7.1 s without saving, 1.3 s saving every 500).
- **A page with more than 15 inline databases crashes**: loading its
  databases pushes the open page out of the 16 loaded pages.
- **Images cost about 40 MB each** at this size (stored bytes, decoded
  pixels and GPU texture). Every case above also holds the 24 pictures
  (216 MB of stored bytes), so its memory includes them.

**After the first fixes** (same day, same machine): views are kept until
the workspace, the view or the day changes (`view_cache`), full-page
galleries draw only the lines of cards on screen and show 100 cards, then
"Load more"; board columns show 25 cards, then "Load more";
`open_database` returns at once when nothing changed; the pages on screen
never leave memory (`Workspace::set_pages_in_view`, which fixed the crash).

| Case | Fast scroll (600 frames) | Views per frame | Peak memory |
|---|---|---|---|
| 10,000 rows, board | 0 late (was: never finished) | 0 ms | 622 MB (was 1.7 GB) |
| 10,000 rows, gallery | 0 late (was: never finished) | 0 ms | 621 MB (was 1.8 GB) |
| 50,000 rows, table | 32 late, worst 36 ms | 0 ms (was 5.2 ms) | 870 MB |
| 50,000 rows, filtered table | 0 late (was: 2 frames out of 3 lost) | 0 ms | 859 MB |
| 50,000 rows, board | 215 late, average 33 ms | 0 ms | 973 MB |
| 50,000 rows, gallery | 0 late | 0 ms | 856 MB |
| 20 inline databases | 6 late, worst 38 ms (was: crash) | 0 ms | 597 MB |
| 200 real photos (JPEG, 12 Mpx), image blocks | 32 late, worst 154 ms | — | 6.7 GB |
| Gallery of 1,000 pages with those photos as covers | never finished | — | 4.3 GB |

Generating 50,000 rows went from 29 s to 2.5 s (`open_database` no
longer checks every row after each new row).

What is left:

- **Every frame walks every document** for the open page's backlinks
  (`Workspace::backlinks`) and the Bin's count in the sidebar
  (`Workspace::trash`): with 50,000 pages, that is what makes the table
  and the board late.
- **Images are decoded at full size**: a 12-megapixel photo takes about
  48 MB once decoded, even shown 240 pixels wide on a card. Covers on
  cards and image blocks need smaller copies (thumbnails).

**Smaller copies of images** (same day): images are decoded off the
interface's thread, with the `image` crate, into a copy of the size they
are drawn at on a Retina screen (the page's width for an image block,
480 × 264 pixels at least for a card's cover), turned the way the camera
says. The window's textures of forgotten copies are released (GPUI kept
every image it had decoded).

| Case (200 real photos, JPEG, 12 Mpx) | Fast scroll (600 frames) | Peak memory |
|---|---|---|
| Image blocks | 6 late, worst 88 ms (was: 32 late, worst 154 ms) | 1.7 GB (was 6.7 GB), of which 1 GB of stored photos |
| Gallery of 500 pages with those photos as covers | 117 late, worst 193 ms (was: never finished) | 2.9 GB (was 4.3 GB) |

**A few images decoded at once** (same day): at most 4 images are decoded
at the same time, the last asked for first (what the user now looks at),
and an image no longer on screen by its turn is not decoded. Before, a fast
scroll decoded every new cover at once, on every core.

Measured again later with 200 distinct photos (copies of 63 real 12 Mpx
JPEGs, 830 MB), the gallery's fast scroll showed 0 late frames both
before and after this change (worst 18–23 ms): the 117 late frames above
did not happen again, even with the version before the change. So this
change shows no measurable gain on this computer; it bounds how many cores
the decoding takes, which matters on a computer with fewer of them. Two runs
in eight went wrong: one (after) had a single 18 s frame, another (before)
never finished its scroll; the window was likely hidden, as with the
8.4 s first frame.

**Reading images off the interface's thread** (same day, ADR 0021): the
1 GB of photos above was the benchmark's own store, in memory; a real
workspace reads its saved images from the encrypted database each time.
That read took **21 ms per photo**, on the interface's thread, so each new
image cost a frame. The benchmarks did not show it, so
`--stress-databases --on-disk` now builds its workspace in an encrypted
database in a temporary folder. Images are now read, then decoded, in the
background.

| Case (63 real photos, JPEG, 12 Mpx, on disk) | Fast scroll, before | Fast scroll, after |
|---|---|---|
| Gallery of 500 pages with those photos as covers | 29–31 late, worst 180–226 ms | 0 late, worst 18 ms |
| Image blocks | 52–54 late, worst 98–102 ms | 0 late, worst 18 ms |

(Two runs of each; "before" is the previous version with only `--on-disk`
added.) An image block now takes its real height once its image is read,
a moment after it first appears; the editor then remembers that size for
the session.

## Whiteboards with thousands of strokes (2026-12-14)

`--stress-whiteboard <strokes> --scroll-test` goes down the board, zooms
all the way out, back in, and up again (release; one of every element, 100
joined shapes, then the strokes).

The first version drew every stroke with all its points at any zoom, about
155 vertices each. Panning at 100 % was smooth, but seen from afar a frame
needed up to 345 MB, above the 256 MB the renderer takes: **the frame was
not drawn at all**. A scroll test that only pans doesn't see it. What
changed:

- strokes are drawn at five **levels of detail**, never more than half a
  pixel away from the real line, and their triangles are made the first
  time they are seen at a level;
- opaque strokes of one colour that follow each other are one path;
- the board centre and the drawing order are kept until **the board**
  changes, not the workspace: typing in the side panel recomputed both at
  each key.

| | Before | After |
|---|---|---|
| Frames refused by the renderer, 20,000 strokes | 95 | 0 |
| Late frames out of 600 | 245 | 1 (33 ms, when the farthest level is first made) |
| Opening the board | 125 ms | 107 ms |
| A key typed beside the board, at 100 % (test window) | 8.0 ms | 2.8 ms |
| A key typed beside the board, all zoomed out (test window) | 34.8 ms | 5.6 ms |

With 100,000 strokes: no frame refused, 1 late, opening in 394 ms. The
core's own figures are in
[ADR 0068](../adr/0068-strokes-on-a-whiteboard.md#measures).

## Whiteboard previews in a page (2026-12-15)

`--stress-previews <n> --scroll-test` (release, Apple M4, 60 Hz screen)
scrolls down a page of `n` previews, each followed by 30 paragraphs. Each
preview shows the whole of its own board (100 joined shapes and 1,500
strokes); every fourth one shows the big board of `--stress-whiteboard`
(20,000 strokes, shared by those previews). Measured as it is first built
([ADR 0078](../adr/0078-whiteboard-previews-in-pages.md)), nothing was
changed afterwards.

| Previews | Late frames out of 600 | Worst | Memory after the test |
|---|---|---|---|
| 1 (its own board) | not measured | | 153 MB |
| 3 (its own boards) | not measured | | 164 MB |
| 4 (one of them the big board) | 1 (#49) | 33 ms | not measured |
| 12 (3 of them the big board) | 3 (#49, #129, #209) | 33 ms | 534 MB |
| 40 (10 of them the big board) | 7 of the 10 reached | 33 ms | 681 MB |

For comparison, the big board opened full size
(`--stress-whiteboard 20000`) takes 755 MB. The page with 12 previews is
displayed 370 ms after launch, of which 187 ms are the generated workspace.

**What it shows:**

- A preview of an ordinary board costs nothing visible: no late frame
  while the ones with 1,500 strokes go by, and about 6 MB each.
- Every late frame is the first sight of a preview of the **big board**,
  one frame of 33 ms (two refreshes) each time. The three previews share one
  board but each keeps its own drawn copy, so the second and third first
  sights are as slow as the first.
- The memory comes from those copies of the big board (the strokes' levels
  of detail): the 12-previews page holds 534 MB, against 164 MB for three
  ordinary ones. It is above the 150 MB budget at rest, for a page that is
  not average on purpose.

**To look at next, in a step of its own:** share the drawn copy (and the
levels of detail) between the previews of one board, and between a preview
and the open board; and draw a preview of a very big board with one level
of detail, as it is never seen closer than its frame.

### Sharing the drawing between previews (2026-12-15)

Where the time went, measured with temporary timers: building the drawing
of the big board (`DrawnBoard::refresh`, 20,199 strokes) takes 3 ms; making
the triangles of the 9,100 strokes a preview shows at its zoom takes 18 to
19 ms, **the first time**, and that was each late frame. Each preview kept
its own drawing, so the second and third previews of the big board made
the same triangles again.

Previews of one board now draw with one drawing and one board version
(`SharedDrawing`, kept by the editor while the page has a preview of that
board). Same page and test as above, repeated until the figures were
stable:

| Previews | Late frames: before → after | Memory: before → after |
|---|---|---|
| 4 (one of them the big board) | 1 → 1 | not measured → 304 MB |
| 12 (3 of them the big board) | 3 → 1 | 534 → 505 MB |
| 40 (10 of them the big board) | 7 → 1 | 681 → 586 MB |

The one late frame left is the very first sight of the big board (33 ms).
The memory fell only a little: sharing saves the copies, but a preview of
the big board still draws its 9,100 strokes every frame, and one of them
alone takes about 140 MB over three ordinary previews (the memory the
renderer asks for a frame, as in the figures above). The goal of under 300
MB at 12 previews is **not reached**.

**To look at next, in a step of its own:** draw a preview with a coarser
level of detail than the board's farthest one (a miniature never shows what
a tolerance of a third of a pixel keeps), or leave out lines too small to
see in it. That also changes the open board when it is zoomed far out, so it
needs its own measurements.

### A coarser level of detail for previews (2026-12-15)

A preview shows a whole board in a small frame, so its lines can pass about
a pixel from the real ones (a tolerance of 10 canvas units at the zooms up
to 0.125) instead of a fraction of a pixel. Only the drawing shared by the
previews uses it: the open board keeps its levels. Measured on the same
page, release build, 60 Hz:

| Previews | Late frames: before → after | Memory: before → after |
|---|---|---|
| 4 | 1 → 0 | 304 → 195 MB |
| 12 | 1 → 0 | 505 → 216 MB |
| 40 | 1 → 0 | 586 → 267 MB |

The vertices a preview of the big board draws at zoom 0.1 fell from 163,800
to 70,626. Tolerances of 20 and 40 gave 54,600 vertices and about 10 MB less
at 12 previews: not worth the loss of shape. The memory budget of 150 MB at
rest is still not met by a page with a big board, but a preview now costs
about 5 MB.

## The page history (2026-12-17)

`cargo bench --bench history` in `atelier-core`, release build, a database
file ([ADR 0079](../adr/0079-page-history.md)). The save that starts an
editing session copies the old content once, inside SQLite, in the same
transaction.

| Save of… | Inside a session | Archiving the old content |
|---|---|---|
| a page of 50 blocks | 0.15 ms | 0.22 ms |
| a page of 10,000 blocks | about 20 ms | about 18 ms (the difference is noise) |

The save of a very big page was already slow before the history; the
archiving adds nothing measurable to it.

## The Loro copy of each page (2026-12-17)

Same benchmark, after the store started writing the Loro copy of each
saved page (layout 19, [sync](sync.md)). Each save opens the page's copy
from its snapshot and rows of changes, compares the page with it and
writes the difference.

| Save of… (inside a session) | Before | With the Loro copy |
|---|---|---|
| a page of 50 blocks | 0.3 ms | 0.7 to 0.8 ms |
| a page of 10,000 blocks | 15 ms | 22 to 23 ms |

On the big page, half of the added time opens the copy (6 ms) and half
compares 10,000 blocks with it (4 ms). Folding the rows into the
snapshot more or less often (every 16, 64 or 256 saves) changes almost
nothing. A save while typing stays within its budget (3 ms); keeping the
open copy in memory between saves would remove the opening, and is left
for the step where the app reads the copy.

## The Loro copy of each whiteboard, and open copies (2026-12-17)

The whiteboards got their copy too (layout 20). Drawing a stroke on a
board of 20,000 strokes and saving (`cargo bench --bench strokes`) went
from 4.2 ms to 20 ms: opening that copy from its snapshot takes about
16 ms, over the 8 ms budget. The store now keeps the last eight copies
it wrote open between saves (a save that fails closes them):

| Measure | Without copies | Copy opened at each save | Copies kept open |
|---|---|---|---|
| draw a stroke and save, 20,000 strokes | 4.2 ms | 20 ms | 5.1 ms |
| save a page of 50 blocks | 0.3 ms | 0.7 ms | 0.17 ms (noise) |
| save a page of 10,000 blocks | 14.6 ms | 22.5 ms | 15 ms |

The first save of a document after opening the workspace still opens its
copy.

## The workspace's Loro copy (2026-12-17)

Layout 21 writes the copy of the workspace's own document (its tree of
documents, names, favourites) at each save, after the rest.

| Measure | Before | With the workspace's copy |
|---|---|---|
| save one edited page, 5,000 pages (`--bench search`) | 0.14 ms | 0.15 ms |
| save a page of 50 blocks | 0.16 ms | 0.17 ms |
| draw a stroke and save, 20,000 strokes | 5.1 ms | 5.0 ms |
| first save after opening, 5,000 documents | — | 11 ms |
| check of the workspace's copy, 5,000 documents | — | 65 ms |

The first save after opening the workspace opens the copy (once per
opening, like any copy). A first version found the tree's nodes again
after each row of changes it opened: that first save grew by 13 ms at
each opening of the workspace; they are now found once. The check of
the workspace's copy runs first, inside the 300 ms the app gives the
check when it quits.

## Databases and rows in their final shape (2026-12-17)

Layout 22 writes each property, view and property value of a row as a
value of its own. A database of 1,000 rows and 10 properties, measured
in a test (release build):

| Save of… | Before | After |
|---|---|---|
| the 1,000 new rows, first save | 65 ms | 88 ms |
| one edited cell | 0.2 ms | 0.2 ms |
| a renamed property (every row's snapshot saved) | 42 to 60 ms | 49 to 57 ms |

Page saves (`--bench history`) don't change.
