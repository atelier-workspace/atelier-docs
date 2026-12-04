# ADR 0041: Repairing a page as it opens

- **Status**: accepted (2026-12-03)
- **Deciders**: Alexandre, Claude
- **Builds on**: [ADR 0026](0026-crash-safety.md) (never lose
  anything), [ADR 0007](0007-saving-pages.md) (saving pages).
- **Implementation**: 2026-12-03, `decode_page_repairing`
  (`atelier-core/src/storage/format.rs`), `PageStore::load_page_repairing`,
  `Workspace::take_page_repairs`; the desktop logs each repair.

## Context

Every page follows rules (`Page::validate`): one title first, depths the
tree allows, styles inside the text… Saving writes a page as it is, without
checking them; opening checks them all, and a page that breaks one is
refused whole: the user sees an error and the page can't be read, except
from a backup.

So a bug in an editing operation doesn't crash the app: it saves a page
that breaks a rule, and that page disappears at the next launch. It
happened once: "Collapse to page" after a drag could leave a block deeper
than the tree allows (`MisplacedDepth`, fixed in `bffedbe`). The
property tests find such bugs, but maybe not all of them before a
release.

## Options

1. **Repair as the page opens**: a broken rule that can be repaired
   without losing anything is repaired, the page opens, the repair is
   logged, and the page is saved repaired. Other broken rules still
   refuse the page.
2. **Check before saving**: a page that breaks a rule is not saved; the
   disk keeps its last good version. Its latest changes are lost when the
   app quits, and the user can do nothing about the message.
3. Both: repair as it opens, and also check before saving, only to log.

## Decision

Option 1. Repaired today: **blocks deeper than the tree allows** go up
until the block above can be their parent (`Page::normalize_depths`, what
pasting already does). Nothing is lost: every block and its text stay. A
rule is added to this list only if its repair loses nothing.

- `decode_page` (public) stays strict; the stores read with
  `decode_page_repairing`, through `PageStore::load_page_repairing`.
- The workspace marks a repaired page unsaved: the next save writes it
  repaired, so the repair happens once.
- `Workspace::take_page_repairs` gives each repair (page, broken rule).
  The user isn't told (nothing was lost); the desktop logs it as an
  error, since it means an editing operation has a bug.

## Consequences

- A bug of the depth kind no longer costs a page.
- A repair can hide a bug: the log line is what shows it. Tests keep
  calling `validate` after every operation, so they still fail on it.
- Option 3 stays possible later, if the logs show repairs.
