import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { CAPTIONS, CONTRIBUTED, END_VALUE, SERIES, YEARS } from "./data";
import { DrawnArrow, type Pt } from "./DrawnArrow";

const FONT = "'DejaVu Sans', sans-serif";
const BG = "#0C0C14";
const GREEN = "#34D399";
const GREY = "#9AA3B2";
const WHITE = "#FFFFFF";
const MUTED = "#C9CDD6";

// Chart geometry: year 0..YEARS -> x 120..980; value 0..VMAX -> y 1250..450.
const X0 = 120;
const X1 = 980;
const Y0 = 1250;
const Y1 = 450;
const VMAX = Math.ceil(END_VALUE * 1.15);
const xYear = (y: number) => X0 + (y / YEARS) * (X1 - X0);
const yVal = (v: number) => Y0 - (v / VMAX) * (Y0 - Y1);

const fade = (frame: number, start: number, end: number) =>
  interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

const money = (v: number) => `$${v.toLocaleString("en-US")}`;

/**
 * SampleGrowth — a 12-second educational segment rendered entirely from
 * code: the curve is an SVG path computed from src/data.ts, the arrow is
 * the shared DrawnArrow, and captions are timed text. No images, no
 * audio, no external assets — it renders identically anywhere.
 */
export const SampleGrowth: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;

  const chartPoints: Pt[] = SERIES.map(([y, v]) => [xYear(y), yVal(v)]);
  const contributedPoints: Pt[] = [
    [xYear(0), yVal(0)],
    [xYear(YEARS), yVal(CONTRIBUTED)],
  ];

  const drawProgress = interpolate(frame, [45, 270], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const caption = CAPTIONS.find((c) => now >= c.start && now <= c.end);
  const endCard = fade(frame, 300, 330);

  return (
    <AbsoluteFill style={{ backgroundColor: BG, fontFamily: FONT }}>
      {/* Title */}
      <div
        style={{
          position: "absolute",
          top: 150,
          left: 80,
          right: 80,
          textAlign: "center",
          color: WHITE,
          fontSize: 64,
          fontWeight: 800,
          lineHeight: 1.2,
          opacity: fade(frame, 0, 20),
        }}
      >
        Steady saving, drawn from data
      </div>
      <div
        style={{
          position: "absolute",
          top: 330,
          left: 80,
          right: 80,
          textAlign: "center",
          color: MUTED,
          fontSize: 34,
          fontWeight: 400,
          opacity: fade(frame, 10, 30),
        }}
      >
        Sample data — hypothetical illustration
      </div>

      {/* Chart */}
      <svg
        width={1080}
        height={1920}
        style={{ position: "absolute", top: 0, left: 0 }}
      >
        {/* axes */}
        <line x1={X0} y1={Y0} x2={X1} y2={Y0} stroke={GREY} strokeWidth={3} />
        <line x1={X0} y1={Y0} x2={X0} y2={Y1} stroke={GREY} strokeWidth={3} />
        {/* contributions (straight line: money in) */}
        <polyline
          points={contributedPoints.map(([x, y]) => `${x},${y}`).join(" ")}
          fill="none"
          stroke={GREY}
          strokeWidth={6}
          strokeDasharray="14 10"
        />
        {/* growth curve with tip-riding arrowhead */}
        <DrawnArrow points={chartPoints} progress={drawProgress} color={GREEN} strokeWidth={11} />
      </svg>

      {/* End labels */}
      <div
        style={{
          position: "absolute",
          top: yVal(END_VALUE) - 90,
          right: 90,
          color: GREEN,
          fontSize: 52,
          fontWeight: 800,
          opacity: fade(frame, 265, 290),
        }}
      >
        {money(END_VALUE)}
      </div>
      <div
        style={{
          position: "absolute",
          top: yVal(CONTRIBUTED) + 44,
          right: 90,
          color: GREY,
          fontSize: 38,
          fontWeight: 700,
          opacity: fade(frame, 265, 290),
        }}
      >
        {money(CONTRIBUTED)} in
      </div>
      <div
        style={{
          position: "absolute",
          top: Y0 + 26,
          left: X0,
          color: MUTED,
          fontSize: 30,
        }}
      >
        Year 0
      </div>
      <div
        style={{
          position: "absolute",
          top: Y0 + 26,
          right: 90,
          color: MUTED,
          fontSize: 30,
        }}
      >
        Year {YEARS}
      </div>

      {/* Captions (caption-only render path; TTS is pluggable, see README) */}
      {caption && (
        <div
          style={{
            position: "absolute",
            left: 70,
            right: 70,
            bottom: 210,
            textAlign: "center",
            color: WHITE,
            fontSize: 46,
            fontWeight: 700,
            lineHeight: 1.35,
            textShadow: "0 3px 12px rgba(0,0,0,0.9)",
          }}
        >
          {caption.text}
        </div>
      )}

      {/* End card */}
      <div
        style={{
          position: "absolute",
          left: 80,
          right: 80,
          bottom: 90,
          textAlign: "center",
          color: MUTED,
          fontSize: 28,
          opacity: endCard,
        }}
      >
        Sample data — educational demo, not financial advice.
      </div>
    </AbsoluteFill>
  );
};
