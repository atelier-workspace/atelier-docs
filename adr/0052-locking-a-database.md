# ADR 0052: Locking a database

- **Status**: accepted (2026-12-06)
- **Implementation**: 2026-12-06 (`workspace/database_lock.rs` in the core;
  `database_lock.rs`, `view_menu.rs` and the views in the desktop app)
- **Deciders**: Alexandre, Claude

## Context

[ADR 0051](0051-view-settings-in-page-format-15.md) saved a `locked`
setting on every database (unlocked by default) and left its meaning open.
The product spec says: a locked database can still gain and lose pages,
but its filters, sorts, properties and the values shown in the views stay
as they are. Values stay editable in the page of each row.

The same property edit comes from two places, a cell of a view and the
properties of the row's page, and the core can't tell them apart.

## Options

1. **The core refuses everything, values included.** Strict, but the row's
   page would need its own "I am a page" path through every value method.
2. **The core refuses the structure; the app refuses the values in the
   views.** The rule for properties and views is in one place and can't be
   bypassed. Values are guarded where they are edited in a view.
3. **Only the app greys out controls.** Nothing stops another caller
   (import, sync, a future API).

## Decision

Option 2.

- **Refused when locked** (`DatabaseError::DatabaseLocked`, in the core):
  adding, changing, moving or removing a property or an option
  (`add_property`, `add_option`, `edit_database`); changing the views of the
  database **and of every view block that shows it** (`edit_views`,
  `push_view_to_data_source`); moving a card (`move_card`), and so
  reordering rows by hand.
- **Still allowed**: adding, copying and deleting pages (rows), editing a
  row's page and its properties there, showing the database in a new view
  block, deleting the database like any page.
- **The app** doesn't offer what would be refused: no "+" for a view or a
  column, no column drag or resize, no property menu, no row handle, no card
  drag, and the cells and checkboxes of the views aren't editable. The view
  menu keeps only "Unlock database".
- **Where it is toggled**: "Lock database" / "Unlock database" in the view
  menu, and a lock button at the top right of a database's page. One undo
  step each. Locking an already locked database changes nothing.

## Consequences

- Undo can't bypass the lock for structure: it restores a database whole,
  lock included, so undoing back past the lock also unlocks.
- Cell values in views are guarded only by the app: a caller of the core
  can still set a value on a locked database. The core method is the
  same one the row's page uses.
- A view block's own views can't be changed while the database is locked,
  although they live in the page: the lock is the database's.
