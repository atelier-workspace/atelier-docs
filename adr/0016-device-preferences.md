# ADR 0016: Device preferences for the app's look

- **Status**: accepted (2026-11-23)
- **Revised by**: [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md) (the paper colours become the app's tints), [ADR 0046](0046-the-system-tint-follows-the-accent-colour.md) (`tint = system`).
- **Deciders**: Alexandre, Claude
- **Implementation**: `preferences.rs` and `PaperColor` in `theme.rs`, in the
  desktop app.

## Context

The user can tint the app's paper with one of eight colors. That choice must
survive a restart. The workspace settings (ADR 0014) are the existing place
for choices, but a new field there raises their format version, and without
migrations before the first release (ADR 0009) existing workspaces would be
refused.

## Options

1. **In the workspace settings**: the color would follow the workspace and
   its future sync, but every existing workspace would stop opening.
2. **In a file of the app, per device**: no change to the core or to the
   user's data. Each computer keeps its own look.
3. **Not saved**: simplest, but the choice is lost at each launch.

## Decision

Option 2. The app's data folder holds `preferences.txt`, one `name = value`
per line. Values use stable keys (`sage`), not the names shown to the user,
which will be translated. No new dependency.

## Consequences

- The paper color applies to every workspace on this device.
- The file is not encrypted, so it must only ever hold display preferences,
  never content from a workspace.
- A missing or damaged file brings the default look back, without an error.
- A per-workspace color would be a later, separate decision.

## Later additions

- **Window buttons side** (2026-11-29, `window_buttons_side`, Linux only):
  where the app draws the minimize, maximize and close buttons, as Linux
  leaves that to the app. `left` (the default: close first, then minimize
  and maximize), `right` (minimize, maximize, then close), or `system`
  (the desktop's own `button-layout` setting, in its order, followed live;
  the buttons go right when the desktop gives none). Chosen in the Settings
  panel; implemented in `window_frame.rs`. The row is hidden on macOS and
  Windows, which draw their own buttons.
- **Tint and appearance** (2026-12-04, [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)):
  `paper_color` gives way to `tint` (`blue`, the default, `ink`, `sage`,
  `lilac`, `blush`, `sand`, `carbon`), and `appearance` (`system`, the
  default, `light` or `dark`) sets light or dark mode; `system` follows
  the system's appearance live. An earlier `paper_color` line is ignored:
  the app opens in Blue. Implemented in `preferences.rs` and `theme/`.
- **System tint** (2026-12-05, [ADR 0046](0046-the-system-tint-follows-the-accent-colour.md)):
  `tint` also takes `system`, now the default: the tint nearest to the
  system's accent colour. An earlier `paper_color` line now gives
  `system`.
