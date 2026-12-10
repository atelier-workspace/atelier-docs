# ADR 0014: Dates and reminders

- **Status**: accepted (2026-11-22)
- **Since then**: decided on 2026-11-29: a task is a page, with no object of its own, and a reminder is a notification the app sends. Reminders (step 5b-2) were designed on 2026-11-30, then **paused**.
- **Revised by**: [ADR 0054](0054-date-panel-and-reminders.md) (the date
  panel, end dates, reminders resumed on 2026-12-08),
  [ADR 0058](0058-the-roadmap-in-three-versions.md) (no tasks, no
  "Upcoming" view).
- **Deciders**: Alexandre, Claude
- **Implementation**: step 5a (dates in the text) and step 5b-1 (the
  Settings panel) done on 2026-11-22. To come: step 5b-2 (reminders), then
  step 5c (system notifications and an "Upcoming" view).

## Context

Daily notes need dates in the text ("call the bank `@friday`") and
reminders on them, as in Notion (step 5 of the plan of
[ADR 0013](0013-text-styles-mentions.md)). Alexandre wants a friendlier
reminder experience than Notion's: typing what you mean
(`@remind me next thursday`, `@remind me at 5pm`), and a small panel with a
reminder toggle and the date.

Three questions:

1. How a date is kept: with a time zone, or not.
2. Which library does the calendar arithmetic (weekdays, month lengths,
   "next monday", today's date).
3. How a date sits in the text.

## Options

**Time zone**

1. **Floating dates**: a day on the calendar, and maybe a time of day, with
   no time zone. "9:00 AM" means 9:00 AM wherever the user is that day.
2. **Instants**: a moment in UTC plus the zone it was written in; travelling
   moves the time shown.

**Library**

1. **`jiff`** (Andrew Gallant, author of `regex` and `ripgrep`; Unlicense OR
   MIT): modern, careful API, time zones and daylight saving built in.
2. **`chrono`**: older and very common; its API is easier to misuse and its
   time zones are a separate crate.
3. **`time`**: sound, but poorer for calendar arithmetic.
4. **Writing it ourselves**: fine for days, risky for time zones and
   daylight saving, which reminders need.

**In the text**

1. **A third inline object** (after mentions and equations): one
   `INLINE_OBJECT_CHARACTER` with a `TextStyle::Date` mark.
2. **Plain text recognized when drawn**: every edit would have to re-read
   the text, and a date couldn't hold a reminder.

## Decision

- **Floating dates** (option 1): what notes and personal reminders mean,
  and what Notion and calendars do for all-day events.
- **`jiff`** in the core only (not a UI library, so the boundary of the core
  holds). Saved pages keep **our own** small struct, `CalendarDate` (year,
  month, day, optional `TimeOfDay`: hour and minute), never `jiff`'s types:
  the saved format doesn't depend on a library.
- **An inline object**: `TextStyle::Date { date }`, added last to the list
  of styles, so the page format stays at 6. Everything the inline objects
  already do comes for free: the cursor steps over it at once, it is never
  joined with its neighbour, `Page::validate` checks it (a date must be a
  day of the calendar), and a block that can't keep styles (code, the
  title) gets its ISO text (`2026-12-25`).

### Step 5a, dates in the text (done)

- The `@` menu lists the pages, then **Today, Tomorrow, Yesterday**, and the
  date the query reads as. A query that reads as a date (`@dec 25 at 5pm`)
  lists the dates first. The menu stays open while the query may still
  become a date (`@d`, `@dec 2`: `CalendarDate::may_become_a_date`), with a
  hint when nothing matches yet.
- `CalendarDate::parse` reads, in English for now: `today`, `tomorrow`,
  `yesterday`; a weekday (`friday` is the coming one, today included;
  `next friday` after today; `last friday` before); `in 3 days` (weeks,
  months, years); `dec 25`, `25 dec 2027`, `December 25th, 2027`,
  `2026-12-25`; each optionally followed by a time (`at 5pm`, `5:30 pm`,
  `17:45`, `noon`, `midnight`). A time alone is today; a month and day
  without a year are in the current year. A bare number (`5`) is never a
  time, since it could be a day.
- The page draws `@` and the label seen from today: `@Today`,
  `@Tomorrow at 5:00 PM`, `@Dec 25`, `@Jan 2, 2027`, in the muted text
  color. The editor takes today's date again at each frame, so labels
  follow the days.
- A click opens the **date panel**: a field holding the date written out
  (`2026-12-25 17:00`), all selected, so typing anything the `@` menu
  understands replaces it, with what the typed text means shown below.
  Enter applies, an empty field removes the date, Escape cancels.
- Markdown writes the ISO form (`2026-12-25 17:00`); Markdown read back has
  no dates, only that text (like mentions).

### Step 5b, reminders (designed 2026-11-22)

- **Typing**: `@remind me next thursday`, `@remind me at 5pm` puts a date
  with a reminder, from the `@` menu.
- **The date panel** gets a "Remind me" toggle and when to ring: on a date
  with a time, at time, 5 min, 15 min, 1 hour or 1 day before; on a date
  without a time, on the day or 1 day before, at the default reminder
  time.
- **Default reminder time**: 8:00 AM, changed in the app's settings
  (step 5b-1, below).
- **Color**: a date is muted; a date with a reminder takes the accent
  color; once its reminder has passed it turns red, as in Notion, unless
  the to-do holding it is checked.
- **Index**: the page index keeps each page's reminders (as it keeps
  mentions for backlinks), so the app finds the coming ones without
  opening every page (`Workspace::upcoming_reminders`).

Order: **5b-1** the settings page, with the default reminder time (done);
**5b-2** the reminders, whose index changes the database layout, so
workspaces are recreated then
([ADR 0009](0009-no-migrations-before-first-release.md)).

**Settings (step 5b-1, done 2026-11-22)**: a Settings panel (Cmd+, or the
"Settings" entry above the trash), with the default reminder time.
Settings come at two levels, as in VS Code:

- **workspace settings** (`WorkspaceSettings`, starting with the default
  reminder time) live in the workspace's encrypted database, as a `meta`
  row in their own versioned format: a new setting changes that format,
  not the tables, so no workspace is recreated for it. They follow the
  pages when sync comes, and each workspace has its own. Changing one is
  saved like an edit but is not a step of undo;
- **app settings** (theme, language, shortcuts) don't need encryption: a
  plain file of the app will hold them when the first one comes.

This revises the decision of 2026-10-25 (every setting in a file edited by
hand, as in VS Code and Zed): Alexandre doesn't need hand editing; settings
will instead be **imported and exported** as a file (JSON or TOML, designed
later with its dependency).

### Step 5c, notifications and "Upcoming"

System notifications (a dependency to choose then) and a view listing the
coming reminders.

## Consequences

- The core depends on `jiff`; the apps don't need to.
- A date means the same day and time on every computer, whatever its time
  zone. A reminder set for 9:00 AM rings at 9:00 AM local time, even after
  travelling, which is what personal notes expect; a meeting across time
  zones would need instants, which we don't need for now.
- The date panel is a text field, not a calendar grid: quick to build and
  to use from the keyboard. A month grid can come with the visual rework.
- Labels and the words `parse` reads are English; translations come with
  i18n.
