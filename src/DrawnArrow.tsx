import React from "react";

export type Pt = [number, number];

/**
 * Point + travel direction along a polyline at fraction `t` (0..1) of its
 * total length. Pure math — no DOM — so it works in Remotion's server render.
 */
export function pointAlong(points: Pt[], t: number): { x: number; y: number; angle: number } {
  const clamped = Math.max(0, Math.min(1, t));
  const segLens: number[] = [];
  let total = 0;
  for (let i = 0; i < points.length - 1; i++) {
    const len = Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]);
    segLens.push(len);
    total += len;
  }
  if (total === 0 || points.length === 0) {
    const p0 = points[0] ?? [0, 0];
    return { x: p0[0], y: p0[1], angle: 0 };
  }
  let target = clamped * total;
  for (let i = 0; i < segLens.length; i++) {
    if (target <= segLens[i] || i === segLens.length - 1) {
      const f = segLens[i] === 0 ? 0 : target / segLens[i];
      const x = points[i][0] + (points[i + 1][0] - points[i][0]) * f;
      const y = points[i][1] + (points[i + 1][1] - points[i][1]) * f;
      const angle =
        (Math.atan2(points[i + 1][1] - points[i][1], points[i + 1][0] - points[i][0]) * 180) / Math.PI;
      return { x, y, angle };
    }
    target -= segLens[i];
  }
  const last = points[points.length - 1];
  return { x: last[0], y: last[1], angle: 0 };
}

const pointsAttr = (points: Pt[]) => points.map(([x, y]) => `${x},${y}`).join(" ");

/**
 * A line that draws itself with its arrowhead RIDING the tip — never stationed.
 *
 * The defect this prevents: the naive pattern puts the head `<polygon>` at
 * fixed end coordinates with `opacity={progress}` while the shaft draws via
 * `strokeDashoffset={1 - progress}`. For most of the draw the head sits
 * floating at its destination while the line is still travelling toward it.
 * Here the head is positioned at the point along the polyline at `progress`
 * and rotated to the segment direction there, so head and line tip are always
 * the same point. At progress 0 the head is hidden (nothing drawn yet).
 *
 * `scripts/lint_composition.py` fails the build if any composition draws an
 * arrowhead any other way.
 */
export const DrawnArrow: React.FC<{
  points: Pt[];
  progress: number; // 0..1, drives both the shaft draw and the head position
  color: string;
  strokeWidth?: number;
  headLength?: number;
  headWidth?: number;
  endDot?: boolean; // dot that rides the tip too (same stationed-dot bug, same fix)
  dotRadius?: number;
}> = ({
  points,
  progress,
  color,
  strokeWidth = 10,
  headLength = 42,
  headWidth = 36,
  endDot = false,
  dotRadius = 12,
}) => {
  const p = Math.max(0, Math.min(1, progress));
  const tip = pointAlong(points, p);
  const half = headWidth / 2;
  return (
    <>
      <polyline
        points={pointsAttr(points)}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={1 - p}
      />
      {p > 0 && (
        <g transform={`translate(${tip.x},${tip.y}) rotate(${tip.angle})`}>
          <polygon points={`0,0 ${-headLength},${-half} ${-headLength},${half}`} fill={color} />
        </g>
      )}
      {endDot && p > 0 && <circle cx={tip.x} cy={tip.y} r={dotRadius} fill={color} />}
    </>
  );
};
