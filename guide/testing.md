# How we test

> [Home](../README.md) › [Guide](README.md)

Four levels of tests, from the smallest to the biggest. `cargo test`
(or `scripts/check.sh`) in `core/` runs them all.

| Level | Where | What it checks | Example |
|---|---|---|---|
| **Unit** | `#[cfg(test)] mod tests` at the bottom of each file in `src/` | One operation, one hand-picked example | `split_paragraph_in_the_middle` |
| **Doc tests** | Code blocks inside `///` comments | That the examples in the docs are true | The example on `Page::split` |
| **Integration** | `core/tests/editing.rs` | Realistic sessions through the public API, typed character by character | `writing_a_todo_list_and_ending_it` |
| **Property** | `core/tests/properties.rs` | Rules that must hold for *any* input, tried on hundreds of random pages and edit sequences | `any_edit_sequence_keeps_the_page_valid` |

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
cargo test                                              # all core tests (in core/)
cargo test --test properties                            # property tests only
PROPTEST_CASES=10000 cargo test --release --test properties  # deeper search
```

## Invariants

`Page::validate()` checks the rules a page must always respect (exactly one
title, first; no line breaks; dividers without text; every block id used
once). Tests call it after every single edit. `Page::is_valid_caret()`
checks that a cursor position is usable.

## Saved data

Saved pages (`core/src/storage/format.rs`) are tested against everything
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
  page, and the saved number of each block type, are pinned by tests.
