# ADR 0054: The date panel, end dates and reminders

- **Status**: accepted (2026-12-08)
- **Revised by**: [ADR 0055](0055-reminders-on-date-properties.md) (reminders
  on Date properties; layout 11 is upgraded).
- **Implementation**: step 1 (the date panel) on 2026-12-08
  (`dates/month.rs` in the core, `editor/date_editor.rs` in the desktop
  app). Step 2 (end dates and reminders) on 2026-12-08: `TextDate` and
  `Reminder` in the core, `Workspace::upcoming_reminders`, page format 16,
  database layout 11; "End date" and "Remind" in the panel, colours in the
  page. Step 3 on 2026-12-08: `@remind` in the `@`
  menu, and the reminders scheduled with macOS (`reminders.rs`, desktop).
  Not yet seen ringing from an installed app.
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0014](0014-dates-and-reminders.md) (the date panel was
  a text field only; reminders were paused).

## Context

A click on a date in the text opened a single text field. Alexandre wants
a date menu with a calendar, then reminders, quick to set both from the
keyboard (no reaching for the mouse) and with the mouse (as few clicks as
possible).

Typing in plain words stays the base: it is the quickest way to a date far
away, and the calendar serves the near ones.

## Options

**Moving from the date to the time** while typing a reminder:

1. Jump by itself as soon as the text reads as a date.
2. Wait for Enter or Tab.

A date is often readable before it is finished (`dec 2` on the way to
`dec 25`, `friday` before `friday at 9am`), so option 1 would move the
cursor in the middle of a word.

**Ringing while Atelier is closed**:

1. The app watches the clock itself: nothing rings once it is closed.
2. The app hands each reminder to macOS, which rings on its own.

## Decision

### The date panel

- A date field, a time field when the date has a time, what the text means,
  the month (weeks start on Monday; `Today`, `‹`, `›`), "Include time" and
  "Clear". "Include time" adds the workspace's default reminder time.
- It uses the look of the other menus, with a tick for "Include time".
- **Mouse**: a day, "Today" or "Include time" changes the page at once, one
  undo step each.
- **Keyboard**: Enter applies, or goes on to the time when the date has one
  and the sentence gave none; Tab switches fields; Cmd+Enter applies from
  anywhere; Down enters the calendar (arrows: a day, a week); Escape closes.
- The month grid is computed by the core (`CalendarMonth`), so other apps
  draw the same one.

### End dates and reminders (steps 2 and 3)

- A date can have an **end date**, to make a period; `dec 12 to dec 15`
  fills both. A reminder rings relative to the start.
- Reminder choices are those of ADR 0014. Tab reaches "Remind", where Up
  and Down choose. A date with a reminder takes the accent colour, red once
  it has rung, unless its to-do is ticked.
- While the end field has the keyboard, a day of the calendar sets the end.
- `@remind` lists ready-made reminders ("This evening", "Tomorrow", "Next
  Monday", "Custom…"): Enter takes one, **Tab** opens the panel on it.
  `@remind me friday` gives that day at the default time; Enter then goes on
  to the time in the panel, and Cmd+Enter takes it as it is.
- On macOS the reminders are scheduled with the system (option 2). Linux is
  decided later; a list of reminders inside the app is one way.
- A notification shows **the page's title only**: the system keeps it
  outside the encrypted workspace.
- After each save the app replaces every pending notification with the 64
  soonest of the **open** workspace. A click opens the page. Reminders set
  just before quitting may be lost if macOS answers after the app is gone.
- **No migration** (Alexandre's choice): the database layout changes, and
  older workspaces are refused
  ([ADR 0009](0009-no-migrations-before-first-release.md)).
- Not included: a "Date format" setting, reminders on Date properties, an
  "Upcoming" view.

## Consequences

- Step 1 changes no saved format.
- From step 2 on, an older workspace is refused: it must be created again.
