# ADR 0044: A flat visual system, with tints and a dark mode

- **Status**: accepted (2026-12-04)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0016](0016-device-preferences.md) (the paper colours
  become the app's tints), [ADR 0042](0042-the-window-on-the-dot-grid.md)
  (the colour of the sheet, of the dots and of the page's outline).
- **Implementation**: 2026-12-04, the `theme/` module (palette, tints,
  appearance), `editor/material.rs`, `editor/menu.rs`, `preferences.rs`
  and `editor/settings.rs` in the desktop app. The reference is the
  specimen `design-protos/palette-specimen.html` (outside the
  repositories, like the other prototypes). The appearance is a setting
  (System, Light, Dark), see ADR 0016.
- **Revised by**: [ADR 0045](0045-secondary-text-reads-at-body-text-contrast.md)
  (`text-muted` in light mode), [ADR 0046](0046-the-system-tint-follows-the-accent-colour.md)
  (a "System" tint, the default).

## Context

The app's colours all live in `theme.rs` (95 functions), but as raw values
with no system behind them: a warm dark grey text, a system blue accent,
greys picked one by one, and two more blues of their own (the "New" button,
the search field's outline). The paper colour the user picks only tints the
sheet and the floating sidebar, so changing it barely changes the app, and
a dark mode would mean choosing all 95 values a second time.

Alexandre wanted a visual rework that keeps today's look (Natural paper,
the dot grid, the grain, the frosted sidebar), stays elegant and coherent
across the whole app, and can be declined in several tints and in dark mode.
We iterated on an HTML specimen of the app's window until every rule below
was settled.

## Options

1. **Hand-pick each value**, per tint and per mode. Full control, but 95
   values times 7 tints times 2 modes, and no guarantee they stay coherent.
2. **Derive the palette from a few inputs** (chosen): one hue, one grey
   strength and the mode give every colour, through fixed rules in
   OKLCH. A tint is a hue plus, at most, its own accent; dark mode is a
   second set of rules over the same inputs.
3. **Adopt an existing palette library** (a crate of ready-made scales):
   less to design, but it imposes its look and is a new dependency.

## Decision

### Principles

- **Flat by default.** The window, the page, blocks and buttons cast no
  shadow. They stand apart by a **1 px stroke**, a grey pulled slightly
  toward the tint, like a technical drawing.
- **The sheet is textured**: the dot grid and the app's grain, as today.
  The pinned sidebar sits on it, without a panel.
- **Paper is what floats**: the floating sidebar and the menus, and nothing
  else. They are the only things with a shadow.
- **One accent, and a CTA colour derived from it.** The accent (links,
  focus, selected text) is vivid. The CTA colour (buttons that act:
  "Update Atelier", "New", "Restore"; loading; the workspace dot) has the
  same hue, fuller and calmer; its soft version serves secondary actions
  ("What's new?"). Red stays for destructive actions and errors.
- **Text stays nearly neutral.** The greys take the tint at a strength of
  0.001: the strokes and the accent carry the colour, not the text.

### How colours are computed

Colours are written in **OKLCH** (lightness, chroma, hue), where a step of
lightness looks the same in every hue, so a rule holds for every tint. The
inputs are:

- `hue`: the tint's hue;
- `tint` = **0.001**: how much of the hue the greys take, as chroma;
  derived steps `c0 = 0.3 × tint`, `c1 = tint`, `c2 = 1.6 × tint`,
  `c3 = 2.2 × tint`;
- `sc`: how much of the hue the strokes and dots take (1, or 0.25 for
  Carbon);
- the mode, light or dark.

The values below are `oklch(lightness chroma hue)`; "text 6 %" means the
text colour at 6 % opacity.

| Token | Role | Light | Dark |
|---|---|---|---|
| `app-bg` | the sheet | `.975 c1` | `.19 c3+.004` |
| `page` | the page | `.998 c0` | `.215 c3+.002` |
| `paper` | the Paper material | `.962 c2+.006` | `.26 c3+.008` |
| `field` | search field, favourite tiles | `.935 c2` | `.27 c3+.004` |
| `text` | main text | `.32 c2` | `.92 c1` |
| `text-muted` | secondary text, dates, shortcuts | `.60 c2` | `.68 c2` |
| `icon` | icons | `.55 c2` | `.66 c2` |
| `placeholder` | hint in an empty block | text 30 % | text 30 % |
| `stroke` | page and window outline, separators | `.86 .013·sc` | `.34 .018·sc` |
| `stroke-soft` | lines inside (tables, code, callouts) | `.91 .009·sc` | `.29 .013·sc` |
| `stroke-strong` | checkboxes, mention underlines | `.72 .028·sc` | `.48 .034·sc` |
| `dot` | the grid's dots | `.80 .011·sc`, 70 % | `.40 .018·sc`, 70 % |
| `hover` | hovered row | text 6 % | text 6 % |
| `selected-row` | the open page's row | text 8 % | text 9 % |
| `selection` | selected text | accent 20 to 22 % | accent 28 to 30 % |
| `danger` | destructive actions | `.60 .18 25` | `.70 .16 25` |
| `code-bg` | code block, inline code | `.968 c2+.004` | `.245 c3+.006` |
| `callout-bg` | callout | `.97 c2` | `.25 c3+.004` |

The tooltip is the one inverted surface (dark in light mode, light in dark
mode). The notice and Bin bars keep their red and yellow, at the same
lightness in both modes. Select options keep their own hues.

### Tints

The user picks one tint per device, in the Settings panel, as round
swatches. Each sets the hue; Blue, Ink and Carbon also set their own accent
and CTA.

| Tint | Hue | Accent, light / dark | CTA, light / dark |
|---|---|---|---|
| **Blue** (default) | 252 | `.56 .165 258` / `.72 .13 255` | `.54 .13 256` / `.70 .12 255` |
| **Ink** | 264 | `.50 .14 264` / `.75 .10 264` | `.47 .10 264` / `.73 .08 264` |
| **Sage** | 155 | `.60 .15 155` / `.72 .12 155` | `.62 .085 155` / `.70 .085 155` |
| **Lilac** | 295 | the same rule | the same rule |
| **Blush** | 15 | the same rule | the same rule |
| **Sand** | 70 | the same rule | the same rule |
| **Carbon** | 265 | `.44 .008` / `.82 .006` | `.40 .008` / `.80 .006` |

Blue is a cobalt, deeper than a system blue, with a denim CTA. Ink leans
toward indigo. Carbon is the "black" tint: a pencil's graphite, matte, with
almost no hue, its strokes at a quarter of the hue. The CTA has a white
label in light mode and a dark one in dark mode; a hover darkens it in light
mode and lightens it in dark mode. A ticked to-do has a **white tick** on
its own fill (`check`): the accent in light mode, a deeper accent in dark
mode (`.56 .15 258` for Blue), so the tick stays legible.

### Paper

- **Floating sidebar** (both modes) and **menus in dark mode**: the paper
  colour at 72 % (78 % in dark mode) over a 20 px blur; a diagonal sheen
  from white at 38 % (5 % dark) to nothing at 42 % of the diagonal; a 1 px
  highlight along the top, white at 75 % (3 % dark, or it reads as a
  thicker stroke); the grain; the `stroke` outline.
- **Menus in light mode** look like tracing paper: the surface at 92 % over
  a 24 px blur, with what lies under it washed out (about 40 % less colour,
  slightly lighter). The menu's layout follows the Figma "Menu": 240 px
  wide, 8 px of padding, 2 px between rows, 12 px corners.
- **The only shadow** of the app: `0 6px 24px`, black at 10 % (45 % in dark
  mode, or it doesn't show).
- **Inside the paper**, the greys of fields, hovers and the open page take a
  little of the hue: `.52 .045·sc` at 8 to 12 % in light mode, `.82 .04·sc`
  at 8 to 12 % in dark mode.

### Grain

The app's own tile (`assets/textures/paper-grain.png`), drawn as today:
6 % over the sheet, 5 % over the paper, in both modes. The page has no
grain.

## Consequences

- **`theme.rs` changes shape.** Free functions returning constants become
  a palette computed from the tint, the grey strength and the mode, kept as
  GPUI global state and rebuilt when one of them changes. A small OKLCH to
  sRGB conversion in `theme.rs` turns the values into `Hsla`, with no new
  dependency.
- **Everything is buildable in GPUI**: borders, `BoxShadow`, two-stop
  `linear_gradient` for the sheen, the grain tile, `Hsla::opacity` for the
  transparent tokens, `window.appearance()` and `observe_window_appearance`
  for dark mode. GPUI has **no blend modes** and no backdrop filter: the
  grain stays a plain overlay (which is why dark mode keeps the same
  grain), and the blur stays the app's redrawn smudges (ADR 0015). The
  tracing-paper menu means wider, paler smudges and a more opaque paper;
  washing out the colour of a cover under a menu needs its own work.
- **The device preference changes**: the eight paper colours (Natural, Ice,
  Mist, Sage, Lilac, Blush, Sand, Slate) become the seven tints. A
  `preferences.txt` naming a colour that no longer exists falls back to
  Blue, as ADR 0016 already does for a damaged file. No workspace data
  changes, so no format version is raised.
- **The sheet no longer takes the paper colour** (ADR 0042): it is the
  near-neutral `app-bg`, and the dots and the page's outline come from the
  stroke tokens instead of a neutral grey and `#CBD8DB`.
- Sage, Lilac, Blush and Sand use the general rule for their accent and CTA;
  they will likely need their own values, like Blue, Ink and Carbon, once
  seen in the app.
- **Not decided yet**: whether dark mode follows the system's appearance,
  is a setting, or both; and the sizes, which stay those of ADR 0042 (the
  specimen's are approximate).
