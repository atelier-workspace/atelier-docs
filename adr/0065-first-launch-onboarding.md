# ADR 0065: the onboarding of a new workspace

- Status: accepted
- Date: 2026-12-14

## Context

A new workspace showed one screen: its 24-word recovery phrase, explained
in one paragraph. Nothing presented the app, and nothing let the user set it
up before the editor opened.

## Options

1. Keep the single screen and rewrite its text.
2. Full-size screens inside the main window.
3. A small window of its own, one screen at a time, above the other windows.

## Decision

Option 3, at 960 × 600, from a clickable prototype
(`design-protos/onboarding-proto.html`): welcome, appearance, import,
updates, then the recovery phrase (explanation, words, check). The interface
language joins it when translations exist.

It is built in steps; the first one has the welcome screen and the existing
phrase screen.

## Consequences

- On macOS the window is an ordinary one raised above the others, not a
  floating panel: a panel is hidden when its app isn't in front, and can't
  come back from the app's Dock icon once minimised there.
- On Linux, nothing guarantees the window stays above the others.
- On macOS the words can be printed through the system's print panel. Atelier
  writes no file; a printed page or a saved PDF is the user's to look after.
- The window is only above the others **until the first click or key**: it
  must be seen at launch, not be in the way afterwards. The app declares the
  strip along its top edge that moves it.
- The import screen only **records** what was chosen, after checking that the
  files are an export of that app. The editor runs the import once open, so
  the onboarding writes nothing and the import keeps its usual progress,
  report and undo. Rejected: asking only for the app, then opening the import
  window in the editor (the user would choose the files afterwards).
- The workspace is created **only after the phrase is confirmed**: opening
  an empty folder gives a `NewWorkspace`, which holds the phrase in memory
  and writes nothing until `create`. Quitting before the end leaves no
  workspace, and the next launch makes another phrase. Rejected: deleting
  and recreating an unconfirmed workspace (the app would delete files by
  itself), and keeping the phrase in the keychain until confirmed (the
  phrase is stored nowhere). The saved format doesn't change.
