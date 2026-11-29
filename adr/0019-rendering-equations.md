# ADR 0019: Rendering equations with latex-rust, as SVG

- **Status**: accepted (2026-11-27)
- **Deciders**: Alexandre, Claude
- **Implementation**: `editor/equation_render.rs` in the desktop app. The
  core is untouched: it keeps each equation's LaTeX source
  (`TextStyle::Equation`, ADR 0013).

## Context

Inline equations (ADR 0013) were drawn as their LaTeX source. Drawing them
as formulas needs a math layout engine: a new dependency. A spike, in a
throwaway project outside the repositories, rendered 20 common equations
(fractions, roots, sums, integrals, matrices, `cases`, accents,
`underbrace`, `\mathbb`, `\mathcal`) with each candidate.

## Options

| | latex-rust 3.0 | Typst 0.15 + mitex 0.2 |
|---|---|---|
| Equations rendered (of 20) | 20 | 18 |
| Time per equation | ~0.5 ms | ~1.4 ms |
| Size of a minimal program | 2.8 MB (math font included) | 43.8 MB |
| Release build | 11 s | 3 min |
| Output | SVG or PNG, directly | PNG, through a full typesetter |
| License | MIT OR Apache-2.0; STIX Two Math font, OFL 1.1 | Apache-2.0 |
| Maturity | young (September 2026), one author | Typst mature; mitex last released in 2024 |

- **latex-rust**: pure Rust, TeX layout rules, renders LaTeX math directly.
  Minor flaws seen: `\vec` arrows a bit long, tight integral limits in text
  style. Risk: a young project with one author.
- **Typst + mitex**: beautiful output, but mitex (LaTeX → Typst) calls
  functions of a separate Typst package, lags behind Typst (`diff` is now
  `partial`) and broke the alignment of `cases`. Heavy.
- **ReX** isn't published on crates.io; **katex-rs** outputs HTML, which
  would need a browser to draw.

## Decision

- **latex-rust**, used only by the desktop app, behind one module
  (`equation_render`): another engine would replace that file alone.
- **SVG**, not PNG: the editor paints the SVG with GPUI's `paint_svg`,
  which rasterizes it at the screen's resolution (sharp on Retina, at any
  zoom) and fills it with the text's color, so equations follow the theme
  and a ticked to-do's muted text. LaTeX colors (`\color`) are therefore
  not shown.
- An equation is laid out once per source (cached), at a size of one point:
  its width, height and baseline are then in em, valid for every block's
  font size.
- In the text, the equation takes the room of its width: typographic
  spaces (em, en, thin, hair) whose widths add up to it. The block's
  canvas paints the SVG there, on the text's baseline. The cursor, clicks
  and the selection keep working on that room, as they did on the source.
- A source latex-rust can't read is drawn as before: its LaTeX, so nothing
  is lost and it can be fixed.

## Consequences

- A new dependency of the desktop app (latex-rust, MIT OR Apache-2.0,
  embedding the STIX Two Math font under the OFL).
- Equations are drawn in STIX Two Math, next to the text's Inter.
- An equation taller than the line (a fraction) may overflow it a little:
  lines don't grow for equations yet.
- Block equations (a whole line, display style) can come later with the
  same module.
