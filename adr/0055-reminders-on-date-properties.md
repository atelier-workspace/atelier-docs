# ADR 0055: Reminders on Date properties, and the first workspace upgrade

- **Status**: accepted (2026-12-10)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0054](0054-date-panel-and-reminders.md) ("not included:
  reminders on Date properties") and
  [ADR 0009](0009-no-migrations-before-first-release.md), for this one
  change.

## Context

A date in the text has the date panel (calendar, time, end date, reminder).
A row's "Date" property was still a text field, without reminders. Giving it
reminders means saving one more thing in each date value, so the saved
format changes: property values go from format 2 to 3, and the database
layout from 11 to 12.

ADR 0009 says older workspaces are then refused. Alexandre now keeps real
data in layout 11 (Atelier 0.0.6).

## Options

1. Refuse layout 11, as ADR 0009 says: simple, but the data is lost or has
   to be imported again.
2. Upgrade layout 11 when the workspace opens, with the migration machinery
   of [ADR 0037](0037-data-migrations-from-the-first-release.md).
3. Give the new panel to Date properties without reminders: no format
   change.

## Decision

Option 2.

- `PropertyValue::Date` gains `reminder: Option<Reminder>`.
- The first migration step, `storage/migrations/layout_12.rs`, rewrites the
  property values with "no reminder". It keeps frozen copies of the value
  types of format 2.
- `FIRST_RELEASED_SCHEMA_VERSION` is 11: the layout of 0.0.6 is the oldest
  one ever upgraded. Older ones are still refused.
- As for any upgrade, the workspace is backed up first. Atelier 0.0.6 can't
  open it afterwards.
- A "Date" cell opens the date panel. An empty cell stays empty until a day
  is chosen or confirmed.
- A row's date reminders ring like those of the text: `Page::reminders`
  includes them, so the index and the scheduling needed no change.

## Consequences

- From now on, every format change comes with a migration step (ADR 0037),
  without waiting for 0.1.
- A value kept hidden on a page that left its database still rings.
- The frozen types reuse the property snapshot (`Property`): a change to its
  saved shape must freeze it too, in this step.
