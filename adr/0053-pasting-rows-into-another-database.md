# ADR 0053: Pasting rows into another database

- **Status**: accepted (2026-12-06)
- **Implementation**: 2026-12-06 (`Workspace::copy_rows_into` in
  `workspace/row_copies.rs` in the core; `row_menu.rs` in the desktop app)
- **Deciders**: Alexandre, Claude

## Context

"Copy" and "Paste" on database rows only worked inside one database: the
clipboard kept the ids of the rows, and "Paste" was greyed out for any
other database. Copying rows from one database into another needs the
values of the rows to find their place among the properties of the target.

The core already knows how: a page that enters a database is adapted to it
([ADR 0008](0008-databases.md), `DataSource::adopt`). A
value is looked for by id or name, of the same type first, then of a type
that converts; missing options are created; nothing is ever removed from
the page, and what matches nothing stays hidden. Dragging a page onto a
database and restoring a row from the Bin already use it.

## Options

**Matching the properties**

1. **The rule of ADR 0008, unchanged.** One behaviour for every page that
   enters a database, already tested and documented.
2. A mapping screen, where the user pairs the columns. More powerful,
   heavier; it can come later if the need shows.

**Values that match nothing**

1. **Kept hidden in the pasted row**, as ADR 0008 does. The target never
   gains a property, and the values come back if the row moves to a
   database that knows them.
2. Create the property in the target. This changes the structure of a
   database from a paste, and contradicts the lock.

**A locked target**

1. **Refused** (`DatabaseLocked`): matching may create options, which is a
   change of structure.
2. Allowed without creating options. Consistent with "a locked database
   can still gain pages" ([ADR 0052](0052-locking-a-database.md)), but one
   more case to handle.

## Decision

- **`Workspace::copy_rows_into(rows, database, after)`** copies rows of any
  database into `database`, right after `after`, or at the end when it is
  `None`. Variant: `copy_rows_into_without_inner_rows`, for the databases
  under the rows (above `MANY_ROWS_TO_COPY` the apps ask first, as for
  duplicates).
- **Matching is `adopt`**, option 1. Each copy keeps its title, content
  and sub-pages (new ids; mentions inside the copied branch follow the
  copy). Its values are adapted to the target; values with no match stay
  in the row, hidden.
- **The title** is unchanged when the rows go to another database: the
  copy is not a double of anything nearby. Inside the same database it
  still ends in " (copy)".
- **The result** (`PastedRows`) lists the copies and the names of the
  properties that the origin showed and the target does not, each once.
  The desktop app shows them in the notice bar ("Not matched: Author
  (kept hidden in the pasted rows)"), and shows nothing when everything
  matched. There is no confirmation: nothing is lost.
- **Locked target: refused**, option 1, with nothing changed. The app
  greys "Paste" out when the rows come from another database. Copying from
  a locked database is allowed.
- **One undo step**: copies, added rows, created options and adapted
  values all go through the open step.
- **The clipboard** keeps the ids of the rows as metadata, and their titles
  as text for other apps. It works between databases of the same
  workspace. In another workspace the ids mean nothing: "Paste" stays
  greyed out. Pasting into a page, or as a table, is another decision.
- **Relations**: there is no relation property yet. When one exists, its
  paste rule (a link to another database survives; a link inside the
  origin database does not) belongs in its own ADR.

## Consequences

- No new rule to learn: pasting into another database behaves like
  dragging a page into it.
- A paste can create options in the target and leave hidden values in the
  rows. Both are in the one undo step.
- "Duplicate" and "Paste" **in the same locked database** were refused by
  the core (`copy_rows` went through `edit_database`), against ADR 0052,
  which keeps copies allowed. Found while writing this paste, fixed the
  same day with its own failing test: they work in a locked database.
  Only a paste of rows from **another** database is refused there.
- Measured with `cargo bench --bench row_copies` (in memory, 1 000 rows
  of three values each): copying them inside their database takes about
  47 ms, pasting them into another database about 96 ms.
- Cmd+V with no row selected, on the page of a database, pastes the rows
  at its end (added the same day). It is not offered for a view block in a
  page, which has no obvious target, and not while text or blocks are
  selected, so a paste of text keeps working.
