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

- On macOS, a floating window is hidden when its app isn't in front. Atelier
  turns that off, so the window stays while the user is in their password
  manager.
- On Linux, nothing guarantees the window stays above the others.
- **Open point**: the workspace is created before the first screen, and the
  phrase can't be computed again. Quitting before the phrase screen loses it
  for good, and each screen added before it makes that easier. To be solved
  before the onboarding is released.
