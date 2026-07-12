"use client";
import { polar } from "./polar";

export default function GaugeChart({ percent, width = 300, height = 210 }:
  { percent: number; width?: number; height?: number }) {
  const cx = width / 2, cy = height - 14, R = Math.min(width, height * 1.6) / 2 - 14;
  const a0 = -125, a1 = 125, sweep = a1 - a0;
  const ticks = 48;
  const filledCount = Math.round((percent / 100) * ticks);

  const tickEls = Array.from({ length: ticks }, (_, i) => {
    const ang = a0 + (i / (ticks - 1)) * sweep;
    const [x1, y1] = polar(cx, cy, R, ang);
    const [x2, y2] = polar(cx, cy, R - 10, ang);
    const filled = i <= filledCount;
    let color = "rgba(255,255,255,.09)";
    if (filled) {
      const frac = i / ticks;
      color = frac < 0.45 ? "#F0435A" : frac < 0.7 ? "#F39C12" : "#1ABC9C";
    }
    return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={color} strokeWidth={3} strokeLinecap="round"
      style={filled ? { filter: `drop-shadow(0 0 3px ${color})` } : undefined} />;
  });

  const needleAngle = a0 + (percent / 100) * sweep;
  const [nx, ny] = polar(cx, cy, R - 24, needleAngle);
  const status = percent >= 70 ? "Good" : percent >= 45 ? "Fair" : "Needs work";
  const statusClass = percent >= 70 ? "strong" : percent >= 45 ? "moderate" : "risk";

  return (
    <div style={{ textAlign: "center" }}>
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ overflow: "visible", display: "block" }}>
        {tickEls}
        <line x1={cx} y1={cy} x2={nx} y2={ny} stroke="#EEF5F3" strokeWidth={2.4} strokeLinecap="round">
          <animateTransform attributeName="transform" type="rotate"
            from={`${a0 - needleAngle} ${cx} ${cy}`} to={`0 ${cx} ${cy}`} dur="1.1s" fill="freeze" />
        </line>
        <circle cx={cx} cy={cy} r={5} fill="#EEF5F3" />
        <text x={cx} y={cy - R * 0.42} textAnchor="middle" fontFamily="var(--font-display)" fontWeight={700} fontSize={30} fill="#EEF5F3">{Math.round(percent)}%</text>
        <text x={cx} y={cy - R * 0.42 + 18} textAnchor="middle" fontFamily="var(--font-body)" fontSize={11} fill="#93A6A1">Loan Probability</text>
      </svg>
      <span className={`badge ${statusClass}`}>Status: {status}</span>
    </div>
  );
}
