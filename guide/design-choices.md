# Design choices, and why

> [Home](../README.md) › [Guide](README.md)

**The editing rules live in the model, not in the UI.**
`Page::split`, `Page::backspace_at_start`… are plain functions on plain data.
They are easy to test (dozens of tests, hundreds of random cases, in under a second), and later each one
becomes a CRDT operation that can be synced.

**Positions are UTF-8 byte offsets.**
That's how Rust stores strings. The catch: one visible character can be
several bytes (`é` = 2, `👍🏽` = 8), and slicing a string in the middle of a
character crashes. So cursor movement always goes through
`previous_boundary` / `next_boundary`, which move by *graphemes* (what a human
sees as one character).

**One `Editor` for the whole page.**
The OS sends text input to one place, so one entity receives everything and
routes it to the block holding the cursor. Simpler than one text field per
block, and it will make multi-block selection easier.

**A transparent canvas over each block's text.**
GPUI lays text out (wraps lines) for us with `StyledText`. To draw the cursor,
we need to know where each character ended up, which is only known after
layout. A `canvas` placed right after the text runs at that moment: it draws
the cursor and saves the layout for the mouse and arrow keys.

**`runtime_shaders`.**
GPUI draws with the GPU through "shaders" (small programs for the graphics
card). Normally they are compiled at build time with Apple's `metal` tool,
which requires the full Xcode. With this option, they are compiled when the
app starts, so the Command Line Tools are enough.

**One file per object in the core.**
Like actors in a game, each object has its own file: `block/` for blocks,
`page/` for pages. What involves several blocks (splitting, merging) belongs
to the page, because the page owns its blocks: a block can't reach its
neighbours. Rules that depend only on a block's type (its label, its Markdown
shortcut) live with the type, in `block/kind.rs`, so the app reads them from
there instead of keeping its own copy.

**Every block type is listed explicitly.**
A `match` with a catch-all (`_ =>`) would silently give a new block type the
default behavior (Heading 4 drawn at body size, for example). Listing every
type makes the compiler point at each place to update when a type is added.

**How GPUI draws the editor.**
State lives in an entity (`Editor`). After a change, `cx.notify()` asks for a
redraw; GPUI then calls `render`, which builds a fresh tree of elements
(`div()`, text, canvas…), lays it out and paints it on the GPU. Keyboard
shortcuts are bound to actions (`Backspace`, `Enter`…) that call the editor's
methods.

**Dependencies optimized in debug builds.**
`[profile.dev.package."*"] opt-level = 2` in `Cargo.toml` compiles GPUI with
optimizations even in debug mode, so the app stays smooth while we develop,
while our own code still compiles fast.
