"use client";
import { polar } from "./polar";
import { SCORE_ORDER, STATUS_COLOR, type LivingIdentity } from "@/lib/types";

export default function RadarChart({ identity, width = 480, height = 480 }:
  { identity: LivingIdentity; width?: number; height?: number }) {
  const cx = width / 2, cy = height / 2, R = 160;
  const n = SCORE_ORDER.length;

  const rings = [0.25, 0.5, 0.75, 1].map((f, i) => {
    const pts = SCORE_ORDER.map((_, j) => polar(cx, cy, R * f, (360 / n) * j).join(",")).join(" ");
    return <polygon key={i} points={pts} fill="none" stroke="rgba(255,255,255,.07)" strokeWidth={1} />;
  });
  const axes = SCORE_ORDER.map((_, i) => {
    const [x, y] = polar(cx, cy, R, (360 / n) * i);
    return <line key={i} x1={cx} y1={cy} x2={x} y2={y} stroke="rgba(255,255,255,.07)" strokeWidth={1} />;
  });
  const dataPts = SCORE_ORDER.map((k, i) => polar(cx, cy, R * (identity[k].value / 100), (360 / n) * i));
  const dataPoly = dataPts.map(p => p.join(",")).join(" ");
  const labels = SCORE_ORDER.map((k, i) => {
    const [x, y] = polar(cx, cy, R + 26, (360 / n) * i);
    return <text key={k} x={x} y={y} textAnchor="middle" dominantBaseline="middle" fontSize={10.5} fill="#93A6A1">{identity[k].label.split(" ")[0]}</text>;
  });
  const dots = dataPts.map((p, i) => (
    <circle key={i} cx={p[0]} cy={p[1]} r={4} fill={STATUS_COLOR[identity[SCORE_ORDER[i]].status]} stroke="#070B0D" strokeWidth={1.5} />
  ));

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ overflow: "visible", display: "block" }}>
      <defs>
        <radialGradient id="sweepGrad" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#1ABC9C" stopOpacity=".22" />
          <stop offset="100%" stopColor="#1ABC9C" stopOpacity="0" />
        </radialGradient>
        <clipPath id="radarClip"><circle cx={cx} cy={cy} r={R} /></clipPath>
        <linearGradient id="radarFill" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#1ABC9C" stopOpacity=".38" />
          <stop offset="100%" stopColor="#0B6E4F" stopOpacity=".18" />
        </linearGradient>
      </defs>
      {rings}{axes}
      <g clipPath="url(#radarClip)">
        <rect x={cx - R} y={cy - R} width={R * 2} height={R * 2} fill="url(#sweepGrad)"
          style={{ transformOrigin: `${cx}px ${cy}px`, animation: "sweepRot 4s linear infinite" }} />
      </g>
      <polygon points={dataPoly} fill="url(#radarFill)" stroke="#1ABC9C" strokeWidth={2.2} strokeLinejoin="round" />
      {dots}
      {labels}
    </svg>
  );
}
