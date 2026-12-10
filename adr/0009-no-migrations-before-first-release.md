# ADR 0009: No data migrations before the first release

- **Status**: accepted (2026-11-19)
- **Revised by**: [ADR 0037](0037-data-migrations-from-the-first-release.md) (how migrations work from the first release on),
  [ADR 0055](0055-reminders-on-date-properties.md) (layout 11 is upgraded).
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0007](0007-saving-pages.md) ("the app reads the old
  version and converts it") and [ADR 0008](0008-databases.md) (page format 2
  and layout 2 migrations), until the first release.

## Context

Saved data carries versions: every page starts with a format version
(`PAGE_FORMAT_VERSION`), and the SQLite database has a layout version
(`SCHEMA_VERSION`). ADR 0007 planned that the app reads every older version
and converts it, so nobody loses their notes when the format changes.

Nested blocks (ADR 0004, option C) moved the page format to version 3. Keeping
versions 1 and 2 readable took copies of the old types (`PageVersion1`,
`PageVersion2`, `BlockVersion2`, `BlockKindVersion2`), their conversions and
pinned bytes in the tests: about 150 lines, plus small layout migrations in
the SQLite store. Yet nothing was ever released: the only old data is
Alexandre's test workspaces. The format will keep changing during prototyping
(views, sync), and every conversion would have to be carried forever.

## Options

1. **Convert every older version** (ADR 0007 as written): no test workspace
   is ever lost, but each format change costs old types, conversions and
   tests, for data nobody else has.
2. **No conversions before the first release**: keep the version numbers, but
   refuse older versions with a clear error. A test workspace from an older
   prototype has to be created again.
3. Drop the version numbers until the first release: simpler still, but an
   old file would be misread instead of refused, and the numbers would have
   to come back anyway.

## Decision

Option 2.

- Versions keep going up whenever the saved shape changes: an older or newer
  version is always **recognized and refused**, never misread.
- Before the first release, the core reads **only the current version**:
  - a page in an older format gives `PageFormatError::OlderPrototype`;
  - a database with an older layout gives
    `StoreError::OlderPrototypeDatabase` ("create a new workspace").
- The pinned bytes of the current version (`KNOWN_PAGE_BYTES`) stay: they
  catch an accidental format change.
- From the first release on, every format or layout change comes with the
  conversion of the older versions and a test with their pinned bytes (ADR
  0007 applies again).

## Consequences

- The v1 and v2 page decoders and the layout 1 migration are removed; layout
  2 creates all its tables at once.
- Test workspaces made before a format change no longer open: create a new
  one. The app shows why (added on 2026-11-20): opening such a page shows
  a notice bar at the top of the window, the app starts on the first page
  it can read, and a workspace with no readable top-level page says so
  instead of opening.
- Changing the format during prototyping (views will need format 4) only
  changes the current types and the pinned bytes.
- Before the first release, we must decide which version becomes the first
  supported one, and add a test that keeps it readable forever.
