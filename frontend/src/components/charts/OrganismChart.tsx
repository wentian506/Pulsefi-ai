"use client";
import { polar } from "./polar";
import { SCORE_ORDER, STATUS_COLOR, STATUS_RGB, type LivingIdentity } from "@/lib/types";

export default function OrganismChart({ identity, onSelect, width = 560, height = 560 }:
  { identity: LivingIdentity; onSelect?: (key: string) => void; width?: number; height?: number }) {
  const cx = width / 2, cy = height / 2, R = 170;
  const nucleusR = 46 + (identity.momentum_score / 100) * 14;

  const lines: JSX.Element[] = [];
  const nodes: JSX.Element[] = [];
  const labels: JSX.Element[] = [];

  SCORE_ORDER.forEach((k, i) => {
    const s = identity[k];
    const ang = (360 / SCORE_ORDER.length) * i;
    const [x, y] = polar(cx, cy, R, ang);
    const nodeR = 16 + (s.value / 100) * 16;
    const color = STATUS_COLOR[s.status];
    const rgb = STATUS_RGB[s.status];
    const mx = (cx + x) / 2, my = (cy + y) / 2 - 18;

    lines.push(
      <path key={`l-${k}`} d={`M${cx},${cy} Q${mx},${my} ${x},${y}`} fill="none" stroke={color}
        strokeWidth={1.6} strokeOpacity={0.55} strokeDasharray="3 6">
        <animate attributeName="stroke-dashoffset" from="0" to="-18" dur="1.4s" repeatCount="indefinite" />
      </path>
    );
    nodes.push(
      <g key={`n-${k}`} style={{ cursor: "pointer" }} onClick={() => onSelect?.(k)}>
        <circle cx={x} cy={y} r={nodeR + 7} fill={color} opacity={0.13}>
          <animate attributeName="r" values={`${nodeR + 5};${nodeR + 11};${nodeR + 5}`} dur="3s" repeatCount="indefinite" />
        </circle>
        <circle cx={x} cy={y} r={nodeR} fill={`rgba(${rgb},.16)`} stroke={color} strokeWidth={1.8} />
        <text x={x} y={y + 4} textAnchor="middle" fontFamily="var(--font-mono)" fontWeight={600} fontSize={13} fill={color}>
          {Math.round(s.value)}
        </text>
      </g>
    );
    const [lx, ly] = polar(cx, cy, R + nodeR + 22, ang);
    labels.push(
      <text key={`t-${k}`} x={lx} y={ly} textAnchor="middle" fontSize={11} fill="#93A6A1">
        {s.label.split(" ")[0]}
      </text>
    );
  });

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ display: "block", overflow: "visible" }}>
      <defs>
        <radialGradient id="nucleusGrad" cx="35%" cy="30%" r="75%">
          <stop offset="0%" stopColor="#1ABC9C" stopOpacity=".55" />
          <stop offset="100%" stopColor="#0B6E4F" stopOpacity=".35" />
        </radialGradient>
      </defs>
      <g style={{ transformOrigin: `${cx}px ${cy}px`, animation: "orgSway 7s ease-in-out infinite" }}>
        {lines}
        <circle cx={cx} cy={cy} r={nucleusR + 16} fill="#1ABC9C" opacity={0.08}>
          <animate attributeName="r" values={`${nucleusR + 10};${nucleusR + 22};${nucleusR + 10}`} dur="2.6s" repeatCount="indefinite" />
        </circle>
        <circle cx={cx} cy={cy} r={nucleusR} fill="url(#nucleusGrad)" stroke="#1ABC9C" strokeWidth={2} />
        <text x={cx} y={cy - 4} textAnchor="middle" fontFamily="var(--font-display)" fontWeight={700} fontSize={26} fill="#EEF5F3">
          {Math.round(identity.momentum_score)}
        </text>
        <text x={cx} y={cy + 16} textAnchor="middle" fontFamily="var(--font-body)" fontSize={10.5} fill="#93A6A1">MOMENTUM</text>
        {nodes}
      </g>
      {labels}
    </svg>
  );
}
