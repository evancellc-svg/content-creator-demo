# content-creator-demo

Programmatic short-form video generation with [Remotion](https://www.remotion.dev/):
code-drawn compositions, data-driven charts, and pre-render quality gates.

This is a small, runnable demo of a production approach to educational
short-form video: every visual is drawn in code from numbers computed in
code, and nothing renders until the script and the composition pass
automated quality gates.

## What it demonstrates

- **Code-drawn composition** — the chart is an SVG path computed from a
  data series, labels and captions are styled text, and the trend arrow
  is a shared `DrawnArrow` component whose head rides the line tip by
  construction (no hand-placed arrowheads, no stock imagery, no emoji
  glyphs that render as tofu in headless Chrome).
- **Data-driven charts** — `src/data.ts` computes the sample series from
  a future-value formula. The curve, the end labels, the captions, and
  the script gate all read the same source of truth, so the words and
  the picture cannot drift apart. All figures are fictional sample data.
- **Quality gates before render**
  - `scripts/script_gate.py` — deterministic script checks: every
    number sourced or cut, numeric claims recomputed from the model and
    checked for consistency, no absolute promises in the hook, no
    advice language, mechanism ("why") stated, disclaimer present,
    payoff figures actually spoken.
  - `scripts/lint_composition.py` — composition checks: no stationed
    arrowheads, drawn lines must use `DrawnArrow`, no remote images,
    no color emoji.
- **Caption-only render path** — the demo renders silent with timed
  captions, so it runs anywhere with no audio assets or API keys.
  Voiceover is pluggable: generate speech with any TTS engine, drop the
  file in `public/`, and add an `<Audio>` element timed to the same
  caption cards.

## Quickstart

```bash
npm install
npm run check     # lint + script gate + unit tests (18 tests)
npm run render    # renders out/sample-growth.mp4 (12s, 1080x1920)
npm run still     # renders one frame to out/sample-growth.png
npm run studio    # open the Remotion studio to scrub the composition
```

Requirements: Node 18+ and Python 3.9+ (gates and tests are stdlib-only).
Remotion downloads a headless Chrome on first render.

## The sample video

`SampleGrowth` (12 seconds, vertical): a hypothetical saver contributes
$100/month for 20 years at a hypothetical 5% annual return. The growth
curve draws itself against a dashed "money in" line, captions narrate
the mechanism, and the end card carries the disclaimer. Sample data —
educational demo, not financial advice.

Try changing `MONTHLY`, `ANNUAL_RATE`, or `YEARS` in `src/data.ts`:
the chart, labels, and captions update together — and the script gate
will fail until `scripts/sample_script.md` claims are updated to match
the recomputed math. That failure is the point.

## Layout

| Path | What it is |
|---|---|
| `src/data.ts` | Sample model: future-value series + timed captions |
| `src/SampleGrowth.tsx` | The composition (chart, arrow, captions, end card) |
| `src/DrawnArrow.tsx` | Shared tip-riding arrow component |
| `src/Root.tsx` | Composition registration (1080x1920, 30fps, 360 frames) |
| `scripts/script_gate.py` | Deterministic pre-render script checks (G1-G8) |
| `scripts/sample_script.md` | Sample script that passes the gate |
| `scripts/lint_composition.py` | Composition lint (C1-C4) |
| `tests/` | Unit tests for the gate and the lint |
| `docs/architecture.md` | Design notes: gates, render pipeline, TTS seam |

## Verified

- `npm run check`: composition lint PASS, script gate PASS, 18/18 unit
  tests pass.
- `npm run render` produces a 12-second 1080x1920 MP4 from a clean
  `npm install` (no audio, no external assets).

## License

MIT — see `LICENSE`. Sample data is fictional; the demo is educational
only and is not financial advice.
