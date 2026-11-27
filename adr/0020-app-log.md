# ADR 0020: A log file, and what a crash leaves behind

- **Status**: accepted (2026-11-27)
- **Deciders**: Alexandre, Claude
- **Implementation**: `app_log.rs` in the desktop app; `log::…!` calls
  where the app reports something. The core is untouched: it reports its
  errors through what it returns.

## Context

The app only printed a few lines to the terminal (`eprintln!`). A crash
left no trace unless the app was started from a terminal, and some
crashes close it at once: a panic while macOS hands a key to the app can't
unwind, so Rust aborts. The first one was found that way (a `/file` choice
that left the cursor past the end of the text).

## Options

1. **The `log` crate** (the standard logging facade, MIT OR Apache-2.0)
   and a small file writer of our own: the app writes `log::warn!(…)`; one
   module decides where it goes.
2. **`tracing`** with `tracing-appender`: spans and structured fields,
   more than the app needs now, and more dependencies.
3. **Our own functions**, no dependency: fine for the app, but libraries
   (GPUI, later others) that log through `log` would stay unheard.

## Decision

- Option 1. The messages go to a file and, as before, to the terminal.
- **Where**: `~/Library/Logs/Atelier/atelier.log` on macOS (the Console
  app shows it), `$XDG_STATE_HOME/atelier/atelier.log` or
  `~/.local/state/atelier/atelier.log` elsewhere.
- **How much**: past 1 MB at launch, the file becomes `atelier.old.log`
  (replacing the older one): at most two files.
- **What**: one line per message, with the UTC time, the level and where
  it comes from. Info and above (debug too in debug builds).
- **Never** the content of pages: the workspace is encrypted, the log is
  not. Only events and errors (a file refused as too large, a page that
  can't be read…).
- **Crashes**: a panic hook writes the message and a backtrace to the log,
  then leaves a `crashed` mark next to it, before the usual report. At the
  next launch the mark is removed and the window says the app closed
  unexpectedly, and where the log is.

## Consequences

- A new dependency of the desktop app: `log` (MIT OR Apache-2.0).
- When asking for help after a crash, the log file holds what happened.
- The core may log through `log` later if it needs to; it doesn't today.
