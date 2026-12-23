# Rust glossary

> [Home](../README.md) › [Guide](README.md)

Concepts in the order you will meet them in the code. Each links to the
[Rust Book](https://doc.rust-lang.org/book/), the official free tutorial.

## Variables and mutability
`let x = 5;` cannot change. `let mut x = 5;` can. Immutability by default
makes code easier to reason about.
→ [Book ch. 3.1](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html)

## `String` vs `&str`
`String` owns its text (it can grow). `&str` is a read-only view into text
owned by someone else. `Block::text` is a `String`; `Page::title()` returns a
`&str` pointing into it.
→ [Book ch. 8.2](https://doc.rust-lang.org/book/ch08-02-strings.html)

## Ownership and borrowing
Rust's central idea. Every value has exactly one owner; when the owner goes
away, the value is freed. No garbage collector, no manual `free`.
You can lend a value without giving it away:
- `&value`: a shared, read-only borrow (many at once);
- `&mut value`: an exclusive, writable borrow (only one at a time).

That's why methods are written `fn title(&self)` (reads the page) or
`fn split(&mut self, …)` (modifies it). The compiler checks these rules, which
rules out a whole family of bugs (data races, use-after-free).
→ [Book ch. 4](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)

## `struct`
A type grouping named fields: `Block { id, kind, text }`.
→ [Book ch. 5](https://doc.rust-lang.org/book/ch05-00-structs.html)

## `impl` and methods
`impl Page { … }` attaches functions to a type. `Page::new(…)` is called on
the type; `page.split(…)` on a value (it takes `self`).

## Several `impl` blocks for one type
A type can have several `impl` blocks, even in different files of the same
crate. `Page` is defined in `page/mod.rs`, its editing methods are in
`page/editing.rs` and its checks in `page/invariants.rs`: one object, split by
topic, like a Blueprint whose functions are grouped in categories.

## `enum` and `match`
The Book (ch. 6) presents an enum as a type whose value is exactly one of
several *variants*, and each variant can carry its own data:
`BlockKind::Todo { checked: true }`. `match` compares a value against
patterns, and must be *exhaustive*: every variant has to be handled, or the
code doesn't compile. Think of a Blueprint "Switch on Enum" node where every
output pin must be connected. A `_ =>` arm handles "everything else"; we avoid
it on `BlockKind` so the compiler flags new types (see section 4).
→ [Book ch. 6](https://doc.rust-lang.org/book/ch06-00-enums.html)

## Modules and files
The Book (ch. 7) explains that a crate is a tree of modules, declared from
the crate root (`lib.rs`) with `mod`. `mod page;` tells the compiler to read
`page.rs` or `page/mod.rs`; a file that no `mod` declares is **not compiled
at all**, even if it sits in `src/`. Unlike JavaScript, where any file can be
imported directly, the tree must be declared top-down.
→ [Book ch. 7.2](https://doc.rust-lang.org/book/ch07-02-defining-modules-to-control-scope-and-privacy.html)

## Visibility: private, `pub(crate)`, `pub`
Everything is private by default. The Book's rule (ch. 7.3): a private item
is visible in its own module **and in that module's children**, never in its
parents. So `lib.rs` (the parent) can't use a private function of
`block/kind.rs` (a child).

That rule is why the desktop's `editor/sidebar.rs` can call the private
`Editor::delete_page` of `editor/mod.rs`: the sidebar is a child module.

| Keyword | Visible from | Example in Atelier |
|---|---|---|
| *(none)* | the module and its children | `merge_into_previous`, used only in `page/editing.rs` |
| `pub(super)` | the parent module and everything under it | `Workspace::take_document` (in `workspace/history.rs`, used by `workspace/mod.rs`) |
| `pub(crate)` | anywhere in the crate, not in the apps | `BlockKind::continues_on_enter` |
| `pub` | everywhere, apps included | `Page::split` |

→ [Book ch. 7.3](https://doc.rust-lang.org/book/ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html)

## `pub use` (re-exports)
`pub use block::BlockKind;` in `lib.rs` makes `BlockKind` available as
`atelier_core::BlockKind`, wherever it is actually defined. Like
`export { BlockKind } from "./block/kind.js"` in JavaScript: files can move
inside the core without changing the address the apps use.
→ [Book ch. 7.4](https://doc.rust-lang.org/book/ch07-04-bringing-paths-into-scope-with-the-use-keyword.html)

## `Option<T>`
Rust has no `null`. A value that may be absent is an `Option`: either
`Some(value)` or `None`. `backspace_at_start` returns `Option<Caret>`: `None`
means "nothing happened". `if let Some(x) = …` and `let Some(x) = … else { … }`
are short ways to handle it.

## `Result<T, E>`
Like `Option`, for operations that can fail: `Ok(value)` or `Err(error)`.
`Page::validate()` returns `Result<(), InvariantError>`: `Ok(())` means
"fine, nothing to return", `Err(e)` says which rule is broken. Rust has no
exceptions: errors are ordinary values the caller must handle.
→ [Book ch. 9](https://doc.rust-lang.org/book/ch09-00-error-handling.html)

An error is often an `enum` of our own, one variant per way to fail, so the
caller can `match` on it: `decode_page` returns `Result<Page,
PageFormatError>`, where `PageFormatError` is `TooShort`,
`UnknownVersion(u16)`, `Damaged(String)` or `InvalidPage(…)`. Implementing
`Display` (the message for people) and `std::error::Error` (so other code
recognizes it as an error) makes it a proper Rust error.
`.map_err(…)` turns one error type into another, then `?` returns it.
→ [Book ch. 9.2](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)

## Returning `Option` to refuse an operation
`replace_text`, `turn_into` and `insert_block_after` return `Option<Caret>`:
`None` means "refused, nothing changed". The caller cannot forget that case,
because it has to unwrap the `Option` to get the cursor. That's how the type
system turns a rule ("never type on a divider") into something the compiler
checks.

## The `?` operator
Inside a function that returns `Option` (or `Result`), `value?` means "if
this is `None`, return `None` right now; otherwise give me the value". Used in
`tests/properties.rs`: `page.replace_text(…)?`.

## `let … else`
`let Some(caret) = page.replace_text(…) else { return; };` keeps going with
`caret` if the value is `Some`, and runs the `else` block (which must leave
the function) otherwise.

## `derive`
`#[derive(Clone, Debug, PartialEq)]` asks the compiler to write standard
behaviors for a type: copying, printing for debugging, comparing.

Libraries can offer their own derives. `#[derive(Serialize, Deserialize)]`
comes from **serde**: it writes the code that turns a value into data (to
save it) and back. Two things are needed for it to work: `serde` in
`Cargo.toml` with its `derive` feature, and `use serde::{Deserialize,
Serialize};` at the top of each file that uses them. A type can only derive
`Serialize` if every field can be serialized too: that is why `uuid` needs
its `serde` feature before `BlockId` can derive it.

A derive is only possible when every field supports it. `PropertyValue`
derives `PartialEq` but not `Eq`: it holds an `f64`, and a floating-point
number can be `NaN`, which is not equal to itself, so `f64` only implements
`PartialEq`. The Book lists which traits can be derived, and what each
requires, in [Appendix C](https://doc.rust-lang.org/book/appendix-03-derivable-traits.html).

## Private fields
A struct's fields are private unless marked `pub` (Book ch. 7.3). `Database`
keeps its fields private and offers methods instead (`add_property`,
`set_value`…): each method checks the request, so nobody can put a database
in a state that breaks its rules. Read access goes through small methods
(`properties()`, `rows()`). `Page` still has public fields for now, from the
prototype; it will move to the same approach. Like a Blueprint whose
variables aren't "Instance Editable": you change them through its functions.

## Lifetimes in a signature: `visible_value<'page>`
The Book (ch. 10.3) explains that when a function returns a reference, Rust
must know which input it borrows from. By default it assumes `&self`.
`Database::visible_value` returns a value that lives in the **page**, not
in the database, so it says so: `fn visible_value<'page>(&self, page:
&'page PagePropertiesValues, …) -> Option<&'page PropertyValue>`, "the result lives
as long as the page". Same idea for `pages_in_database: impl
IntoIterator<Item = &'page mut PagePropertiesValues>`: any collection of pages can be
passed in (an array, a `Vec`, an iterator over the workspace).
→ [Book ch. 10.3](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)

## Computed rather than stored
Whether a page value is hidden is a method (`Database::is_visible`), not a
field. A stored flag would have to be updated on every move, rename or type
change, and one forgotten update is a bug; a computation is always right.
Like a Blueprint *Pure* function instead of a variable kept in sync by hand.

## Traits
A trait is a set of methods a type promises to provide, like an interface.
`Editor` implements GPUI's `Render` trait (so GPUI can draw it) and
`EntityInputHandler` (so the OS can send it text).
→ [Book ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html)

## Newtype pattern
A struct with a single field that wraps an existing type to give it a
meaning of its own: `struct DocumentId(Uuid)` and `struct BlockId(Uuid)`. The
Book (ch. 20.3) shows it with `Millimeters` and `Meters`: same data, but the
compiler refuses to pass one where the other is expected, at no runtime
cost. Like a Blueprint variable typed "BP_Door reference" rather than
"Actor": the editor won't plug a chest into it.
→ [Book ch. 20.3](https://doc.rust-lang.org/book/ch20-03-advanced-types.html)

## Generics: `<R>`
A placeholder for "any type, decided by the caller". `Workspace::edit_page<R>`
returns whatever the closure returns: a `Caret` when splitting, nothing when
renaming. One function, checked by the compiler for every use, as fast as if
it had been written for each type.
→ [Book ch. 10.1](https://doc.rust-lang.org/book/ch10-01-syntax.html)

## Trait objects: `Box<dyn Trait>`
`Box<dyn PageStore>` is "some value that implements `PageStore`, chosen at
runtime". The workspace calls `load_page` and `save_page` without knowing
whether pages live in memory or in the encrypted database. Like a Blueprint
Interface: any actor implementing it can be plugged in.
→ [Book ch. 18.2](https://doc.rust-lang.org/book/ch18-02-trait-objects.html)

## Collections: `HashMap`, `HashSet`, `VecDeque`
The Book (ch. 8) presents the standard collections. `HashMap<K, V>` finds a
value by its key in constant time (the workspace index, by `DocumentId`),
like a Blueprint Map or a Python `dict`. `HashSet` is a set of unique keys
(the pages unfolded in the sidebar). `VecDeque` is a list that is cheap to
grow at both ends (the most recently used pages).
→ [Book ch. 8](https://doc.rust-lang.org/book/ch08-00-common-collections.html)

## `impl Into<String>`
"Any type that can turn into a `String`". `Block::new(kind, "text")` and
`Block::new(kind, my_string)` both work.

## Closures and `move`
Anonymous functions: `|b| b.kind == BlockKind::Numbered`. A `move` closure
takes ownership of the variables it uses, needed when it runs later (GPUI
calls our paint closures after `render` has returned).

A function can take a closure as a parameter: `edit: impl FnOnce(&mut Page)
-> R` means "a closure that receives the page, runs once, and returns an
`R`". `Workspace::edit_page` lends the page to the closure, then updates
the index: the caller can't forget that second step. JavaScript callbacks
work the same way (`array.map(x => …)`).
→ [Book ch. 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html)

A named function can be passed the same way, as a value: the editor's
`delete_backward(deletion_start: impl Fn(&str, usize) -> usize, …)` gets
`previous_boundary` for Backspace, `previous_word_start` for Option+Backspace
and the closure `|_, _| 0` for Cmd+Backspace. One function, three keys. `Fn`
(may run many times) is the most flexible of the three closure traits;
`FnOnce` (runs once) accepts the most closures.
→ [Book ch. 20.4](https://doc.rust-lang.org/book/ch20-04-advanced-functions-and-closures.html)

## Lifetimes: `<'workspace>`
A reference (`&Page`) must never outlive what it points to. Usually the
compiler checks it alone; a `struct` holding references must name how long
they live. `StoreChanges<'workspace>` holds `&'workspace Page`: references
to pages owned by the workspace, valid only while the workspace is not
changed. The changes are built, handed to the store, and dropped, all
inside `save_changes`: no copy of the pages is made. The name after the `'`
is free; we name it after what it borrows from.
→ [Book ch. 10.3](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html)

## `Drop`: code that runs when a value goes away
When a value's owner ends (the end of a block, a replaced field), Rust
*drops* it, and a type can run code at that moment by implementing `Drop`.
`#[derive(ZeroizeOnDrop)]` (from `zeroize`) writes such code for
`WorkspaceKey`: its 32 bytes are overwritten with zeros when it is dropped,
so the key doesn't linger in memory. `Zeroizing<String>` does the same for
the typed recovery phrase. Ownership tells exactly when this happens: no
garbage collector, no "maybe later".
→ [Book ch. 15.3](https://doc.rust-lang.org/book/ch15-03-drop.html)

**In which order.** The Book shows that variables are dropped in the
reverse order they were created. The fields of a struct go the other way:
in the order they are declared, *after* the struct's own `drop` (if it has
one). [Reference: destructors](https://doc.rust-lang.org/reference/destructors.html).
It mattered for crash safety (ADR 0026): `SqlitePageStore` declared its
database connection before the image reader's, so the reader's connection
closed last and left `workspace.db-wal` behind. Its `impl Drop` now closes
the reader first. Like the order of "Event Destroyed" in Blueprints, but
written down by the language.

## `std::mem::replace`
Puts a new value in a variable and hands back the old one, in one move:
`mem::replace(&mut self.root_documents, older_list)` restores the list kept
by undo *and* returns the current one for redo, with no copy. Rust doesn't
allow leaving a field empty even for an instant; `replace` (and `take`, which
leaves the default value) are the way to swap values out of a `&mut`.
→ [std::mem::replace](https://doc.rust-lang.org/std/mem/fn.replace.html)

## Iterators
Chains like `blocks.iter().rev().take_while(…).count()` process sequences
lazily and are as fast as hand-written loops.
→ [Book ch. 13.2](https://doc.rust-lang.org/book/ch13-02-iterators.html)

### Joining iterators: `chain`, `filter_map`, `skip`
`a.chain(b)` walks `a`, then `b`, as one iterator; `filter_map` keeps only
the `Some` results of a closure (here, the properties that still exist);
`skip(1)` drops the first item. `DataSource::ordered_properties` chains
the title, the view's saved order, then the properties it left out, and
returns the whole as `impl Iterator`: nothing is copied until the caller
loops. Like a Python generator pipeline.

## `Rc<RefCell<T>>`
`Rc` = several owners of one value. `RefCell` = permission to modify it
through a shared reference, checked at runtime. Used once, for the layouts
shared between the editor and its paint closures.
→ [Book ch. 15](https://doc.rust-lang.org/book/ch15-00-smart-pointers.html)

## Macros
Names ending with `!` (`vec![…]`, `format!(…)`, `actions!(…)`) are macros:
code that generates code at compile time. `concat!("01", "00")` glues
pieces of text into one, at compile time: the saved bytes of a known page
are written piece by piece with a comment on each (`storage/format.rs`).

## Tests
Functions marked `#[test]` inside a `#[cfg(test)] mod tests` block, run by
`cargo test`. `assert_eq!(a, b)` fails the test if `a != b`. Files in a
crate's `tests/` folder are integration tests: each is compiled as a separate
program that can only use the crate's public API. See section 5.
→ [Book ch. 11](https://doc.rust-lang.org/book/ch11-00-testing.html)

## Dev-dependencies
Libraries listed under `[dev-dependencies]` in a `Cargo.toml` are only
compiled for tests (like `proptest`). They never end up in the app.

## Attributes on a field: `#[serde(skip)]`
Lines starting with `#[…]` above an item are attributes: instructions for
the compiler or for a `derive`. `#[serde(skip)]` on `Page::properties`
tells serde to leave that field out when a page is turned into bytes: the
values are saved in their own table, so a database can read them without
reading the blocks. On reading, the field gets its `Default` (no values),
and the store fills it from its table. It's the Rust version of marking a
Blueprint variable "Transient".
→ [serde: field attributes](https://serde.rs/field-attrs.html), [Book ch. 5.2 (derive)](https://doc.rust-lang.org/book/ch05-02-example-structs.html#adding-useful-functionality-with-derived-traits)

## Borrowing `self` twice: `self.report(self.workspace.edit(…))`
A method call `self.report(…)` borrows `self` (all of the editor) for the
duration of the call, and the argument `self.workspace.edit_database(…)`
needs `self.workspace` *mutably* at the same time: Rust refuses, because
nobody may read something while someone else changes it (E0502). The fix
in `property_menu.rs`: `report` doesn't need the editor, so it became a
free function, `report(self.workspace.edit_database(…))`, and only the
workspace is borrowed. In Blueprint terms: you can't hold a "read" pin and
a "write" pin on the same variable in one node.
→ [Book ch. 4.2](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)

## Closures as parameters: `edit_database(db, |database, rows| …)`
`Workspace::edit_database` takes a closure (an anonymous function, like
`(database, rows) => …` in JavaScript) of type
`impl FnOnce(&mut Database, &mut [PagePropertiesValues]) -> Result<R, _>`:
the workspace prepares the database and its rows, calls the closure once
(`FnOnce`), then saves what changed. One function serves every change
(rename, retype, duplicate…) instead of one wrapper each.
→ [Book ch. 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html)

## Converting a type: `impl From<A> for B`
The `From` trait says how to build one type from another. Format 3 briefly
kept a copy of the blocks as older versions saved them (`BlockVersion2`), with
`impl From<BlockVersion2> for Block` turning an old block into today's (depth
0, toggles open). Implementing `From` also gives `.into()` for free:
`old.kind.into()`. In Blueprint terms: a conversion node between two struct
types, written once and used everywhere. It was removed by ADR 0009 (no
migrations before the first release); conversions of this kind come back
after the first release.
→ [Book ch. 10.2 (traits)](https://doc.rust-lang.org/book/ch10-02-traits.html), [`From`](https://doc.rust-lang.org/std/convert/trait.From.html)

## Ranges: `Range<usize>`
`1..4` is a value of type `Range<usize>`: the numbers from 1 up to 4,
**4 excluded** (`1..=4` includes it). The Book shows them in `for` loops; they
are also ordinary values that functions take and return. A block selection
is one (`Page::group_between` returns `1..4`: blocks 1, 2 and 3), with
methods such as `contains(&index)`, `is_empty()` and `len()`, and
`blocks[range]` gives those blocks as a slice. In Python terms it is
`range(1, 4)`; in Blueprint, the "first index / last index" pair of a For
Loop node, but packed in one value.
→ [Book ch. 3.5](https://doc.rust-lang.org/book/ch03-05-control-flow.html#looping-through-a-collection-with-for), [`Range`](https://doc.rust-lang.org/std/ops/struct.Range.html)

## Subtracting without going below zero: `saturating_sub`
A `usize` (an index, a depth) can't be negative: `2 - 3` on `usize` panics in
debug builds. `a.saturating_sub(b)` gives `a - b`, or 0 when `b` is bigger:
it "saturates" at the type's limit instead of overflowing. `groups.rs` uses it
to shift a moved group's depths (`(shallowest + new_depth).saturating_sub(old_depth)`).
In Python or JavaScript, numbers just go negative; the closest is
`max(0, a - b)`. Its cousins: `checked_sub` (gives `None` instead) and
`wrapping_sub` (wraps around, rarely wanted).
→ [Book ch. 3.2 (integer overflow)](https://doc.rust-lang.org/book/ch03-02-data-types.html#integer-overflow), [`usize::saturating_sub`](https://doc.rust-lang.org/std/primitive.usize.html#method.saturating_sub)

## Using part of an iterator, then the rest: `by_ref()`
An iterator is consumed as it is read: `lines.take_while(…)` would take
`lines` for itself. `lines.by_ref().take_while(…)` borrows it instead, so
the loop reading the Markdown goes on with the lines after the code fence
(`markdown.rs`). In Python, it is like passing the same iterator object to
`itertools.takewhile`, then continuing with it; in Blueprint, a loop that
another loop resumes from the same index.
→ [Book ch. 13.2 (iterators)](https://doc.rust-lang.org/book/ch13-02-iterators.html), [`Iterator::by_ref`](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.by_ref)

## Why a float has no `max` through `Ord`: `FontWeight(f32)`
`f32` and `f64` are only *partially* ordered (`PartialOrd`): `NaN` ("not a
number") is neither smaller nor bigger than anything. So they don't
implement `Ord`, and the generic `Ord::max` doesn't work on a type wrapping
one, such as GPUI's `FontWeight(pub f32)`. `f32` has its own `max` method,
which ignores `NaN`: `FontWeight(weight.0.max(FontWeight::BOLD.0))` takes the
heavier of two weights (a bold heading stays at least bold). In Python or
JavaScript, `max()` just compares; Rust makes the `NaN` case visible in the
types.
→ [Book ch. 10.2 (traits)](https://doc.rust-lang.org/book/ch10-02-traits.html), [`f32::max`](https://doc.rust-lang.org/std/primitive.f32.html#method.max), [`Ord`](https://doc.rust-lang.org/std/cmp/trait.Ord.html)

## Testing an `Option` in one call: `is_none_or`
`Option::is_none_or(test)` is `true` when there is no value, or when the
value passes the test; `is_some_and(test)` is its opposite twin (a value,
and it passes). The `@` menu uses it on the character before the `@`:
`text[..at].chars().next_back().is_none_or(char::is_whitespace)` reads
"nothing before it, or a space". Passing `char::is_whitespace` itself (a
function name, no `|c| …`) works because a function is a value too. In
Python, `prev is None or prev.isspace()`; in JavaScript,
`prev === undefined || /\s/.test(prev)`.
→ [Book ch. 6.1 (`Option`)](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values), [`Option::is_none_or`](https://doc.rust-lang.org/std/option/enum.Option.html#method.is_none_or)

## Returning an iterator that borrows `self`: `impl Iterator<Item = T> + '_`
A method can hand back an iterator instead of building a `Vec`:
`fn mention_ranges(&self) -> impl Iterator<Item = (Range<usize>, DocumentId)> + '_`.
`impl Iterator` says "some iterator type, the compiler knows which"
(iterator types are long to write). The `'_` is a *lifetime*: the iterator
reads `self`'s list as it goes, so it must not outlive `self`; `'_` tells
the compiler to tie the two together, and it then refuses code that would
keep the iterator after `self` is gone. Like a Python generator
(`yield`) walking a list it doesn't own.
→ [Book ch. 10.3 (lifetimes)](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html), [Book ch. 13.2 (iterators)](https://doc.rust-lang.org/book/ch13-02-iterators.html)

## A check only in development builds: `debug_assert!`
`assert!(condition)` stops the program (a *panic*) when the condition is
false, in every build. `debug_assert!(condition)` does the same, but only
in debug builds (`cargo run`, `cargo test`); a release build leaves it out,
so it costs nothing there. Use it for a promise between our own functions
that the tests should catch if it is ever broken:
`insert_inline_object` starts with `debug_assert!(style.is_inline_object())`,
since only `insert_mention` and the equation functions call it. A rule that
depends on the user's data is checked with an `if` or a `Result` instead.
Python's `assert` is close (skipped with `python -O`); in Blueprints, a
"Print String" that only shows in development builds.
→ [Book ch. 9.3 (to panic or not)](https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html), [`debug_assert!`](https://doc.rust-lang.org/std/macro.debug_assert.html)

## Writing a value as text: `impl fmt::Display`
A type that implements the `Display` trait can be written with `{}` in
`format!` and gets `.to_string()` for free. `CalendarDate` implements it to
write itself `2026-12-25` (or `2026-12-25 17:00`): one `fmt` function that
writes into a `Formatter`, here with `write!(formatter, "{:04}-{:02}-{:02}", …)`
(`{:02}` pads with zeros to two digits). `Debug` (`{:?}`, from `derive`) is
for developers; `Display` is the form meant for people or files, and Rust
never derives it, since only we know what it should look like. Python's
`__str__`; JavaScript's `toString()`.
→ [Book ch. 10.2 (traits)](https://doc.rust-lang.org/book/ch10-02-traits.html), [`std::fmt::Display`](https://doc.rust-lang.org/std/fmt/trait.Display.html)

## Matching the shape of a list: slice patterns `[first, second, rest @ ..]`
`match` can look inside a slice: `["tomorrow"]` matches a list of exactly
that one word, `["next", weekday]` two words the first being `"next"` (and
names the second `weekday`), `[first, second, year @ ..]` two words or
more, the rest named `year`. `CalendarDate::parse` reads the typed words
this way: each arm is one form of date, readable at a glance. A guard
(`if year.len() <= 1`) narrows an arm further. Python 3.10's `match` does
the same (`case ["next", weekday]:`); in JavaScript, array destructuring
(`const [first, second, ...rest] = words`) without the matching.
→ [Book ch. 19.3 (pattern syntax)](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html), [Reference: slice patterns](https://doc.rust-lang.org/reference/patterns.html#slice-patterns)

## A copy with one field changed: `Self { time, ..self }`
The *struct update syntax* builds a new value from an existing one: the
fields named are new, `..self` copies all the others.
`CalendarDate::with_time` is `Self { time, ..self }`: the same day, another
time. JavaScript's `{ ...date, time }`; Python's
`dataclasses.replace(date, time=time)`.
→ [Book ch. 5.1 (struct update syntax)](https://doc.rust-lang.org/book/ch05-01-defining-structs.html#creating-instances-from-other-instances-with-struct-update-syntax)

## An enum with a default value: `#[default]` and named fields
`Actor` (who made a change) is an enum whose variants differ: `User` and
`Import` carry nothing, `Agent { name: String }` carries a named field. The
Book (ch. 6) shows variants holding data; the named-field form reads like a
small struct inside the variant. Because `User` is what we want almost
everywhere, `#[derive(Default)]` plus `#[default]` on that variant makes
`Actor::default()` return it, with no `impl` to write (this works on an enum
only when it marks exactly one unit variant). Like a Blueprint enum
variable whose default entry is already selected. A value holding a `String`
is not `Copy`: it is cloned (`.clone()`) when a second owner needs it, as in
`step.actor.clone()`.
→ [Book ch. 6.1](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html), [`derive(Default)` on enums](https://doc.rust-lang.org/std/default/trait.Default.html#derivable)

## A starting value: `impl Default`
The `Default` trait gives a type its starting value, through
`Type::default()`. `WorkspaceSettings` implements it by hand (reminders at
8:00 AM), so a new workspace, or one whose settings were never saved,
gets `store.load_settings()?.unwrap_or_default()`: `unwrap_or_default`
takes the value inside an `Option`, or the default when there is none.
`derive(Default)` writes it automatically when every field's own default
(0, empty, `None`) is the right one; here it isn't. Like a constructor
without arguments in JavaScript or Python, or a Blueprint variable's
default value.
→ [`std::default::Default`](https://doc.rust-lang.org/std/default/trait.Default.html), [Book ch. 10.2 (traits)](https://doc.rust-lang.org/book/ch10-02-traits.html)

## Swapping `Option` and `Result`: `transpose`
Reading the settings gives "maybe saved bytes" (`Option<Vec<u8>>`), and
decoding them can fail (`Result`). Mapping the decoding over the option
gives `Option<Result<Settings, Error>>`; `.transpose()` turns it into
`Result<Option<Settings>, Error>`, so `?` can pass the error on and keep
"nothing saved" (`Ok(None)`) apart from "damaged" (`Err`). In Python you
would write the `if bytes is None: … try: …` by hand.
→ [`Option::transpose`](https://doc.rust-lang.org/std/option/enum.Option.html#method.transpose), [Book ch. 9.2 (`?`)](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)

## A value built once, on first use: `LazyLock`
The sidebar's paper texture is one image shared by the whole app. A
`static` value must normally be known when compiling; `LazyLock` holds the
code that builds it, runs it the first time the value is read, and then
always gives back the same value, safely across threads. Like a module-level
variable filled by a memoized function in Python, or a Blueprint variable
set once by a "Do Once" node.
→ [`std::sync::LazyLock`](https://doc.rust-lang.org/std/sync/struct.LazyLock.html), [Book ch. 20.1 (static variables)](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#accessing-or-modifying-a-mutable-static-variable)

## A small reusable UI component: `RenderOnce` and `#[derive(IntoElement)]`
GPUI draws anything that is an *element*. A plain type becomes one by
implementing the `RenderOnce` trait (a `render` that takes the value and
returns elements) and deriving `IntoElement`. `DisplayedIcon` does this: it
is an emoji or a symbol, and every list can write `.child(displayed_icon(info))`
without caring which. "Once" because `render` consumes the value: it is
rebuilt at each frame and keeps no state. A stateless React component, or a
small Blueprint widget with only input pins.
→ [Book ch. 10.2 (traits)](https://doc.rust-lang.org/book/ch10-02-traits.html), [Book ch. 20.5 (macros, for `derive`)](https://doc.rust-lang.org/book/ch20-05-macros.html)

## Writing repetitive code once: `macro_rules!`
A declarative macro takes a pattern and writes code at compile time.
`page_symbols!("airplane", "book", …)` repeats one template for each name
(`$( … ),*`), building its asset path and `include_bytes!` from the name with
`concat!`. A plain function can't do this: `include_bytes!` needs its path
when compiling. A macro is justified here because a mistyped icon name then
fails the build instead of showing nothing in the app.
→ [Book ch. 20.5 (macros)](https://doc.rust-lang.org/book/ch20-05-macros.html)

## Computing something once: `OnceLock`
A `static OnceLock<T>` is a global that starts empty and is filled by the
first call to `get_or_init`; every later call gets the same value. The icon
search reads its keyword files this way: parsing about 1,900 lines once,
not at each key press. It stays safe if two threads ask at the same time.
Python's `@functools.cache` on a function without arguments, or a lazily
created singleton in JavaScript.
→ [`std::sync::OnceLock`](https://doc.rust-lang.org/std/sync/struct.OnceLock.html), [Book ch. 16 (shared state)](https://doc.rust-lang.org/book/ch16-03-shared-state.html)

## Cancelling by letting go: a GPUI `Task`
`cx.spawn(async move |editor, cx| { … })` starts work that continues later
and returns a `Task`. As long as someone keeps the `Task`, it runs; when it is
dropped, it is cancelled. The sidebar's drag keeps one in `unfold_timer`:
moving to another row replaces it, so the old timer simply stops, with no
"cancel" call to forget. In JavaScript you would keep a `setTimeout` id and
call `clearTimeout`; in Blueprints, clear a timer handle.

`edge_scroll` does the same with a `Task` that loops (wait 16 ms, take one
step): releasing the mouse button sets the field to `None`, which drops the
task and so stops the loop, like a Blueprint Timer cleared by its handle.

→ [Book ch. 17 (async)](https://doc.rust-lang.org/book/ch17-00-async-await.html), [Book ch. 15.3 (`Drop`)](https://doc.rust-lang.org/book/ch15-03-drop.html)

## Sharing read-only data cheaply: `Arc<[u8]>`
`Arc` ("atomically reference counted") holds a value on the heap and counts
who uses it; `.clone()` only adds one to the count, it doesn't copy the
value, and the value is freed when the last user lets go. A cover image is
kept as `Arc<[u8]>`: the workspace, the save and the editor all hold the
same bytes, which never change. `Rc` (see `Rc<RefCell<T>>`) does the same on
one thread; `Arc` also works across threads, which GPUI's images need.
Like a shared, immutable object in JavaScript, minus the garbage collector.
→ [Book ch. 15.4 (`Rc`)](https://doc.rust-lang.org/book/ch15-04-rc.html), [Book ch. 16.3 (`Arc`)](https://doc.rust-lang.org/book/ch16-03-shared-state.html#atomic-reference-counting-with-arct)

## Code for one system only: `#[cfg(target_os = "macos")]`
`#[cfg(…)]` keeps or drops an item when compiling, depending on a
condition. The cover's HEIC conversion has two versions of
`convert_heic_to_jpeg`: one with `#[cfg(target_os = "macos")]` calls macOS's
`sips` tool, the other with `#[cfg(not(target_os = "macos"))]` says it isn't
possible yet. Each build contains only one, so the Linux build never refers
to a macOS tool. Like `#if` in C, or a platform switch in Blueprints.

`#[cfg]` also works on a single statement or a struct field. GPUI only
offers `window.set_traffic_light_position(…)` on macOS, so the editor's call
and its `window_buttons_position` field both carry
`#[cfg(target_os = "macos")]`: on Linux they don't exist at all.

Don't confuse it with the `cfg!(…)` macro, which only gives `true` or
`false`: `if cfg!(target_os = "macos") { … } else { … }` (the keyboard
shortcut names) compiles **both** branches on every system, so it can't call
something that exists on one system only.

`#[cfg_attr(condition, attribute)]` adds an attribute only when the
condition holds. `theme::COVER_BLUR_SOURCE_SIZE` is only used by macOS code
for now, so it carries
`#[cfg_attr(not(target_os = "macos"), allow(dead_code))]`: no "never used"
warning on Linux, while macOS still warns if it ever goes unused.
→ [Reference: conditional compilation](https://doc.rust-lang.org/reference/conditional-compilation.html)

## `option_env!` (a value read when compiling)

`option_env!("NAME")` reads an environment variable **while the app is
compiled**, not while it runs: it gives `Some("…")` if the variable was
set for the compiler, `None` otherwise, and that value is written into
the program. Cargo compiles again when the variable changes.
`env!("NAME")` is the same but refuses to compile without the variable.

`startup::OFFICIAL_BUILD` is
`option_env!("ATELIER_OFFICIAL_BUILD").is_some()`: only the release
workflow sets the variable, so only its builds use the "Atelier" data
folder. A `const` like this one is computed once, when compiling;
`const { assert!(…) }` even checks it there. In JavaScript, it is the
`process.env.NODE_ENV` a bundler replaces by its value; in Unreal, a
setting of the packaging, fixed in the shipped game.
→ [Book ch. 20.5 (macros)](https://doc.rust-lang.org/book/ch20-05-macros.html) ·
[`option_env!`](https://doc.rust-lang.org/std/macro.option_env.html)

## A value only when a condition holds: `condition.then_some(value)`
`bool::then_some` turns a `bool` into an `Option`: `Some(value)` when it is
`true`, `None` otherwise. `self.name_changed.then_some(self.name.as_str())`
hands the store the workspace's name only when it changed. Python's
`value if condition else None`, in one call. Its sibling `then(|| …)` takes
a closure, for a value that costs something to build.
→ [`bool::then_some`](https://doc.rust-lang.org/std/primitive.bool.html#method.then_some),
[Book ch. 6.1](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values)
(`Option`)

## Testing one variant of an enum: `matches!`
`matches!(value, Pattern)` is `true` when `value` fits the pattern, the
`match` of the Book reduced to a yes or no:
`matches!(palette.purpose, PalettePurpose::MovePage(_))` asks "is the
palette moving a page?" whatever the page. Like `isinstance` in Python, but
for an enum's variant. It is a macro from the standard library.
→ [`matches!`](https://doc.rust-lang.org/std/macro.matches.html),
[Book ch. 6.2](https://doc.rust-lang.org/book/ch06-02-match.html)

## Changing the data inside a variant: `if let … = &mut value`
To change a field carried by one variant, borrow the value mutably and
match the variant: `if let Some(PageCover::Image { vertical_position, .. })
= &mut page.cover { *vertical_position = 40; }`. Inside the arm,
`vertical_position` is a `&mut u8` pointing into the page, so `*` writes
through it; `..` skips the other fields. Any other variant (a pattern
cover) is simply left alone. Like Python's `if isinstance(cover, Image):
cover.vertical_position = 40`, but checked by the compiler.
→ [Book ch. 6.3 (`if let`)](https://doc.rust-lang.org/book/ch06-03-if-let.html),
[Book ch. 18.3 (pattern syntax)](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html)

## Why a function returns `AnyElement` instead of `impl IntoElement`
`-> impl IntoElement` hides the exact type returned (Book ch. 10.2,
"Returning Types That Implement Traits"). Since Rust 2024, that hidden type
is assumed to keep **every borrow passed to the function**, such as
`cx: &mut Context`. Built once, that is fine; built in a loop
(`.map(|tab| self.render_tab(tab, cx))`), each element would keep `cx`
borrowed while the next one needs it, and the compiler refuses. Returning
`AnyElement`, a type that holds no borrow, ends each borrow at once. In JS
terms: the element is "detached" from the context that built it.
→ [Book ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html#returning-types-that-implement-traits),
[Edition Guide: `impl Trait` capture rules](https://doc.rust-lang.org/edition-guide/rust-2024/rpit-lifetime-capture.html)

## Composition instead of inheritance: `Database { source, views }`
Rust has no inheritance: a struct reuses another by **containing** it and
calling it (*delegation*). `Database` holds a `DataSource` (properties and
rows) next to its views; `database.source()` lends the data read-only,
`database.source_mut()` lends it to change it. The changes that would leave
the views wrong (removing a property, changing its type, removing an
option) are not offered by `DataSource` outside its module (`pub(super)`):
they are methods of `Database`, which changes the source, then tidies its
views. The type system keeps the rule, not a comment. In Blueprint terms:
an actor (`Database`) owning a component (`DataSource`) and exposing only
some of its functions. `Deref` is not used to hide the `.source()`: the
[API Guidelines](https://rust-lang.github.io/api-guidelines/predictability.html#c-deref)
keep it for smart pointers.
→ [Book ch. 18.1](https://doc.rust-lang.org/book/ch18-01-what-is-oo.html)

## Lending two fields of one struct at once: `ViewsEditor { source, views }`
`Database::views_mut` lends its `source` read-only **and** its `views`
writable, at the same time: `ViewsEditor { source: &self.source, views:
&mut self.views }`. Rust allows it because the borrows touch **different
fields** (the Book calls the rule "one writer or many readers" per
value; two fields are two values). Lending the whole `&mut self` and
`&self` together would be refused. The editor then lives only as long as
both borrows (`<'a>`), and the same editor works on a block's views with
its database's source: `ViewsEditor::new(&source, &mut block.views)`. In
Blueprint terms: a node that gets two references for one call, one it may
change and one it may only read.

The same rule lets the editor keep the page on screen in a field of its
own, `self.pane` (ADR 0048): `self.pane.caret` can change while
`self.workspace` is read, two fields again. A *method* that borrows all
of `&mut self` would block both: that is why the editor's state is split
along fields, not hidden behind getters.
→ [Book ch. 4.2](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html),
[ch. 10.3](https://doc.rust-lang.org/book/ch10-03-lifetime-syntax.html#lifetime-annotations-in-struct-definitions)

## One trait for several: `trait ArchiveSource: Read + Seek {}`
An archive can be read from a file on disk or from bytes in memory: both
can be read (`Read`) and jumped around in (`Seek`). `ExportFiles` keeps
them in one list, as `Box<dyn ArchiveSource>`; but a trait object can only
name **one** trait, so `ArchiveSource` gathers the two: it *requires*
`Read` and `Seek` (a **supertrait**, Book ch. 20.2) and adds nothing.
`impl<Source: Read + Seek> ArchiveSource for Source {}` then gives it to
every type that already has both (a **blanket implementation**, Book
ch. 10.2): `File` and `Cursor<Vec<u8>>` qualify without writing anything
for them. In Blueprint terms: an interface that is only "has both of these
interfaces", that every fitting actor gets automatically.
→ [Book ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html#using-trait-bounds-to-conditionally-implement-methods),
[ch. 20.2](https://doc.rust-lang.org/book/ch20-02-advanced-traits.html#using-supertraits-to-require-one-traits-functionality-within-another-trait)

## Several conditions with patterns: `if let … && let …` (let chains)
Since Rust 2024, one `if` can chain patterns and plain conditions with
`&&`: `if value.name() == "time" && let Some(date) = value.attr("datetime").and_then(date_of) { … }`
runs only when the element is a `time` **and** its `datetime` reads as a
date, with `date` usable inside. Before, it took two nested `if`s. The
import's HTML reader uses it to recognise an element and pull a value out
of it in one test. In JS terms: `if (tag === "time" && (date = parse(attr)))`,
but the compiler checks that `date` exists wherever it is used.
→ [Book ch. 6.3](https://doc.rust-lang.org/book/ch06-03-if-let.html),
[Reference: `if` expressions](https://doc.rust-lang.org/reference/expressions/if-expr.html)

## Returning a closure: `impl Fn(&A, &mut Window, &mut App) + 'static`

The Book, [ch. 13.1, "Closures"](https://doc.rust-lang.org/book/ch13-01-closures.html),
and [ch. 10.2, "Returning Types That Implement Traits"](https://doc.rust-lang.org/book/ch10-02-traits.html#returning-types-that-implement-traits):
every closure has its own type, which can't be written down, so a
function returning one says only what it can do: `impl Fn(…)`. `'static`
means it borrows nothing short-lived, so GPUI may keep it as long as it
likes.

In Atelier: `Editor::page_action` wraps a page key's handler in a closure
that first checks `keys_go_to_page()`. Like a Blueprint macro that adds a
"Branch" in front of an event, without touching the event itself.


## Sharing a flag between threads: `Arc<AtomicBool>`

The Book, [ch. 16.3, "Shared-State Concurrency"](https://doc.rust-lang.org/book/ch16-03-shared-state.html),
shares data between threads with `Arc<Mutex<T>>` and mentions the atomic
types for simple values: an `AtomicBool` is a `bool` several threads (or
owners) can read and change without a lock, with `load` and `store`; the
`Ordering::SeqCst` argument asks for the simplest, strictest behaviour.

In Atelier: the crash tests' `FailingStore` holds an `Arc<AtomicBool>` the
test also keeps, to make the store's saves fail ("disk full") and work
again. A Python `threading.Event`, or a shared variable two Blueprints both
point to.

## Starting a process: `std::process::Command`

Not in the Book: see [`std::process`](https://doc.rust-lang.org/std/process/index.html).
`Command::new(program).args(…).env(…).stdout(Stdio::piped()).spawn()`
starts another program and gives a `Child`, whose output can be read line
by line; `child.kill()` stops it at once (SIGKILL on macOS and Linux:
nothing of it runs any more), `child.wait()` waits for its end.

In Atelier: `tests/crash.rs` starts the test program itself again, kills
it in the middle of a save, and checks what it left. Like
`subprocess.Popen` in Python, or `child_process.spawn` in Node.

## An iterator from a closure: `std::iter::from_fn` and `peekable()`

The Book ([ch. 13.2](https://doc.rust-lang.org/book/ch13-02-iterators.html))
shows that an iterator is anything with a `next` method returning
`Option<Item>`: `Some` for each value, `None` at the end. Writing a whole
`struct` and `impl Iterator` for a one-off sequence is long;
[`std::iter::from_fn(closure)`](https://doc.rust-lang.org/std/iter/fn.from_fn.html)
makes an iterator whose `next` is the closure. `peekable()` wraps an
iterator so `peek()` can look at the next value without taking it.

In Atelier: `words_in` (core, `search` module) walks the characters of a
text, peeks to skip separators, and gives each word with where it is. Like
a Python generator function (`yield` in a loop), written as a closure.

## Benchmarks: `[[bench]]` and `harness = false`

Not in the Book: see the
[Cargo book](https://doc.rust-lang.org/cargo/reference/cargo-targets.html#benchmarks).
Files in `benches/` are compiled in release mode by `cargo bench`. With
`harness = false` in `Cargo.toml`, the file brings its own `main`: here
criterion's `criterion_main!`, which runs each measured closure many times
and reports the time with its spread.

In Atelier: `atelier-core/benches/search.rs` searches a workspace of 5,000
saved pages (2 to 6 ms) and measures a save with its re-indexing (0.1 ms).
Like `timeit` in Python, with statistics.


## Replacing part of a list: `Vec::splice`
`blocks.splice(range, new_items)` removes the items of `range`, puts
`new_items` in their place (any number of them), and returns the removed
items as an iterator. One call does "cut these blocks out and put one block
in their place", like `Array.prototype.splice` in JavaScript, which also
returns what it removed. The returned iterator must be used (here,
`.collect()` into a `Vec`): the change finishes when it is dropped.

In Atelier: `Page::take_group_into_page_block` ("Collapse to page") swaps
the selected blocks for the new page's block and keeps them for the new
page. `std::mem::take` (see `std::mem::replace` above) does the same for a
whole field: `mem::take(&mut view.selected_cards)` hands over the selected
cards and leaves an empty list behind.
→ [`Vec::splice`](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.splice), [Book ch. 8.1 (vectors)](https://doc.rust-lang.org/book/ch08-01-vectors.html)


## A constant that belongs to a type: `const ALL: [Self; 3]`
The Book (ch. 3.1) shows constants: a name bound to a value known when
compiling, written in capitals, with its type always spelled out. Declared
inside an `impl` block, a constant belongs to the type, like a method, and
is reached with the type's name: `CardMenuLine::ALL`. Like a `static`
class attribute in Python or JavaScript, or a constant variable of a
Blueprint class, except that it can never change.

In Atelier: `CardMenuLine::ALL` lists the cards' menu lines from the top,
so `next` finds the line below or above by its index, and `%` (the
remainder) wraps from the last line back to the first.
→ [Book ch. 3.1 (constants)](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html#constants), [Reference (associated constants)](https://doc.rust-lang.org/reference/items/associated-items.html#associated-constants)


## All or none: `collect::<Option<Vec<_>>>()`
The Book (ch. 13.2) shows `collect` turning an iterator into a collection.
The type asked for decides what it builds: an iterator of `Option` values
can be collected into **one** `Option<Vec<…>>`, which is `Some(list)` when
every item was `Some`, and `None` as soon as one is `None` (it stops
there). `Result` works the same way, stopping at the first error. Like
`array.every(...)` and `array.map(...)` done in one pass in JavaScript.

In Atelier: `start_block_drag` turns the dragged blocks into their linked
documents; one block that isn't a page block (no linked document) makes the
whole group `None`, and `unwrap_or_default()` turns that into an empty
list: the group can't leave the page.
→ [Book ch. 13.2 (`collect`)](https://doc.rust-lang.org/book/ch13-02-iterators.html#methods-that-produce-other-iterators), [`Option` implements `FromIterator`](https://doc.rust-lang.org/std/option/enum.Option.html#impl-FromIterator%3COption%3CA%3E%3E-for-Option%3CV%3E)


## Newest first: `sort_by_key(|item| Reverse(item.date))`
The Book (ch. 13.1) shows `sort_by_key`: a list sorted by what a closure
returns for each item. `std::cmp::Reverse` wraps a value so that it
compares the other way round: sorting by `Reverse(date)` puts the latest
date first. Like `items.sort((a, b) => b.date - a.date)` in JavaScript, or
`sorted(items, key=..., reverse=True)` in Python. Clippy prefers it to
`sort_by(|a, b| b.cmp(a))`, which says the same less plainly.

In Atelier: `BackupFolder::list` sorts the backups newest first, and the
rotation (`kept_backups`) walks them from the newest.
→ [Book ch. 13.1 (closures, `sort_by_key`)](https://doc.rust-lang.org/book/ch13-01-closures.html#moving-captured-values-out-of-closures-and-the-fn-traits), [`std::cmp::Reverse`](https://doc.rust-lang.org/std/cmp/struct.Reverse.html)

## A trait with default methods: `MarkdownLinks`
The Book (ch. 10.2) shows that a trait can give a method a body: every
type implementing the trait gets it, and may replace it with its own.
Like a base class method that subclasses may override, or a Blueprint
interface function with a default implementation. A function that takes
`&dyn MarkdownLinks` then works with any of them (a trait object, see
above).

In Atelier: the Markdown writer asks a `MarkdownLinks` what a mention, a
sub-page, an image or a file becomes. The clipboard's version writes
titles and keeps line breaks (the defaults); the export's version writes
relative links, `<br>` and empty lines between blocks.
→ [Book ch. 10.2 (default implementations)](https://doc.rust-lang.org/book/ch10-02-traits.html#default-implementations)

## Work on another thread that gives a result: `background_executor().spawn`
The Book (ch. 16 and 17) shows threads and `async`: work that runs
elsewhere and gives its result later. GPUI's `cx.background_executor().spawn(async move { … })`
runs a block on a thread of its own and returns a `Task` with its
result; `cx.spawn(async move |editor, cx| { let result = task.await; … })`
waits for it without blocking the interface, then updates the editor. The
values the block needs are moved in (`move`), so they must be `Send`
(safe to send to another thread). Like a `Promise` resolved by a Web
Worker, or an async Blueprint node with its "Completed" pin.

In Atelier: `back_up_now` copies the database and prunes the old backups
on a background thread (it reads the whole file), then
`backup_finished` reads the list again on the interface's thread.

When a value isn't `Send`, the compiler refuses to move it to another
thread: a `Workspace` holds its store behind a `dyn PageStore`, which
isn't. So upgrading a workspace is cut in two
(`PendingUpgrade::upgrade`, then `UpgradedWorkspace::open`): the slow
part, made only of values that are `Send`, runs elsewhere; the
`Workspace` is made back on the interface's thread. A test states it
with an empty generic function, `fn can_move_between_threads<T: Send>()
{}`: it only compiles if `T` is `Send`.

A function that takes a value (`self`) and can fail may give the value
back in its error, so the caller can try again:
`Result<UpgradedWorkspace, Box<FailedUpgrade>>`, where `FailedUpgrade`
holds the error and the `PendingUpgrade`. The standard library does the
same with `mpsc::SendError(T)`.
→ [Book ch. 17 (async)](https://doc.rust-lang.org/book/ch17-00-async-await.html), [Book ch. 16.4 (`Send`)](https://doc.rust-lang.org/book/ch16-04-extensible-concurrency-sync-and-send.html)


## A function stored in a field: `fn() -> Box<dyn Action>`
The Book (ch. 20.4) shows function pointers: the type `fn(i32) -> i32`
names any function with that signature, and a value of that type can be
stored and called later like the function itself. A closure that captures
nothing becomes one too: `|| Box::new(Copy)`. Unlike `impl Fn` or
`Box<dyn Fn>`, it needs no generic and no allocation, so it fits in a
table known when compiling. Like storing a function in an object in
JavaScript (`{ action: () => new Copy() }`), or a Blueprint variable
holding a reference to a function.

In Atelier: each line of the command registry (`COMMANDS`, in
`atelier-desktop/src/commands/mod.rs`) keeps `action: fn() -> Box<dyn Action>`,
which makes a new action each time a shortcut is bound.
→ [Book ch. 20.4 (function pointers)](https://doc.rust-lang.org/book/ch20-04-advanced-functions-and-closures.html#function-pointers)

## A function usable when compiling: `const fn`
The Book (ch. 3.1) says a constant must be computed when compiling. A
function marked `const fn` can be called there, so a `const` or a
`static` can be written with it instead of spelling every field. Only
simple code is allowed inside (no allocation, no I/O). Like a pure helper
that a build step runs once to write a table into the program.

In Atelier: `all("secondary-c")`, `mac("alt-left")` and `editor(…)` in the
command registry are `const fn`, so the `static COMMANDS` table stays
short to read.
→ [Book ch. 3.1 (constants)](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html#constants), [Reference (const functions)](https://doc.rust-lang.org/reference/const_eval.html#const-functions)

## Matching two values at once: `match (phase, self.state)`
The Book (ch. 6.2 and 19.3) shows that `match` compares a value with
patterns, and that a pattern can take apart a tuple. Putting two values
in a tuple, `match (a, b)`, lets each arm describe a combination of both,
and `_` stands for "any value". An arm can add a **match guard**,
`if condition`, checked only when the pattern fits. Arms are tried from
top to bottom, so a general arm placed first catches its cases before the
ones below. Like a `switch` on two variables at once in JavaScript, or a
Blueprint "Switch on Enum" for each of two enums, folded into one table.

In Atelier: the swipe's tracker (`SwipeTracker::follow`, in
`atelier-desktop/src/editor/navigation_gestures.rs`) matches
`(phase, self.state)`: fingers leaving end any gesture whatever the state
(`(TouchPhase::Ended | TouchPhase::Cancelled, _)`), and
`(TouchPhase::Moved, _) if moved_content_sideways` gives the gesture to a
table that scrolled. Each row of the "what happens next" table is one arm.
→ [Book ch. 6.2 (`match`)](https://doc.rust-lang.org/book/ch06-02-match.html), [Book ch. 19.3 (match guards)](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html#extra-conditionals-with-match-guards)

## Function pointers: `run: fn(&Transaction<'_>) -> Result<(), StoreError>`
A field can hold a function: its type is `fn(arguments) -> result`, the
plain function pointer the Book describes in "Advanced Functions and
Closures". It can be given a named function or a closure that captures
nothing (`|transaction| record_step(transaction, 9)`), and called with
`(step.run)(&transaction)` (the parentheses say "call the field", not "call
a method named `run`"). Unlike `impl Fn…`, it is a single concrete type, so
a list of them can be a `const`. Like storing a function in an object in
JavaScript (`{ from: 11, run: upgradeFrom11 }`), or a table of Blueprint
function references indexed by version.

In Atelier: each upgrade step (`MigrationStep`, in
`atelier-core/src/storage/migrations/mod.rs`, ADR 0037) is a layout number
and the function that turns that layout into the next; `STEPS` lists them
all, and `upgrade` runs the ones a database needs, in order.
→ [Book ch. 20.4 (function pointers)](https://doc.rust-lang.org/book/ch20-04-advanced-functions-and-closures.html#function-pointers)

## The `expect` lint attribute: `#[expect(dead_code, reason = "…")]`
Says a warning is expected here, with why. Unlike `#[allow(…)]`, which
silences a warning for good, `expect` warns when the warning it waits for
no longer happens: a temporary exception can't outlive its reason.
`cfg_attr(not(test), …)` applies it only outside the tests.

In Atelier: the migrations module expects `dead_code` until opening a
workspace calls `upgrade` (the next step of ADR 0037); once it does, the
compiler asks to remove the attribute.
→ [Rust Reference: lint check attributes](https://doc.rust-lang.org/reference/attributes/diagnostics.html#the-expect-attribute)

## Converting a number: `as`
`(camera.origin.y / pitch).ceil() as i64` turns a float into an integer.
The Book lists `as` among the operators: it converts between primitive
types, explicitly, because Rust never converts numbers on its own. From a
float to an integer it drops the fractional part and saturates at the
integer's limits (no crash, no wrap-around). In Python it is `int(x)`; in
Blueprint, the "Truncate" node. Use it for numbers only; between your own
types, write `From` (see above).
→ [Book, Appendix B](https://doc.rust-lang.org/book/appendix-02-operators.html), [Reference: `as`](https://doc.rust-lang.org/reference/expressions/operator-expr.html#type-cast-expressions)

## A remainder that is never negative: `rem_euclid`
The Book's `%` gives the remainder of a division, keeping the sign of the
left side: `-3 % 2` is `-1`. `(-3_i64).rem_euclid(2)` is `1`, always
between 0 and the divisor. The whiteboard uses it to know whether a dot's
row is even, including left of or above the canvas's origin, where rows
are negative. Python's `%` already behaves like `rem_euclid`; JavaScript's
`%` behaves like Rust's.
→ [Book ch. 3.2, numeric operations](https://doc.rust-lang.org/book/ch03-02-data-types.html#numeric-operations), [`i64::rem_euclid`](https://doc.rust-lang.org/std/primitive.i64.html#method.rem_euclid)

## Counting in a map: `entry(key).or_insert(0)`
`*cards_per_patch.entry(patch).or_insert(0) += 1;` adds one to a patch's
count, starting it at 0 the first time. `entry` finds the key's place in
the `HashMap` once, whether the key is there or not; `or_insert` puts the
starting value there if needed and gives back a mutable reference, which
`*… += 1` changes. In Python it is `counts[patch] = counts.get(patch, 0) + 1`
(or a `Counter`); in Blueprint, a "Find" then an "Add" on a Map.
→ [Book ch. 8.3, updating a value based on the old value](https://doc.rust-lang.org/book/ch08-03-hash-maps.html#updating-a-value-based-on-the-old-value)

## Filling an `Option` on first use: `get_or_insert`
`let started = *glide.started.get_or_insert(now);` keeps the time a glide
started: the first frame stores `now` in the empty `Option`, the next ones
read what is already there. Same idea as `entry().or_insert()`, for an
`Option` instead of a map.
→ [`Option::get_or_insert`](https://doc.rust-lang.org/std/option/enum.Option.html#method.get_or_insert), [Book ch. 6.1, `Option`](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values)

## Calling a C function: `unsafe` and `CString`

The Book, [ch. 20.1, "Unsafe Rust"](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html#using-extern-functions-to-call-external-code),
explains that a function from another language (here C, through the `libc`
crate) can't be checked by Rust's compiler, so calling it needs an
`unsafe { … }` block: the programmer promises what the compiler can't
see, written in a `// SAFETY:` comment. C strings end with a zero byte, so
a path is turned into a
[`CString`](https://doc.rust-lang.org/std/ffi/struct.CString.html) first,
and `.as_ptr()` lends it to C.

In Atelier: `swap` in `updates/install.rs` calls macOS's `renamex_np` to
exchange the installed app and its update in one step; that one line is
the only `unsafe` of the updater. Like Python's `ctypes`, or a Blueprint
node that calls C++ the editor can't check.

## Reading JSON into a struct: `#[derive(Deserialize)]`

Not in the Book: see [serde](https://serde.rs/derive.html). Writing
`#[derive(Deserialize)]` on a struct makes the `serde` crate generate the
code that fills it from data; `serde_json::from_slice(&bytes)` then reads
JSON into it, and fails if a field is missing or of the wrong kind.
Fields the struct doesn't name are skipped.

In Atelier: `Feed` and `FeedDownload` in `updates/feed.rs` are read from
the update feed this way. Like `json.loads` into a dataclass in Python, or
a Blueprint "Struct" filled from a "Data Table" row.

## A closure called at once: `(|| { … })()`

The Book, [ch. 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html),
shows closures as values; writing one and calling it straight away gives
a block where `?` returns from the closure, not from the function. Handy
when something must happen after every outcome.

In Atelier: `download_and_prepare` (`updates/check.rs`) downloads, checks
and prepares inside such a closure, then removes the download whatever the
result. Like an immediately invoked function `(() => { … })()` in
JavaScript.

## Values fixed when the app is compiled: `option_env!` and `const fn`
`env!("NAME")` and `option_env!("NAME")` read an environment variable
**while compiling**, not when the app runs: the value is written into the
program ([`std::option_env`](https://doc.rust-lang.org/std/macro.option_env.html)).
`option_env!` gives an `Option<&str>`, `None` when the variable wasn't
set; Cargo builds again when it changes. A `const` is evaluated while
compiling too, and may call a `const fn`: a function the compiler can run
([The Rust Reference, constant evaluation](https://doc.rust-lang.org/reference/const_eval.html);
[The Book, constants](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html#constants)).
A `panic!` reached while evaluating a `const` stops the build.

In Atelier: `BUILD_KIND` and `APP_VERSION` (`atelier-desktop/src/build_kind.rs`)
come from `ATELIER_OFFICIAL_BUILD` and `ATELIER_CANDIDATE_VERSION`, set by
the release workflow and `scripts/install-candidate.sh`; both set at once
fails the build. Like a constant fixed when a game is packaged (a
Blueprint's default value baked into the build), or a value a JavaScript
bundler replaces in the code (`process.env.NODE_ENV`).

## State shared by the whole app: GPUI's `Global`
A GPUI app can keep one value of a type for the whole app: the type
implements the empty trait `Global` (a marker, like the `Copy` of
[The Book, ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html)),
`cx.set_global(value)` stores it, and `cx.try_global::<T>()` reads it,
`None` before anything was stored. Storing a new value and calling
`cx.refresh_windows()` redraws every window with it.

In Atelier: the theme in use (`ActiveTheme`, `theme/active.rs`) holds the
tint, the appearance and the palette; `theme::palette(cx)` reads it, or a
default palette when none is installed (in tests). Like a variable of the
Game Instance in Unreal: one copy, reachable from every widget that has
the context.

## Copying a value before a closure that outlives the function
A closure that GPUI keeps (`drag_over`, `on_click`, a `canvas`'s paint)
runs later, after the function that built it has returned, so it can't
borrow the function's arguments: the compiler says "borrowed data escapes"
([The Book, ch. 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html),
capturing with `move`). Copy what the closure needs first, then move the
copy in. A closure that runs at once (`.hover(|style| …)`) may borrow.

In Atelier: `let drop_target = theme::palette(cx).drop_target();` then
`.drag_over(move |style, …| style.bg(drop_target))` (`cover_picker.rs`).
A canvas's paint closure gets its own `cx` and reads the palette there.
Like copying a value into a JavaScript closure instead of keeping a
reference to an object that may be gone when it runs.

## Taking a struct apart: `let CellPlace { number, owner, row } = place;`

The Book shows that a pattern can **destructure** a struct: on the left
of `let`, the struct's name and its fields bind each field to a variable
in one line ([Destructuring Structs](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html#destructuring-structs)).
`number: cell_number` gives a field another name; `..` skips the fields
you don't need. The compiler checks that every field is named (or
skipped with `..`), so adding a field later points at every place that
takes the struct apart.

A small `Copy` struct like this one is also a way to keep a function
under Clippy's limit of seven parameters: values that travel together
(a cell's number, its table, its row) become one parameter with a name.
`#[derive(Clone, Copy)]` lets it be copied like a number instead of
moved ([Stack-Only Data: Copy](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html#stack-only-data-copy));
it is only allowed when every field is `Copy` too.

In Atelier: `render_cell(cell, place, property, value, cx)` in
`editor/table.rs`, with `CellPlace`. Like `const { number, owner, row } =
place;` in JavaScript, or "Break Struct" in Blueprints, which gives one
output pin per field.

## A small shared value: `Rc<Cell<T>>`, and the `RefCell` panic

`Cell<T>` lets you change a value through a shared reference, like
`RefCell`, but only by copying it in and out (`get`, `set`): there is
never a reference into it, so nothing to check at runtime and nothing
that can panic. It suits small `Copy` values; `RefCell` is for the rest
([Book ch. 15.5, Interior Mutability](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html)).

`RefCell` checks its borrows **at runtime**: borrowing it for writing
while someone else holds it panics with "already mutably borrowed". We
hit it on 2026-12-05: drawing a line of the page's list read the list's
own width, while the list was borrowed to draw that line. The fix was
not a cleverer borrow but a better design: the width is measured while
drawing, kept in an `Rc<Cell<Option<Pixels>>>`, and read at the next
frame.

In Atelier: `Editor::gallery_width` (`editor/gallery.rs`). Like a
variable shared between a Blueprint and the widget that sets it each
frame.

## Two `Option`s at once: `first.zip(second)`

`Some(a).zip(Some(b))` is `Some((a, b))`; if either is `None`, the
result is `None` ([`Option::zip`](https://doc.rust-lang.org/std/option/enum.Option.html#method.zip)).
It saves nesting two `if let`s when a value needs both.

In Atelier: `values.zip(database)` in `render_row_card`
(`editor/gallery.rs`): a card's value needs both the row's values and
its database. Like `a && b && f(a, b)` in JavaScript, with the types
checked.

## An `Option` inside an `Option`: `.flatten()`

`condition.then(|| make())` gives `Some(make())` when the condition
holds, `None` otherwise, calling `make` only when needed (unlike
`then_some`, which builds its value first)
([`bool::then`](https://doc.rust-lang.org/std/primitive.bool.html#method.then)).
When `make` itself returns an `Option`, the result is an
`Option<Option<T>>`; `.flatten()` folds it into one `Option<T>`, `None`
if either is `None`
([`Option::flatten`](https://doc.rust-lang.org/std/option/enum.Option.html#method.flatten)).

In Atelier: `self.is_new_view_menu_open(owner).then(|| self.render_view_menu(cx)).flatten()`
in `render_view_tabs` (`editor/table.rs`): the menu is drawn under "+"
only when it is open there, and drawing it can itself give nothing.
Like `open ? renderMenu() ?? null : null` in JavaScript.

## The same work on two lists: `for list in [&mut a, &mut b]`

An array can hold mutable borrows of two different fields; a `for` loop
over it runs the same code on each, one after the other. The Book's
[ch. 4.2](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)
explains why this is allowed: the two borrows are of different fields,
so they don't overlap. Inside, `steps.dedup_by(|later, earlier| …)`
removes an item equal to the one just before it, by a test we choose
([`Vec::dedup_by`](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.dedup_by)).

In Atelier: `NavigationHistory::retain_pages` (`navigation.rs`) cleans
the back and the forward steps the same way. Like
`for (const steps of [back, forward]) { … }` in JavaScript.

## Subtracting without going below zero: `checked_sub`

`len.checked_sub(1)` is `Some(len - 1)`, or `None` when `len` is 0,
where a plain `len - 1` would panic in a debug build
([`usize::checked_sub`](https://doc.rust-lang.org/std/primitive.usize.html#method.checked_sub);
the Book's [ch. 3.2](https://doc.rust-lang.org/book/ch03-02-data-types.html#integer-overflow)
explains integer overflow). With `let … else`, an empty list stops the
function early.

In Atelier: `scroll_to_anchor` (`editor/scroll_anchor.rs`) finds the last
item of the page's list, and does nothing for an empty list. Like
`if (items.length === 0) return;` in JavaScript, enforced by the type.

## Enum variants that carry data
The Book (ch. 6.1) shows that each variant of an enum can hold its own
values: `PanelFocus::Calendar(day)` says the keyboard is in the calendar
**and** on which day, while `PanelFocus::DateField` holds nothing. A day
can't exist without the calendar having the keyboard. In Blueprint terms:
an enum where one entry brings its own pin.
→ [Book ch. 6.1](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)

## `let` chains: `if let … && …`
`if let Some(editor) = &mut self.date_editor && matches!(…)` runs the block
only if the pattern matches **and** the condition is true, without nesting
two `if`s. Like `if (editor && editor.inCalendar)` in JavaScript, with the
value unpacked on the way.
→ [Book ch. 6.3 (`if let`)](https://doc.rust-lang.org/book/ch06-03-if-let.html)


## One shared trait object: `Rc<dyn Trait>`

Like `Box<dyn Trait>` (a value known only by what it can do), but with
several owners: the editor holds the reminder scheduler, and a test keeps
its own handle on the recorder to read what it received.
`recorder.clone()` copies the handle, not the value, as two JS variables
pointing at one object.
([Book 15.4](https://doc.rust-lang.org/book/ch15-04-rc.html),
[18.2](https://doc.rust-lang.org/book/ch18-02-trait-objects.html))

## A closure the system calls later: `RcBlock`

macOS answers some requests later, through a "block", its own kind of
callback. `RcBlock::new(move |…| …)` wraps a Rust closure as one; `move`
gives the closure its own copy of what it uses, since it runs after the
function has returned. Close to a JS callback, or the "Completed" pin of a
latent Blueprint node.
([Book 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html))

## A list that belongs to a type: associated constants (`const ALL`)

The Book, [Method syntax](https://doc.rust-lang.org/book/ch05-03-method-syntax.html#associated-functions)
and [Constants](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html#constants):
an `impl` block can hold items that belong to the type itself rather than
to one value, read with `::`. A constant there is fixed when the app is
compiled.

In Atelier: `ImportSource::ALL` lists the tabs of the import window. Like
a `static` list on a JavaScript class, or a class attribute in Python.

## A map that stays sorted: `BTreeMap`

The Book, [Hash maps](https://doc.rust-lang.org/book/ch08-03-hash-maps.html),
presents `HashMap`, which visits its entries in no particular order.
[`BTreeMap`](https://doc.rust-lang.org/std/collections/struct.BTreeMap.html)
has the same operations and always visits them in the order of their keys.

In Atelier: the importer of object bundles groups objects by type in a
`BTreeMap`, so two imports of the same export give the same result. A JS
`Map` and a Python `dict` keep the order of insertion, which is neither.

## Fixed-size pieces of a slice: `split_first_chunk` and `as_chunks`

The Book, [The slice type](https://doc.rust-lang.org/book/ch04-03-slices.html),
shows how a slice (`&[u8]`) borrows part of a list without copying it.
[`split_first_chunk::<2>()`](https://doc.rust-lang.org/std/primitive.slice.html#method.split_first_chunk)
cuts off its first 2 items as an array `&[u8; 2]` (or `None` if the slice
is shorter), and [`as_chunks::<16>()`](https://doc.rust-lang.org/std/primitive.slice.html#method.as_chunks)
cuts it into arrays of 16, plus what is left over. Since the size is part
of the type, no length check is needed afterwards.

In Atelier: the saved favourites are 2 bytes of format version, then 16
bytes per document id (`decode_favourites`). In Python it would be
`data[:2]` and `[data[i:i+16] for i in range(0, len(data), 16)]`, with
the lengths checked by hand.

## A shared value you replace whole: `Rc<Cell<T>>`

The Book, [`RefCell<T>` and interior mutability](https://doc.rust-lang.org/book/ch15-05-interior-mutability.html),
explains how a value can change behind a shared reference. For a small
value that is copied in and out (`Copy`), [`Cell<T>`](https://doc.rust-lang.org/std/cell/struct.Cell.html)
is simpler than `RefCell`: `get()` gives a copy, `set()` replaces it, and
nothing is ever borrowed, so nothing can panic. `Rc` lets several owners
hold the same `Cell`.

In Atelier: the editor and the drawing code of the "Favourites" list share
`favourites_section_bounds`; the list writes where it was drawn, the drag
reads it. Like a Blueprint variable that two actors read and set by
reference.

## Tests from random actions: `prop_oneof!`

[proptest](https://docs.rs/proptest) (see "Tests" above) builds random
inputs from a *strategy*. `prop_oneof![…]` picks one of several
strategies, so an `enum` of user actions can be generated at random, and a
`collection::vec(action(), 0..40)` gives a whole sequence of them. When a
test fails, proptest shrinks the sequence to the shortest one that still
fails.

In Atelier: `favourites_stay_a_list_of_shown_documents` adds, moves,
removes, bins, restores and deletes documents at random, and checks after
each step that the favourites hold no duplicate and no document in the Bin.

## A type for "not made yet": `NewWorkspace`
Rather than a `Workspace` with an `is_created` flag, the core gives another
type, which holds only what exists before creation (the phrase, the folder's
lock). Its `create` method returns the real `Workspace`, so code can't write
a page in a workspace that doesn't exist: there is no method for it. In
Blueprint terms, the settings you hold before "Spawn Actor".
→ [Book ch. 5](https://doc.rust-lang.org/book/ch05-00-structs.html)

## Copying only when changing: `Arc::make_mut`
`Arc<T>` shares one value between several owners (Book ch. 16.3); being
shared, it can't be changed. `Arc::make_mut(&mut shared)` gives a `&mut T`
anyway: if someone else holds the value, it is copied first; if nobody
does, it is changed in place. Like a JS `{...object}` done only when
another variable still needs the old object.

In Atelier: a whiteboard and its undo steps share their tiles of strokes.
Drawing one line copies one tile, not 20,000 strokes.
→ [Book ch. 16.3](https://doc.rust-lang.org/book/ch16-03-shared-state.html)

## A generic type with bounds: `Growths<Key>`
A type can be written once for any `Key`: `Growths<Key>` keeps things that
grow and shrink, whatever names them (a dot, an outline, nothing at all
with `()`). The *bounds* say what it needs from a key:
`Key: Copy + Eq + Hash`, because keys are compared and stored in a
`HashMap`. The compiler writes one version per type used, so it costs
nothing when running. Like a Blueprint macro with a wildcard pin, but
checked when compiling.
→ [Book ch. 10.1](https://doc.rust-lang.org/book/ch10-01-syntax.html),
[ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html)

## An enum variant that carries data: `WhiteboardEmbed { whiteboard, scene, frame }`
A variant of an enum can hold fields, like a small struct: each block type
that needs data (`Page { page }`, `Image { image }`, `WhiteboardEmbed {..}`)
carries it inside `BlockKind`. A `match` unpacks the fields it needs and
`..` ignores the rest, so adding a field never breaks the arms that don't
read it. If every field is `Copy`, the whole enum can be `Copy` too: that
is why `BlockKind` is passed around without `.clone()`. Like a Blueprint
struct with a "type" pin that decides which other pins exist.
→ [Book ch. 6.1](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)

## Keeping only some items: `retain`
`blocks.retain(|block| keep(block))` removes, in place, every item for
which the closure answers `false`. It is `filter` for a `Vec` you want to
shrink instead of rebuilding: here, previews of a deleted board go and the
other blocks stay, in the same order.
→ [Book ch. 13.1](https://doc.rust-lang.org/book/ch13-01-closures.html)
(closures), [`Vec::retain`](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.retain)

## A result that must be used: `#[must_use]`
`#[must_use]` on a function makes the compiler warn when its result is
ignored. `EmbedFrame::clamped` returns a *new* frame and leaves the old
one as it was; calling it without keeping the result would do nothing, and
the warning catches that mistake.
→ [Reference: `must_use`](https://doc.rust-lang.org/reference/attributes/diagnostics.html#the-must_use-attribute)

## Combining two `Option`s: `or`, `and_then`, `flatten`
`full.or(preview)` gives `full` if it is `Some`, else `preview`: "the full-size
copy if there is one, else the light one". `and_then` chains a step that may
also give `None` (`copy.and_then(|copy| links.attachment(copy))`), and
`[a, b].into_iter().flatten()` walks an array of `Option`s keeping only the
`Some` values. Together they replace nested `if let` blocks.
→ [Book ch. 6.1](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html#the-option-enum-and-its-advantages-over-null-values),
[`Option` in the standard library](https://doc.rust-lang.org/std/option/enum.Option.html)
(analogy: JavaScript's `a ?? b` and `a?.b`)

## A condition on one arm of a `match`: guards (`Ok(x) if … =>`)
An arm can add `if condition` after its pattern: it is taken only when the
pattern matches **and** the condition holds; otherwise `match` tries the
next arms. The store's `page_crdts::write_page` chooses this way between
folding the rows of changes into the snapshot
(`Ok((crdt, Some(_))) if saved.update_count + 1 >= UPDATES_BEFORE_COMPACTING`)
and adding one more row (`Ok((_, Some(changes)))`, the next arm), with no
`if` nested inside an arm. The compiler doesn't count guarded arms when
checking that every case is handled, so an arm without a guard must still
cover the rest. Python 3.10 writes `case Ok(x) if x > 3:`; in JavaScript,
a `switch (true)` whose `case`s are conditions comes closest.
→ [Book ch. 19.3, "Extra Conditionals with Match Guards"](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html#extra-conditionals-with-match-guards)

## Borrowing what only one branch makes: `let found_now;`
`WorkspaceCrdt::read_workspace` needs the map of the tree's nodes: the
one it keeps, or, when changes came in since, one found just now. A
reference can't point at a value made inside an `if` (the value is
dropped at the end of the branch), so the variable is declared first,
with no value, and given one in that branch only:
`let found_now; let nodes = if stale { found_now = find()?; &found_now } else { &self.nodes };`.
The compiler checks that `found_now` is read only where it was set
([Book ch. 3.1](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html),
[ch. 4.2](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)).
Python or JS would just copy a reference to whichever object; Rust needs
the owner to live long enough, here as long as the function.

## One function for several kinds of items: `write_items<Item: Serialize>`
A database's copy writes its properties, its views and a row's values the
same way: the order of their ids, then one value each. `write_items` is
written once for all three: `Item` stands for whichever type it is given,
and the bound `Item: Serialize` says the only thing the function needs of
it (to be turned into bytes). `read_items<Item: DeserializeOwned>` is its
mirror: it needs to make an `Item` from bytes it doesn't keep. Each call
passes a closure saying how to find an item's id, `|view: &View| …`
([Book ch. 10.1](https://doc.rust-lang.org/book/ch10-01-syntax.html),
[ch. 10.2](https://doc.rust-lang.org/book/ch10-02-traits.html#trait-bound-syntax)).
In Python one function would take any object and fail at run time on one
that can't be saved; here the compiler refuses the call.

## A slice into a fixed-size array: `bytes.try_into()`
The keychain gives back any number of bytes (`&[u8]`, a slice), but
`u64::from_be_bytes` needs exactly 8 (`[u8; 8]`, an array).
`let bytes: [u8; 8] = bytes.try_into().ok()?;` converts, and fails when
the length is wrong: `TryInto` is the conversion that can fail, where
`Into` can't. `DevicePeerId::from_bytes` refuses a damaged entry this way
instead of reading garbage
([Book ch. 4.3, slices](https://doc.rust-lang.org/book/ch04-03-slices.html),
[`TryInto`](https://doc.rust-lang.org/std/convert/trait.TryInto.html)).
In Python, `int.from_bytes` would take any length without complaint.

## Removing the start of a list: `rposition` and `drain(..=index)`
`iter().rposition(test)` is `position` from the end: the index of the
**last** item that passes the test, `None` if none does. `vec.drain(range)`
takes the items of `range` out of the vector (the Book's ch. 8.1 shows
ranges as slices: `..=index` is "from the start up to `index`, included")
and returns them as an iterator; dropped at once, it simply removes them.
In JavaScript: `findLastIndex`, then `array.splice(0, index + 1)`.

In Atelier: when another device changed a document, the undo history
forgets the last step that would put it back and every step before it
(`UndoHistory::forget_steps_touching`): `rposition` finds that step,
`drain(..=last_touching)` drops it with the older ones, and the newer
steps stay.
→ [`Iterator::rposition`](https://doc.rust-lang.org/std/iter/trait.Iterator.html#method.rposition), [`Vec::drain`](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.drain), [Book ch. 8.1 (vectors)](https://doc.rust-lang.org/book/ch08-01-vectors.html)

## Mixing two numbers bit by bit: XOR, `^`
`a ^ b` compares the bits of `a` and `b` one by one: 1 where they
differ, 0 where they match (the Book lists `^` among the operators, in
its appendix B). Two properties make it useful: `(a ^ b) ^ b == a`, and
with the same `b`, two different `a` always give two different results.
In JavaScript and Python, `^` is the same operator.

In Atelier: a copy is written under `device peer id ^ draw`. The draw is
saved with the copy, the device's peer id stays in the keychain: two
devices with the same draw (a copied backup) still write under two
different peer ids.
→ [Book, appendix B (operators)](https://doc.rust-lang.org/book/appendix-02-operators.html)

## Reading the same bits as another type: `to_le_bytes` / `from_le_bytes`
SQLite stores signed integers (`i64`), but a Loro peer id is a `u64`.
`u64::from_le_bytes(draw.to_le_bytes())` turns the `i64` into its 8
bytes, then reads those bytes back as a `u64`: the bits are unchanged,
only how they are read changes, so no number is lost (a cast with `as`
would do the same here, but says less clearly that it is on purpose).
In Python: `int.from_bytes(n.to_bytes(8, "little", signed=True), "little")`.

In Atelier: `crdt_snapshots.writer_draw` holds the draw this way.
→ [`u64::from_le_bytes`](https://doc.rust-lang.org/std/primitive.u64.html#method.from_le_bytes), [Book ch. 3.2 (integer types)](https://doc.rust-lang.org/book/ch03-02-data-types.html#integer-types)

## Waiting without blocking: `async`, `.await` and a runtime (tokio)
An `async fn` doesn't run when it is called: it gives back a *future*, a
task that can pause at each `.await` (waiting for the network, a timer,
an answer) and let other tasks run meanwhile. Something must drive those
tasks: a **runtime**. Rust has none built in; tokio is the usual one
(the Book's ch. 17 uses its own small one, the ideas are the same).
In JavaScript, `async`/`await` work the same way, with the browser's
event loop as the runtime; in Python, `asyncio`.

In Atelier: iroh is async, the app's interface is not. `atelier-sync`
starts a thread of its own with a tokio runtime (`SyncService::start`),
and every connection is a task on it (`tokio::spawn`).
→ [Book ch. 17 (async and await)](https://doc.rust-lang.org/book/ch17-00-async-await.html)

## Messages between threads: channels (`mpsc`, `oneshot`, `broadcast`)
A channel has a sending end and a receiving end, possibly on two
threads: instead of sharing data, threads send each other messages
("Do not communicate by sharing memory; instead, share memory by
communicating", quoted in the Book's ch. 16.2). `mpsc` is many senders,
one receiver; tokio adds `oneshot` (a single answer) and `broadcast`
(every receiver gets each message). Dropping the sending end tells the
receiver nothing more will come.
In Blueprints: an Event Dispatcher; in JavaScript: `postMessage` to a
worker.

In Atelier: the app sends commands to the sync thread (`mpsc`); the
sync thread sends events to the app (`std::sync::mpsc`, read between
frames); a request carries a `oneshot` for its answer (`Reply`); a save
reaches every connection through a `broadcast`.
→ [Book ch. 16.2 (message passing)](https://doc.rust-lang.org/book/ch16-02-message-passing.html), [tokio::sync](https://docs.rs/tokio/latest/tokio/sync/index.html)

## Slow work off the async threads: `tokio::task::spawn_blocking`
An async task must never block its thread (reading a big file, a long
computation): the other tasks of that thread would wait. The Book's
ch. 17 explains that async code shares a few threads between many tasks;
`spawn_blocking` runs a closure on a separate pool of threads made for
blocking work, and gives back a future of its result.
In Blueprints: an async node that runs on another thread and fires its
"Completed" pin; in JavaScript: handing work to a Web Worker.

In Atelier: the sync service reads an image another device asked for
with `spawn_blocking`, so that the connection keeps answering meanwhile.
→ [Book ch. 17 (async)](https://doc.rust-lang.org/book/ch17-00-async-await.html), [tokio::task::spawn_blocking](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html)

## Waiting for whichever comes first: `tokio::select!`
`select!` waits on several futures at once and runs the branch of the
first one ready; the others are dropped. A future dropped halfway must
not lose anything ("cancel safety"): receiving from a channel is safe,
reading half of a frame from the network is not.
In JavaScript: `Promise.race`.

In Atelier: a connection waits both for the other device's next packet
and for this device's next save. The packets are read on a task of
their own and handed over through a channel, so `select!` only ever
waits on channels.
→ [Book ch. 17.3 (racing futures)](https://doc.rust-lang.org/book/ch17-03-more-futures.html), [`tokio::select!`](https://docs.rs/tokio/latest/tokio/macro.select.html)

## Several crates in one repository: a Cargo workspace
A `[workspace]` section in the root `Cargo.toml` lists other crates
(`members`) built together: one `Cargo.lock`, one `target/` folder,
`cargo test --workspace` tests them all. Each crate keeps its own
dependencies.
In JavaScript: an npm workspace (a monorepo).

In Atelier: `atelier-core` holds `atelier-sync`, so that the network's
dependencies (iroh, tokio) never enter the core; `scripts/check.sh`
checks it.
→ [Book ch. 14.3 (Cargo workspaces)](https://doc.rust-lang.org/book/ch14-03-cargo-workspaces.html)

## Threads that borrow: `std::thread::scope`
`thread::spawn` starts a thread that may outlive the function that
started it, so it must own (`move`) everything it uses. Inside
`thread::scope`, every thread started is joined before the scope ends:
the threads may borrow the function's values (a list, a counter)
without copying them. Each slot of results sits behind its own `Mutex`,
and an `AtomicUsize` hands out the next item to take, without a lock.
In Blueprints: several tasks started at once, then a "wait for all".

In Atelier: after an import, `in_parallel` fetches the covers kept on
the web four at a time, and gives the results back in the order of the
pages (`editor/page_cover.rs`).
→ [Book ch. 16.1 (threads)](https://doc.rust-lang.org/book/ch16-01-threads.html), [Book ch. 16.3 (`Mutex`)](https://doc.rust-lang.org/book/ch16-03-shared-state.html), [`std::thread::scope`](https://doc.rust-lang.org/std/thread/fn.scope.html)

## An enum with a big variant: `Box<T>` inside a variant
A value of an enum takes the room of its biggest variant, whichever
variant it holds. When one variant is much bigger than another, clippy
(`large_enum_variant`) asks to put the big one in a `Box`: the value
then holds only a pointer, and the content lives on the heap. Matching
works as before; a field is reached through the box without writing
anything more. The Book's chapter on `Box<T>` says the same: a box is
for data whose size would otherwise make a type big or unknown. In
Blueprints: a variable that holds a reference to an actor rather than
the whole actor.

In Atelier: an `ImportJob` either converts another app's export or
copies an Atelier file (`ImportWork::Converting(Box<Conversion>)` and
`ImportWork::Copying(Box<AtelierFileImport>)`, `workspace/importing.rs`
in the core).
→ [Book ch. 15.1 (`Box<T>`)](https://doc.rust-lang.org/book/ch15-01-box.html), [Book ch. 6.1 (enums)](https://doc.rust-lang.org/book/ch06-01-defining-an-enum.html)

## A shorter name for a type: `type ArrowPaths = HashMap<…>`
`type Name = Type;` gives a second name to a type that exists. The Book
says it plainly: the alias is a **synonym**, not a new type, unlike the
newtype pattern above. The compiler mixes the two names freely, so it
protects from nothing; it saves repeating a long type and says what it is
for. Like `type Paths = Map<string, Point[]>` in TypeScript.

In Atelier: `ArrowPaths` (`whiteboard/holding.rs`) is the path of each
arrow by its id, passed to everything that draws or picks an arrow.
→ [Book ch. 20.3 (type aliases)](https://doc.rust-lang.org/book/ch20-03-advanced-types.html)

## Bounds after the signature: `where`
A generic function says what its types must be able to do (their trait
bounds). With several of them the signature gets hard to read; `where`
moves the bounds below it. It means the same as `<T: Bound>`.

In Atelier: `holders_of` (`whiteboard/holding.rs`) takes the strokes as a
**closure that gives an iterator**, `strokes: impl FnOnce() -> Strokes`
with `where Strokes: Iterator<Item = &Stroke>`. The closure is called only
if an arrow's holder isn't among the elements: on most boards the
thousands of strokes are never looked at. Like passing `() => items` in
JavaScript rather than `items`, to do the work only when it is needed.
→ [Book ch. 10.2 (`where` clauses)](https://doc.rust-lang.org/book/ch10-02-traits.html#clearer-trait-bounds-with-where-clauses), [Book ch. 13.1 (closures)](https://doc.rust-lang.org/book/ch13-01-closures.html)

## Two threads that talk: channels, and a "waker"
A channel (`mpsc::channel`) is a pipe between threads: one end sends
messages, the other receives them, in order. The Book's motto is "do not
communicate by sharing memory; share memory by communicating": the value
sent **moves** to the other thread, so the two never hold it together. Like
`postMessage` between a page and a Web Worker.

In Atelier: the iPad's workspace lives on one thread (`CoreThread`,
`atelier-ffi/src/core_thread.rs`). Swift's calls arrive there as messages;
so does "the sync has news", sent by a small `Waker` the sync's thread
holds. The core never has to look every 100 ms whether something came.
→ [Book ch. 16.2 (channels)](https://doc.rust-lang.org/book/ch16-02-message-passing.html)

## Waiting for whichever comes first: `tokio::select!`
`select!` waits on several futures at once, runs the branch of the first one
that finishes, and drops the others. Like `Promise.race` in JavaScript,
except that the losers are cancelled.

In Atelier: a pairing request waits for the user's answer, or for the asking
device to leave (`atelier-sync/src/pairing.rs`). A `oneshot` channel carries
that one answer, like the `resolve` of a promise; dropping it without
answering means no.
→ [Book ch. 17.3 (several futures)](https://doc.rust-lang.org/book/ch17-03-more-futures.html)

## Borrowing two fields at once
The compiler follows borrows field by field: `state.sync` can be borrowed
to be changed while `state.workspace` is read, but not while the whole of
`state` is. So a method that only needs the workspace takes `&Workspace`,
not `&CoreState`. Like lending one drawer of a desk instead of the desk.

In Atelier: `SyncRun::devices_changed` (`atelier-ffi/src/sync.rs`).
→ [Book ch. 4.2 (references and borrowing)](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html)

## Taking a value out to give it away: `Option::take`

A method on `&mut self` can't move a field out of `self`: the field would be
left empty, which Rust doesn't allow. With the field as an `Option`,
`take()` moves the value out and leaves `None`. Like handing over the only
copy of a key and keeping an empty hook.

In Atelier: the folder waiting for a workspace goes from the onboarding to
the pairing window (`Onboarding::offer_nearby`).
→ [`Option::take`](https://doc.rust-lang.org/std/option/enum.Option.html#method.take), [Book ch. 4.1 (ownership)](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)

## Swapping a field for another value: `self.field = …`, then dropping

Giving a field a new value drops the former one at once, and with it what it
held: a file closes, a lock is let go. Rust needs a value there at every
moment, so a stand-in goes in first. Like putting a spare part on a machine
while the real one is away.

In Atelier: `Atelier::replace_key` puts an empty workspace in place of the
keyring, which closes its files, renames the folders, then opens the new
keyring.
→ [Book ch. 15.3 (`Drop`)](https://doc.rust-lang.org/book/ch15-03-drop.html)

## Going on only if the last step worked: `and_then`

`first().and_then(|value| second(value))` runs the second step only if the
first gave `Ok`; otherwise the first error goes straight to the end. Like a
chain of `.then()` in JavaScript, where a rejection skips what follows. With
`?`, the function would return at once; here it still has something to put
back when a step fails.

In Atelier: the folders' swap in `Atelier::replace_key`.
→ [Book ch. 9.2 (recoverable errors)](https://doc.rust-lang.org/book/ch09-02-recoverable-errors-with-result.html)

## Calling the system's own code: `unsafe extern "C"` and `#[link]`

Rust can't check code written in another language: calling it is `unsafe`,
which means "I checked what the compiler can't". The block is kept as small
as possible, behind an ordinary function. Like a C++ function exposed to
Blueprints: the caller sees a normal node.

In Atelier: `system_authentication::ask` calls macOS's Touch ID.
→ [Book ch. 20.1 (unsafe Rust)](https://doc.rust-lang.org/book/ch20-01-unsafe-rust.html)

## Wiping a secret from memory: `Zeroize`, `ZeroizeOnDrop`

Freed memory keeps its bytes until something else is written there. These
derives write zeros over a value when it is dropped, so a key doesn't linger.
They come from the `zeroize` crate, and use Rust's `Drop`.

In Atelier: `WorkspaceKey`, `NewKey`.
→ [Book ch. 15.3 (`Drop`)](https://doc.rust-lang.org/book/ch15-03-drop.html)

## Slice patterns: `let [block] = blocks`

A pattern can describe a list by its shape: `[block]` matches a list of
exactly one item and names it, `[first, ..]` one that has at least a first
item. `copy_selected_blocks` uses it to ask "is one block copied, alone?" and
get that block in the same line. In JS, `const [block] = blocks` also takes the
first item, but never checks that it is the only one.
→ [Book ch. 19.3](https://doc.rust-lang.org/book/ch19-03-pattern-syntax.html)

## `[patch]` in `Cargo.toml`

Tells Cargo to use our copy of a crate everywhere the original is asked for,
even by another dependency: GPUI asks for `font-kit` and gets the one in
`vendor/font-kit` ([ADR 0106](../adr/0106-a-changed-copy-of-font-kit.md)).
Like replacing one engine plugin by a project copy in Unreal: nothing that
uses it has to change.
→ [Cargo Book: overriding dependencies](https://doc.rust-lang.org/cargo/reference/overriding-dependencies.html)
