# How we test

> [Home](../README.md) › [Guide](README.md)

Four levels of tests, from the smallest to the biggest. `cargo test`
(or `scripts/check.sh`) in `atelier-core/` runs them all.

| Level | Where | What it checks | Example |
|---|---|---|---|
| **Unit** | `#[cfg(test)] mod tests` at the bottom of each file in `src/` | One operation, one hand-picked example | `split_paragraph_in_the_middle` |
| **Doc tests** | Code blocks inside `///` comments | That the examples in the docs are true | The example on `Page::split` |
| **Integration** | `atelier-core/tests/editing.rs` | Realistic sessions through the public API, typed character by character | `writing_a_todo_list_and_ending_it` |
| **Property** | `atelier-core/tests/properties.rs` | Rules that must hold for *any* input, tried on hundreds of random pages and edit sequences | `any_edit_sequence_keeps_the_page_valid` |
| **Crash** | `atelier-core/tests/crash.rs` | The app's process killed (SIGKILL) while it saves, closes or imports, then the workspace opened again | `a_process_killed_while_saving_always_leaves_its_last_save` |
| **UI** | `#[gpui::test]` in the desktop's `src/editor/` modules | The editor driven like a user, with keys and mouse, in a window without a screen | `escape_selects_the_cursor_block_and_a_second_escape_leaves_it` |

## UI tests (desktop)

GPUI's test context (the `test-support` feature, only compiled for tests)
opens the editor in a window that has no screen: the real code runs, the
page is laid out, and the test sends keys and mouse events, then checks the
page and the editor's state. `editor/test_support.rs` opens an editor on a
given page with the app's shortcuts:

```rust
#[gpui::test]
fn backspace_deletes_the_selected_blocks(cx: &mut TestAppContext) {
    let (editor, cx) = open_editor(cx, PAGE, Caret::new(1, 0));
    cx.simulate_keystrokes("escape backspace");
    assert_eq!(texts(outline(&editor, cx)), ["T", "b", "c"]);
}
```

They check what the core can't: which key does what, and that the editor
calls the right rule. The rules themselves stay tested in the core. The
first ones (`editor/block_selection.rs`, ADR 0010) cover selecting blocks
with Escape, Shift+arrows, a drag and Shift+click, and every key on
selected blocks. They found that the first Shift+Down selected only the
cursor's block, so two presses were needed for two blocks: it now takes
the next block at once, as everywhere else. `editor/block_drag.rs` drives
whole drags with the mouse (press the handle, move, release): moving a
branch, nesting by moving right, a paragraph never nested under the block
above while a bullet can be, Escape, dropping on its own place, dragging a
selection, dropping on the title. `editor/notice.rs` checks the notice bar:
a page from an older prototype says why it can't be opened and the window
stays on its page, the ✕ closes it, and opening another page clears it;
`startup.rs` checks that the app starts on the first page it can read.
These use a store whose chosen pages fail to load
(`workspace_with_old_pages` in `editor/test_support.rs`). Nothing visual is checked
(colors, spacing): that stays a look in the app.

## Module boundaries

`atelier-core` is one crate, so Cargo cannot stop a module from using
another one. `scripts/check-boundaries.py` (run by `scripts/check.sh`) does
it: it reads the code, finds which top-level module uses which, and compares
with the table `scripts/module-boundaries.txt`. It fails in two cases:

- **a new dependency** (`text` starts using `export`): avoid it, or add the
  module to the line in the table and say why in the commit;
- **a dependency that disappeared**: delete the name from the table, so the
  table always tells the truth.

The table was written from the code of 2026-12-14. It forbids new
dependencies without asking to fix the old ones first (a *ratchet*): the
cycles that already exist are listed at its top, and untangling one is
removing a name. Limits: it reads text, not a Rust parser; tests (from the
first `#[cfg(test)]` of a file, and `*tests.rs` files) and comments are
ignored. Its own tests are in `scripts/test-check-boundaries.py`.

## Property tests, in short

Instead of "splitting `Bonjour` at 3 gives `Bon` + `jour`", a property says
"splitting **never loses text**", and the `proptest` library generates
random pages (with accents, emoji, line breaks…) to try to break it. When it
finds a failure, it **shrinks** the input to the smallest case that still
fails, which makes the bug easy to understand.

On their first run, our property tests found two real bugs that no
hand-written test had caught:

1. **Typing on a divider** gave it text and put the cursor on it. The editor
   never does that, but another app using the core could.
   → `replace_text` now returns `Option<Caret>` (`None` on a divider).
2. **"Turn into Title"** or **"insert a Title"** created a second title.
   → `turn_into` and `insert_block_after` now return `None` for titles.

Each bug found becomes a named unit test (`replace_text_refuses_dividers`),
so it stays checked forever.

```bash
cargo test                                              # all core tests (in atelier-core/)
cargo test --test properties                            # property tests only
PROPTEST_CASES=10000 cargo test --release --test properties  # deeper search
```

## Invariants

`Page::validate()` checks the rules a page must always respect (exactly one
title, first; no line breaks; dividers without text; every block id used
once; blocks forming a valid tree). Tests call it after every single
edit. `Page::is_valid_caret()` checks that a cursor position is usable.

Nested blocks (`atelier-core/src/page/tree.rs`, `atelier-core/src/page/editing.rs`): one
test per rule (Tab only on lists and toggles, Shift+Tab adopting the siblings below, Enter inside an
open toggle or after a closed one, Backspace moving up before merging,
children following a merged block, numbering per level, folding moving
the cursor out). The property tests generate nested pages and add Tab,
Shift+Tab and folding to the random edits; they also check that the
editor's actions never leave the cursor in a hidden block, and that Enter
never loses a character. They found that Enter in a closed toggle moves
text after its hidden children: right (as in Notion), so the property was
corrected, not the code.

Groups of selected blocks (`atelier-core/src/page/groups.rs`, ADR 0010): one test
per rule (a group takes every selected block's children and never the
title; deleting leaves page blocks; a duplicate gets new ids; a move keeps
the children, never goes deeper than the tree allows nor adopts the block
below, opens a closed toggle it lands in, refuses to go inside itself;
Tab and Shift+Tab on a group; Cmd+Shift+Up/Down jumping over a whole
branch, a first or last child leaving its parent). A property checks that
moving up over a sibling then down gives the page back; it found that a
group starting deeper than it ends can't keep its shape above a deep
sibling (now a named test), and it skips hidden groups, which a move
reveals. The random edits include every group
operation, and three properties check that a move never loses or gains a
block and keeps the group's order, that a deletion removes exactly the
group's text blocks, and that a duplicate copies exactly their text.

The Bin (`atelier-core/src/workspace/trash.rs`, ADR 0011): one test per rule (a
trashed page leaves the tree with its sub-pages and remembers its parent;
restored at the end of its parent, or at the top level if the parent was
deleted or is in the Bin; a database row comes back into its database;
the breadcrumb stops at a trashed page; Cmd+Z; emptying; the Bin survives
saving and reopening). The random workspace operations include moving to
the Bin, restoring and emptying, and a property checks that a page moved
to the Bin then restored keeps every document and comes back last under
the same parent. In the desktop, `editor/trash.rs` clicks through the
sidebar menu, the Bin panel, the bar of a trashed page and the
confirmation (Escape cancels, Enter confirms).

Text styles (ADR 0013): `atelier-core/src/block/marks.rs` tests how marks follow
each change (typing after bold continues it, not after code; deleting
shrinks marks; Enter cuts them; merging joins them; a style put on then
off a range); `page/styles.rs` tests the page rules (selection, selected
blocks, no style in a title or code, Enter, merge, Markdown shortcut,
"Turn into", duplicate and paste keep styles, broken styles refused);
`markdown.rs` tests the markers both ways (crossing styles nest, markers
that pair with nothing stay text). Generated pages carry random styles and
the random edits toggle styles, so every property also checks that marks
stay valid after any edit. The first unit test found that typing right
after inline code still extended it. In the desktop, `editor/text_styles.rs`
types the shortcuts (selection, cursor then typing, selected blocks, the
title, undo) and a unit test checks how runs are drawn. Step 1b adds tests for
the shortcuts while typing (each marker, markers that stay text, `**` not
read as two italics, none in a title or code), links (put, replaced,
removed, typing after a link, which addresses open, Markdown links both
ways) and, in `editor/link_editor.rs`, Cmd+K, pasting an address, and
Cmd+click (checked with the test platform's `opened_url`, so no browser
opens). Step 2 (fonts): Enter continues the font, a merge keeps the
block's own, `set_font` on a range, the font saved with the page, the
block menu's "Font" page by mouse and keyboard, and code always in its
fixed-width font. Italic text was drawn upright in the real app: Inter
shipped without its italic files, and GPUI then draws italic text upright,
which tests in GPUI's test window can't see (it has no real fonts). An
input trace in the real app (with a French keyboard, `^` a dead key)
showed the shortcuts worked; `fonts.rs` now reads every bundled font file
and checks that each weight of a page font has its italic. Step 3 (mentions): `atelier-core/src/page/mentions.rs` tests a
mention as one character with its mark (Backspace deletes it whole,
typing after it is plain text, two side by side stay two, typed U+FFFC is
removed, Enter and merges carry it, merged into the title or turned into
code it goes, mentions of deleted pages removed); the workspace tests the
backlinks (sorted by title, without the page itself or pages in the Bin,
gone with the mention), that deleting a page for good removes its mentions
everywhere and undo brings them back, and `documents_matching`; the random
workspace operations mention pages, and `validate` refuses a mention of a
page that is gone; `tests/storage.rs` reads the backlinks back from the
index without loading a page; the random edits insert mentions. The
random edits found that a mention merged into the title, or turned into
code, left its character without its mark. In the desktop,
`editor/inline_objects.rs` tests the drawn text and its offsets, and
`editor/mentions.rs` types `@`
(the menu, Enter, Escape, no match, an `@` inside a word), steps over a
mention, renames the page, trashes and restores it ("@Deleted page"),
deletes it for good, clicks a mention, and copies one as `@Title`.
Step 4 (equations): `atelier-core/src/page/equations.rs` tests an equation as
one character with its source, no blank equation, selected text turned
into one, its source changed or removed, the `$$` shortcut (and `$$$$`,
`$$ $$` left as text), none in a title or code, the source kept when the
text becomes code or joins the title, styles that never make one, and a
blank or multi-line source refused; `markdown.rs` writes and reads `$…$`
(with `_` and `*` inside, inside bold) and leaves other dollars as text.
The random edits insert equations, turn selections into equations,
change sources, and type `$`. In the desktop, `editor/inline_objects.rs`
tests the drawn source and its offsets, and `editor/equation_editor.rs`
types Cmd+Shift+E on a selection (and undoes it) or a cursor (the field),
Escape and an empty field, clicks an equation to change and then remove
it, types `$$a_1$$`, and finds no equation in the title.

Block menu, clipboard and code blocks (ADR 0012): unit tests for the
Markdown of every type (both ways, numbering, nesting, fences, text that
only looks like Markdown), the clipboard encoding (other text and damaged
data refused), `Page::paste_blocks` (place, new ids, empty paragraph
replaced, nothing for titles and page blocks) and every code rule. The
properties check that copied blocks come back identical, that blocks
written as Markdown are read back the same, and copy-paste joins the
random edits. They found the cursor left hidden in a pasted closed toggle,
and on a pasted divider (now named tests). The desktop clicks and types
through the block menu, copies and pastes (blocks, Markdown, one line,
over a selection, cut), and writes code (backticks, Enter, Tab, `/`,
pasted lines, Down through its lines).

## Crash tests

`atelier-core/tests/crash.rs` checks that a crash never loses a save nor
damages the workspace ([ADR 0026](../adr/0026-crash-safety.md)). Each test
starts this same test program again as a child process (its
`child_process` test does nothing in a normal run, and plays a scenario
when the variable `ATELIER_CRASH_SCENARIO` is set). The child reports each
step on its output (`@crash saved 12`); the test waits for a chosen step,
waits a random moment (fixed seed), kills the child, then opens the
workspace again and checks the file (`check_integrity`), the workspace
(`validate`) and the content, which must be exactly one save's.

To be sure such a test can fail, break what it protects for a moment:
with `journal_mode = OFF` in `storage/sqlite.rs`, three crash tests fail.

After a crash, the search index must say what the last save wrote, no more
and no less (`check_search_index`, ADR 0027).

## Search

The search (ADR 0027) has two stores to keep in step: the FTS5 index of
the database and `MemoryPageStore`. The property test
`both_stores_find_the_same_documents` (`tests/properties.rs`) saves random
pages in both and checks that any query finds the same documents, and that
every word of a page finds it. The benchmark `benches/search.rs` holds the
search to its budget:

```bash
cargo bench --bench search        # in atelier-core
```

## Sync between two devices

- **Automated**: `atelier-core/atelier-sync/tests/two_devices.rs` starts
  two sync services on one computer, joined by a real connection: an
  edit goes over both ways, a device of another workspace is refused.
  `cargo test -p atelier-sync -- --ignored` also lets two services find
  each other by mDNS (it needs a network that lets mDNS through).
- **Two app windows on one computer**: open the same workspace from two
  folders, each with its own device identity:

  ```bash
  cargo run -- --workspace /tmp/atelier-sync-a --insecure-dev-keys
  # quit, then copy the folder and drop the first device's identity
  cp -R /tmp/atelier-sync-a /tmp/atelier-sync-b
  rm /tmp/atelier-sync-b/insecure-dev-keys/peer-id-* /tmp/atelier-sync-b/insecure-dev-keys/sync-secret-*
  cargo run -- --workspace /tmp/atelier-sync-a --insecure-dev-keys &
  cargo run -- --workspace /tmp/atelier-sync-b --insecure-dev-keys
  ```

  Both logs say `sync: connected to …` within a few seconds.
- **Joining from a second computer**: on the first, open a test
  workspace whose phrase you have (the onboarding shows it; a development
  build skips it for a `--workspace` folder unless you add
  `--onboarding`). On the
  second, start Atelier on an empty folder; on the welcome screen choose
  "Already use Atelier on another computer? Join its workspace", and type
  the 24 words. A development build goes straight there with
  `cargo run -- --workspace /tmp/atelier-sync-join --join`. Both builds
  must come from the same commit. If nothing is found: check the words
  (another valid phrase finds no device), Settings › Sync on the first
  computer, and on Linux the firewall (mDNS is UDP port 5353; the app
  uses a UDP port of its own too). macOS asks once whether Atelier may
  find devices on the local network.
- **An iPad**: the same, with the iPad as the second device (sidebar ›
  the workspace's name › "Join a workspace…"). The steps are in
  `atelier-ipad/TESTING-ON-IPAD.fr.md`, section 10.

## Saved data

Saved pages (`atelier-core/src/storage/format.rs`) are tested against everything
that can go wrong on a disk, so a damaged file is always reported, never
shown as a broken page or a crash:

- **round trips**: any page, any Unicode text, every block type, pages
  after random edits and whole random workspaces come back identical;
  reading then saving again gives the same bytes;
- **damaged bytes**: cut anywhere, extra bytes, random bytes (with and
  without a valid version in front), one byte changed, text that isn't
  UTF-8, huge lengths (refused without reserving memory), unknown block
  types, invalid booleans: always an error, never a panic;
- **readable but invalid pages**: each broken page rule is refused;
- **the saved shape never changes by accident**: the exact bytes of a known
  page, and the saved number of each block type, are pinned by tests; so
  are the bytes of versions 1 and 2, which must stay readable forever (read
  flat, toggles open).

The database (`atelier-core/src/storage/sqlite.rs`, `atelier-core/tests/storage.rs`):

- **reopening**: a workspace written, saved, closed and opened again from
  its file is identical (tree, order of pages, contents); hundreds of
  nested pages too; the property `any_workspace_saved_and_reopened_is_identical`
  checks it after random sequences of actions, saves included;
- **what isn't saved is lost** (the reason for autosave), deleted pages
  stay deleted, undo and redo after a save are saved too, a page that is
  only on disk can be deleted and brought back by undo;
- **a failed save writes nothing** (one transaction);
- **damaged files**: a file that isn't a database, a database from a newer
  Atelier, a damaged page (reported, the other pages still open), a damaged
  list of pages, pages that don't form a tree: always refused with a clear
  error.

Database tests use temporary files (`tempfile`), removed after each test.

Databases (`atelier-core/src/database/`, `atelier-core/tests/database.rs`):

- unit tests for each operation: adding, renaming, moving, retyping and
  removing properties (the title always stays first and can't be removed),
  options (removing one empties the cells that used it), values (a value of
  the wrong type, an unknown option or a non-finite number is refused);
  number display formats; name comparison without case or accents; every
  conversion between types;
- one test per agreed scenario of pages moving between databases: values
  hidden then found back, matching by name with options reused or created,
  the same type preferred, a deleted origin database, a type changed while
  away, the most recent value winning after A → B → A;
- property tests on three databases and four pages: any sequence of
  operations and moves keeps everything valid, a move never removes a
  value, and leaving then coming back shows the same values. They found a
  value copied twice on return (`a_value_already_copied_is_not_copied_again_on_return`),
  and later (2026-11-20) a renamed property giving its new type to a value
  kept from an older type, which made the page invalid
  (`a_value_kept_from_an_older_type_keeps_its_own_type_when_renamed`).
- in the workspace (`atelier-core/src/workspace/databases.rs`): rows added in
  order, cells set and cleared, wrong values refused, a deleted row (and
  undo bringing it back with its values), a deleted database taking its
  rows, a saved database reopened with its values **without loading its
  rows**, and a released row keeping its values;
- typed values (`atelier-core/src/database/input.rs`): numbers typed the French
  or English way, with currency signs or `%`, text that isn't a number
  refused, blank text emptying the cell; a database created inside a page;
  options added to select and status properties; `edit_database` (a
  retyped property converts the values of rows that aren't loaded, rows
  without a value are left alone, a refused change changes nothing, undo
  brings back a removed property with its values); a duplicated property
  and its values;
- the desktop's text field (`atelier-desktop/src/editor/text_field.rs`): Option+Delete,
  Shift+Option+arrows, Cmd+Delete, typing over a selection, UTF-16
  offsets for the IME;
- in storage: a database page and its values saved and read back; pages
  and workspaces from older prototypes refused with a clear error (no
  migrations before the first release, ADR 0009).

Encryption (`atelier-core/src/crypto/`, `atelier-core/tests/encryption.rs`):

- keys and phrases: the same phrase always gives the same key, another
  phrase another key, and the key of a known phrase never changes (if it
  did, every workspace would become unreadable); the keys file never
  contains the key; its key check accepts the right key only; damaged
  keys files are refused (property: any bytes, never a panic);
- whole workspaces, one test per state of the folder: a new one is
  encrypted (no readable text, no SQLite header) and opens again on this
  computer; a copy opens with the phrase only, and a wrong phrase can be
  retried; a plain workspace is encrypted in place without losing
  anything; a lost keys file is written again from the phrase; a missing
  database is reported and nothing is created; starting over keeps the
  same phrase, and needs the right phrase when the key isn't here;
  another workspace's database is recognized; a kept key that no longer
  opens falls back to the phrase; a refusing keychain stops creation but
  not the phrase; a locked workspace still blocks a second app.

Tests never touch the real keychain: they use `MemoryKeyVault` or plain
key files in temporary folders.
