# ADR 0006: GPUI from Zed's repository, pinned to one commit

- **Status**: accepted (2026-10-31)
- **Revised on 2026-11-23** (no ADR; see the [design page](../product/design.fr.md)): the interface uses San Francisco, the system font, on macOS, and Inter only on Linux.
- **Deciders**: Alexandre, Claude
- **Implementation**: `atelier-desktop/Cargo.toml` (2026-10-31). Study:
  [Is GPUI right for Atelier's interface?](../research/gpui-evaluation.md)

## Context

The desktop app is built with GPUI, Zed's interface library. Its last
release on crates.io, 0.2.2, dates from October 2025. Since then Zed has
changed GPUI every day, and fixed things we need:

- the macOS system font was drawn with clipped letters (fixed in March
  2026);
- screen reader support (AccessKit, for VoiceOver) was added;
- pinch gestures, popovers, focus rings, a text rendering setting.

We also wanted to know whether GPUI is good enough overall: text quality,
whiteboard, stability, native look, transforms, accessibility. The study
answers yes for an app that looks the same on every OS, like Zed or Notion.

## Options considered

### A. Stay on GPUI 0.2.2 from crates.io

- ✅ A fixed, published version.
- ❌ Clipped system font, no accessibility, a year of fixes missing, and no
  sign of a new release.

### B. GPUI from Zed's repository, pinned to one commit

- ✅ Every fix, including the ones above.
- ✅ Pinned: nothing changes until we update on purpose.
- ⚠️ GPUI changes daily: updates may need small fixes (a year of changes
  cost 12 small compile fixes). The first build downloads Zed's repository.

### C. Our own copy of GPUI 0.2.2 with the fixes we need

- ❌ We would maintain a copy of a large library alone, and miss everything
  else Zed improves.

### D. Another interface library, or one app per OS

- ❌ Kept as a fallback only: GPUI passed the tests that matter (text,
  large pages, animations, whiteboard drawing). If its support ever becomes
  poor, a native macOS app and a Linux app are the way out.

## Decision

**Option B.** `gpui` and `gpui_platform` come from
`github.com/zed-industries/zed` at one commit (`rev` in `Cargo.toml`).

- `gpui_platform` needs its `font-kit` feature on macOS, or no text is
  drawn at all.
- The interface uses **Inter** (OFL 1.1), and serif blocks **Source Serif
  4** (OFL 1.1, added 2026-11-20), shipped inside the app
  (`atelier-desktop/assets/fonts/`), so text is sharp and identical on macOS,
  Windows and Linux. Apple's San Francisco may not be shipped in an app.
- One design for every OS, drawn by GPUI. Native where GPUI uses the OS:
  menu bar, file dialogs, alerts, notifications, window blur.
- Rotation and scaling only on SVG icons and illustrations.

## Consequences

- **Updating GPUI** is a deliberate step, about once a month: change `rev`
  in both lines of `Cargo.toml`, fix what breaks, then run
  `scripts/check.sh`, `--stress --scroll-test` and the examples (`fonts`,
  `motion`, `whiteboard`) before committing.
- Deprecated names warn before they disappear (our lints turn the warnings
  into errors, so we see them at once).
- The first build is longer (Zed's repository is large); later builds are
  cached.
- The whiteboard needs memory work before it holds thousands of strokes on
  screen (simpler strokes when zoomed out, cached tiles): to plan with the
  whiteboard feature.
- Accessibility (VoiceOver) becomes possible through GPUI's AccessKit
  support; to plan later.
