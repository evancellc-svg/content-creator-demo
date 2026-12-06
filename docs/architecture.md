# Architecture notes

## Pipeline

```
script.md ──> script_gate.py ──> composition (TSX) ──> lint_composition.py ──> remotion render ──> frame QA
              (G1-G8, blocks)                            (C1-C4, blocks)                          (human)
```

Two automated gates run before any render starts, and a human frame
check runs after. The gates exist because each one corresponds to a
defect class that is cheap to catch mechanically and expensive to catch
by eye after a render:

- **Script gate** catches content defects: unsourced numbers, figures
  that disagree with the model or with each other, hooks that promise
  absolutes the caveat beat would have to retract, advice language,
  a missing mechanism, a missing disclaimer.
- **Composition lint** catches visual defects: arrowheads stationed at
  their destination while the shaft is still drawing, hand-rolled line
  drawing that bypasses the shared arrow component, remote images
  (renders must be reproducible offline), and color emoji (tofu in
  headless Chrome).
- **Frame QA** catches what neither gate can see: arrows pointing the
  wrong way, labels on the wrong curve, payoff moments missing. Sample
  frames at the exact payoff second, not on a coarse grid.

## Single source of truth for numbers

`src/data.ts` computes the series from a formula. The chart geometry,
end labels, captions, and the script gate's recomputation all derive
from the same three inputs (monthly, rate, years). Changing an input
changes every surface at once; the gate fails until the script's claims
match the new math. Numbers are never typed twice.

## Correct-by-construction components

`DrawnArrow` positions its head at the point along the polyline at the
current draw progress, rotated to the segment direction there. Head and
line tip are the same point by construction, so the stationed-head
defect cannot occur. The lint enforces that every drawn line goes
through this component — prevention at the component level, enforcement
at the lint level.

## TTS seam

The demo renders caption-only. To add voiceover:

1. Generate speech from the script beats with any TTS engine (local
   engines keep the pipeline key-free).
2. Save the audio under `public/` and reference it with Remotion's
   `staticFile()` + `<Audio>`.
3. Re-time the caption cards in `src/data.ts` to the audio (word-level
   timings from a transcription pass work well).

The script gate is unchanged: it checks the script, not the audio.

## Scaling the pattern

New videos start from the same composition shape: a `data.ts` that
computes its series, a composition that draws from it, a script that
passes the gate, and a lint-clean src dir. The gates are stdlib Python,
so they run in any CI without extra dependencies.
