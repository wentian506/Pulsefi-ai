"use client";
import type { MomentumPoint } from "@/lib/types";

export default function MomentumChart({ points, width = 660, height = 190 }:
  { points: MomentumPoint[]; width?: number; height?: number }) {
  if (!points.length) return null;
  const pad = { l: 30, r: 14, t: 18, b: 26 };
  const iw = width - pad.l - pad.r, ih = height - pad.t - pad.b;
  const values = points.map(p => p.score);
  const min = Math.min(...values) - 8, max = Math.max(...values) + 8;

  const pts = points.map((d, i) => ({
    x: pad.l + (i / Math.max(1, points.length - 1)) * iw,
    y: pad.t + ih - ((d.score - min) / (max - min)) * ih,
    ...d,
  }));
  const line = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const area = `${line} L${pts[pts.length - 1].x.toFixed(1)},${pad.t + ih} L${pts[0].x.toFixed(1)},${pad.t + ih} Z`;
  const grid = [0, 1, 2, 3].map(i => pad.t + (ih * i) / 3);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ overflow: "visible", display: "block" }}>
      <defs>
        <linearGradient id="momArea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1ABC9C" stopOpacity=".35" />
          <stop offset="100%" stopColor="#1ABC9C" stopOpacity="0" />
        </linearGradient>
        <linearGradient id="momLine" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#F0435A" />
          <stop offset="45%" stopColor="#F0435A" />
          <stop offset="58%" stopColor="#1ABC9C" />
          <stop offset="100%" stopColor="#1ABC9C" />
        </linearGradient>
      </defs>
      {grid.map((y, i) => (
        <line key={i} x1={pad.l} y1={y} x2={width - pad.r} y2={y} stroke="rgba(255,255,255,.05)" />
      ))}
      <path d={area} fill="url(#momArea)" />
      <path d={line} fill="none" stroke="url(#momLine)" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
      {pts.map((p, i) => (
        <g key={i}>
          <circle cx={p.x} cy={p.y} r={4} fill={p.trend === "improving" ? "#1ABC9C" : p.trend === "declining" ? "#F0435A" : "#F39C12"} stroke="#070B0D" strokeWidth={2} />
          <text x={p.x} y={height - 6} textAnchor="middle" fontSize={10.5} fill="#93A6A1">{p.month_label}</text>
          <text x={p.x} y={p.y - 10} textAnchor="middle" fontSize={10.5} fill="#EEF5F3" fontFamily="var(--font-mono)" fontWeight={600}>{Math.round(p.score)}</text>
        </g>
      ))}
      <circle cx={pts[pts.length - 1].x} cy={pts[pts.length - 1].y} r={9} fill="none" stroke="#1ABC9C" strokeWidth={1.6} opacity={0.6}>
        <animate attributeName="r" values="6;13;6" dur="2.4s" repeatCount="indefinite" />
        <animate attributeName="opacity" values=".7;0;.7" dur="2.4s" repeatCount="indefinite" />
      </circle>
    </svg>
  );
}
