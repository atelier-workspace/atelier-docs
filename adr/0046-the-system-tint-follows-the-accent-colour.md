# ADR 0046: The "System" tint follows the system's accent colour

- **Status**: accepted (2026-12-05)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0044](0044-a-flat-visual-system-with-tints-and-dark-mode.md)
  (a "System" choice before the seven tints, and the default),
  [ADR 0016](0016-device-preferences.md) (`tint = system` in
  `preferences.txt`).
- **Implementation**: 2026-12-05, `theme/tint_choice.rs`,
  `theme/active.rs`, `system_accent.rs`, `preferences.rs` and
  `editor/settings.rs` in the desktop app; on Linux (GNOME, KDE), the
  desktop portal, 2026-12-05.

## Context

macOS and GNOME let the user pick an accent colour for the whole system
(macOS: Multicolour, blue, purple, pink, red, orange, yellow, green,
graphite; GNOME 47 and later: blue, teal, green, yellow, orange, red,
pink, purple, slate). Atelier has its own seven tints (ADR 0044). Alexandre
asked for a "System" tint that follows the system's accent, the way the
"System" appearance follows light and dark mode.

The accents are not Atelier's tints: the app must pick the tint nearest
to whatever colour the system gives, including colours added in later
versions of the systems.

## Options

1. **A table per system** (macOS's "green" is Sage…): exact, but it breaks
   on an accent it doesn't list and needs a table per system.
2. **The nearest tint by colour** (chosen): the accent is turned into
   OKLCH; a grey gives Carbon, any other colour the tint whose hue is the
   closest around the colour wheel. One rule for every system and every
   future accent.
3. **Draw the app in the exact accent colour**: the palette's rules
   (ADR 0044) are tuned per tint; an arbitrary hue would not keep their
   contrasts.

How the app hears of a change, on macOS:

- **A system notification** (`NSSystemColorsDidChangeNotification`): live,
  but needs an observer written against the Objective-C runtime.
- **Read again when a window comes back to the front** (chosen): the user
  changes the accent in the System Settings, outside the app, so Atelier
  is in the background meanwhile; reading the colour again when it comes
  back is enough, and needs nothing but GPUI.

## Decision

- The "Tint" setting is a `TintChoice`: `System`, or one of the seven
  tints. **`System` is the default**: with macOS's default accent
  (Multicolour, a blue) it gives Blue, the default of ADR 0044.
- `System` gives the tint nearest to the accent: under a chroma of 0.05,
  Carbon; otherwise the nearest of Blue (252°), Sage (155°), Lilac (295°),
  Blush (5°) and Sand (70°). Ink is never picked: it is too close to Blue.
  Blush catches at 5° rather than its own 15°, so a red goes to Blush and
  an orange to Sand.
- Where the system gives no accent (Windows, GNOME before 47, a desktop
  without the portal), `System` is Blue.
- macOS: the accent is read with `NSColor.controlAccentColor`, in sRGB, at
  launch and each time the main window comes back to the front. This uses
  the `NSColor`, `NSColorSpace` and `objc2-core-foundation` features of
  `objc2-app-kit`, already a dependency (approved on 2026-12-05).
- Linux: the XDG desktop portal's `accent-color` (GNOME 47 and later,
  KDE), read with `ashpd` 0.13 (MIT, already built for GPUI with the same
  features; approved on 2026-12-05), at launch and when the main window
  comes back to the front, like on macOS. The portal answers
  asynchronously: the app starts in Blue and takes the tint when the
  answer comes. Following its `SettingChanged` signal live was left out:
  it needs a second dependency to read the stream, for a change the user
  makes while the app is in the background anyway.

| System accent | Tint |
|---|---|
| blue, Multicolour (macOS), teal (GNOME) | Blue |
| green | Sage |
| purple | Lilac |
| red, pink | Blush |
| orange, yellow | Sand |
| graphite (macOS), slate (GNOME) | Carbon |

## Consequences

- With no change, a new installation follows the system's accent.
- A device that saved a tint keeps it (`tint = blue` stays Blue): earlier
  versions always wrote the line, so "System" must be chosen once there.
- The Settings panel shows "System" before the swatches, with a dot in the
  tint it gives now; the row's name reads "System · Sage".
- The tests check every accent of both systems against its tint.
