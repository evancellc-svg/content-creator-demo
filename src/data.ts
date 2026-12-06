/**
 * Sample data for the demo composition.
 *
 * Everything here is fictional and computed deterministically in code:
 * a hypothetical saver contributes MONTHLY dollars for YEARS years at a
 * hypothetical ANNUAL_RATE. The series is derived from the future-value
 * formula below, never hand-typed, so the chart, the end-card numbers,
 * and the script gate all read the same source of truth.
 */

export const MONTHLY = 100; // dollars per month (sample)
export const ANNUAL_RATE = 0.05; // hypothetical annual return (sample)
export const YEARS = 20;

/** Future value of monthly contributions, sampled once per year. */
export function growthSeries(): Array<[number, number]> {
  const r = ANNUAL_RATE / 12;
  const pts: Array<[number, number]> = [[0, 0]];
  for (let year = 1; year <= YEARS; year++) {
    const n = year * 12;
    const fv = MONTHLY * ((Math.pow(1 + r, n) - 1) / r);
    pts.push([year, Math.round(fv)]);
  }
  return pts;
}

export const SERIES = growthSeries();
export const END_VALUE = SERIES[SERIES.length - 1][1];
export const CONTRIBUTED = MONTHLY * 12 * YEARS;

/** Timed caption cards (seconds). Caption-only render: no audio track. */
export const CAPTIONS: Array<{ start: number; end: number; text: string }> = [
  { start: 0.0, end: 2.6, text: "Sample data: what steady saving can look like." },
  { start: 2.6, end: 5.4, text: `Saving $${MONTHLY} a month, every month.` },
  {
    start: 5.4,
    end: 8.6,
    text: `At a hypothetical ${(ANNUAL_RATE * 100).toFixed(0)}% annual return, growth compounds.`,
  },
  {
    start: 8.6,
    end: 11.2,
    text: `After ${YEARS} years: $${END_VALUE.toLocaleString("en-US")} from $${CONTRIBUTED.toLocaleString("en-US")} contributed.`,
  },
];
