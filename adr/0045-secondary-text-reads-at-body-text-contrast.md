# ADR 0045: Secondary text reads at body-text contrast

- **Status**: accepted (2026-12-04)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)
  (the lightness of `text-muted` in light mode).
- **Implementation**: 2026-12-04, `theme/palette/light.rs` in the desktop
  app; the test `secondary_text_and_icons_stay_legible` asks 4.5.

## Context

ADR 0044 sets the secondary text (`text-muted`: dates, shortcuts,
descriptions in the Settings panel) at lightness `.60 c2` in light mode.
Once the palette was in code, its tests measured that grey on the page:
a contrast of about 3.9:1. The Web Content Accessibility Guidelines (WCAG
2, level AA) ask 4.5:1 for body text and 3:1 only for large text. Atelier's
secondary text is small (menu shortcuts, dates in tables), so 3.9 is too
pale. In dark mode, `.68 c2` already passes 4.5.

## Options

1. **Keep `.60`** and accept 3.9:1: the softest look, closest to the
   specimen, but small grey text is hard to read for many people.
2. **`.56`**: 4.6:1, just over the line; a tint or a rounding change could
   push it back under.
3. **`.55`**: 4.8:1, with a margin; the same lightness as the icons in
   light mode.

## Decision

Option 3: in light mode, `text-muted` is `.55 c2`. The palette's test asks
4.5:1 of the secondary text on the page, for every tint, in both modes.
Every other value of ADR 0044 stays.

## Consequences

- Secondary text is a little darker in light mode; the hierarchy between
  text (`.32`) and secondary text stays clear.
- Secondary text and icons share their lightness in light mode.
- A future change of the page's colour or of `text-muted` fails the test
  if it falls under 4.5:1.
