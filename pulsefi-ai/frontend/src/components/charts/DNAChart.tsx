"use client";
import { SCORE_ORDER, STATUS_COLOR, type LivingIdentity } from "@/lib/types";

export default function DNAChart({ identity, width = 320, height = 520 }:
  { identity: LivingIdentity; width?: number; height?: number }) {
  const turns = 3.2, steps = 140, amp = 70, cx = width / 2;
  const ptsA: [number, number][] = [], ptsB: [number, number][] = [];

  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const y = 20 + t * (height - 40);
    const phase = t * turns * 2 * Math.PI;
    ptsA.push([cx + Math.sin(phase) * amp, y]);
    ptsB.push([cx + Math.sin(phase + Math.PI) * amp, y]);
  }
  const pathFrom = (pts: [number, number][]) =>
    pts.map((p, i) => `${i === 0 ? "M" : "L"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");

  const rungColors = SCORE_ORDER.map(k => STATUS_COLOR[identity[k].status]);
  const rungs: JSX.Element[] = [];
  for (let i = 8; i < steps; i += 17) {
    const a = ptsA[i], b = ptsB[i];
    const idx = Math.floor((i / steps) * SCORE_ORDER.length);
    const color = rungColors[idx % rungColors.length];
    const front = Math.sin((i / steps) * turns * 2 * Math.PI) > 0;
    rungs.push(
      <g key={i} opacity={front ? 0.9 : 0.35}>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={color} strokeWidth={3} strokeLinecap="round" />
        <circle cx={a[0]} cy={a[1]} r={4} fill={color} />
        <circle cx={b[0]} cy={b[1]} r={4} fill={color} />
      </g>
    );
  }

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ display: "block", overflow: "visible" }}>
      <g style={{ transformOrigin: `${cx}px ${height / 2}px`, animation: "dnaSway 8s ease-in-out infinite" }}>
        <path d={pathFrom(ptsA)} fill="none" stroke="#1ABC9C" strokeWidth={3} strokeLinecap="round" opacity={0.85} />
        <path d={pathFrom(ptsB)} fill="none" stroke="#0B6E4F" strokeWidth={3} strokeLinecap="round" opacity={0.85} />
        {rungs}
      </g>
    </svg>
  );
}
