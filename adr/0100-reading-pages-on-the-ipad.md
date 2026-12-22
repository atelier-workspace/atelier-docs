# ADR 0100: Reading pages on the iPad

- **Status**: accepted (2026-12-22)
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-core`: `workspace/shown_names.rs`,
  `atelier-ffi/src/page.rs`, `workspace.rs`, `sample_page.rs`;
  `atelier-ipad`: `Page/`, `Fonts/`, `Shell/AppModel.swift`.

## Context

The iPad app ([ADR 0093](0093-the-ipad-app.md)) showed pages in its sidebar
but could not open them. With the sync ([ADR 0099](0099-sync-on-the-ipad.md)),
a computer's pages reach the iPad, so reading them is worth doing before
editing them.

## Options

1. **A SwiftUI view, read-only.** Little code, the system's text, links and
   accessibility. It would probably be replaced once pages are edited.
2. **A UIKit text view from the start**, ready for editing. Much more work
   now, on an editor whose design is not made.
3. **The desktop's editor on iOS.** Ruled out with the iPad app itself
   (ADR 0093).

## Decision

### 1. The core words the page, the app draws it

`atelier-ffi` gives a page as blocks ready to draw (`page`), and the bytes of
an image or file (`asset`). Text comes as **styled runs**, with mentions,
dates, equations and scenes already worded: Swift never computes a position
in a text. The name shown for a document that is untitled or gone is a rule
of the core (`shown_names`). Reading a page changes nothing.

### 2. A SwiftUI view over the board

A page covers the board, which stays as it was underneath. The back button
returns to the page before, then to the board. A toggle folds on screen
only: nothing is saved.

### 3. What the iPad cannot show says so

| Block | On the iPad |
|---|---|
| Database view, file | a card with its name and "Open on your computer" |
| Whiteboard embed | a card that opens the board |
| Equation | its LaTeX source (typesetting it would need a dependency) |
| Linked image | the copy kept in the workspace, never fetched from the web |
| Code | without highlighting |

A block's text is set in its font, with the desktop's files: San Francisco
for sans, Lora for serif, Lilex Nerd Font Mono for mono, code and
equations. The app ships them (about 11 MB, SIL Open Font License, licences
beside them). Apple's New York and SF Mono needed no file, but a page would
have looked different from one device to the other.

Image covers are shown, pattern covers are not.

## Consequences

- Editing pages will need another view; `page` may stay as the way to read
  them.
- A new block type does not compile until the iPad draws it: the view's
  `switch` covers every case.
- Back on a page, it is at its top and its toggles are as saved.
- The desktop's symbol icons are drawn as a plain page icon.
- The sample workspace has a "Page showcase" page, only when newly made.
