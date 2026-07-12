"use client";

export default function CashFlowRiver({ months, inflow, outflow, width = 1040, height = 320 }:
  { months: string[]; inflow: number[]; outflow: number[]; width?: number; height?: number }) {
  const pad = { l: 20, r: 20, t: 20, b: 30 };
  const iw = width - pad.l - pad.r, ih = (height - pad.t - pad.b) / 2;
  const mid = pad.t + ih;
  const n = months.length;
  const maxV = Math.max(...inflow, ...outflow, 1);
  const xAt = (i: number) => pad.l + (i / Math.max(1, n - 1)) * iw;

  const inTop: [number, number][] = inflow.map((v, i) => [xAt(i), mid - (v / maxV) * ih]);
  const outBot: [number, number][] = outflow.map((v, i) => [xAt(i), mid + (v / maxV) * ih]);

  const smooth = (pts: [number, number][]) => {
    let d = `M${pts[0][0]},${pts[0][1]}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      const mx = (x1 + x2) / 2;
      d += ` C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
    }
    return d;
  };

  const inLine = smooth(inTop), outLine = smooth(outBot);
  const inPath = `${inLine} L${xAt(n - 1)},${mid} L${xAt(0)},${mid} Z`;
  const outPath = `${outLine} L${xAt(n - 1)},${mid} L${xAt(0)},${mid} Z`;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ display: "block", overflow: "visible" }}>
      <defs>
        <linearGradient id="inGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1ABC9C" stopOpacity=".5" /><stop offset="100%" stopColor="#1ABC9C" stopOpacity=".05" />
        </linearGradient>
        <linearGradient id="outGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#F0435A" stopOpacity=".05" /><stop offset="100%" stopColor="#F0435A" stopOpacity=".5" />
        </linearGradient>
      </defs>
      <line x1={pad.l} y1={mid} x2={width - pad.r} y2={mid} stroke="rgba(255,255,255,.1)" strokeDasharray="2 4" />
      <path d={inPath} fill="url(#inGrad)" />
      <path d={outPath} fill="url(#outGrad)" />
      <path d={inLine} fill="none" stroke="#1ABC9C" strokeWidth={2.4} strokeLinecap="round" strokeDasharray="1 9">
        <animate attributeName="stroke-dashoffset" from="0" to="-40" dur="1.6s" repeatCount="indefinite" />
      </path>
      <path d={outLine} fill="none" stroke="#F0435A" strokeWidth={2.4} strokeLinecap="round" strokeDasharray="1 9">
        <animate attributeName="stroke-dashoffset" from="0" to="-40" dur="1.6s" repeatCount="indefinite" />
      </path>
      {inflow.map((v, i) => (
        <text key={`i${i}`} x={xAt(i)} y={mid - (v / maxV) * ih - 8} textAnchor="middle" fontSize={10.5} fill="#1ABC9C" fontFamily="var(--font-mono)">₹{v}L</text>
      ))}
      {outflow.map((v, i) => (
        <text key={`o${i}`} x={xAt(i)} y={mid + (v / maxV) * ih + 16} textAnchor="middle" fontSize={10.5} fill="#F0435A" fontFamily="var(--font-mono)">₹{v}L</text>
      ))}
      {months.map((m, i) => (
        <text key={m} x={xAt(i)} y={height - 8} textAnchor="middle" fontSize={11} fill="#93A6A1">{m}</text>
      ))}
      <text x={pad.l} y={pad.t - 4} fontSize={11} fill="#1ABC9C" fontWeight={600}>↑ Inflow</text>
      <text x={pad.l} y={height - pad.b + 18} fontSize={11} fill="#F0435A" fontWeight={600}>↓ Outflow</text>
    </svg>
  );
}
