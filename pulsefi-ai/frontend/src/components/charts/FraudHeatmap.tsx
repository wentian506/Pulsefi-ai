"use client";

export interface HeatCell { vendor: string; week: string; risk: number }

export default function FraudHeatmap({ vendors, weeks, matrix }:
  { vendors: string[]; weeks: string[]; matrix: number[][] }) {
  return (
    <div style={{ overflowX: "auto" }}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: `130px repeat(${weeks.length}, 1fr)`,
          gap: 5,
          minWidth: 640,
        }}
      >
        <div />
        {weeks.map(w => (
          <div key={w} style={{ fontSize: 10.5, color: "#54635F", textAlign: "center" }}>{w}</div>
        ))}
        {vendors.map((v, ri) => (
          <>
            <div key={`label-${v}`} style={{ fontSize: 11, color: "#93A6A1", display: "flex", alignItems: "center", paddingRight: 8 }}>{v}</div>
            {matrix[ri].map((val, ci) => {
              let color: string;
              if (val < 25) color = `rgba(26,188,156,${0.15 + val / 150})`;
              else if (val < 60) color = `rgba(243,156,18,${0.25 + val / 150})`;
              else color = `rgba(240,67,90,${0.35 + val / 150})`;
              const hot = val >= 75;
              return (
                <div
                  key={`${v}-${ci}`}
                  title={`${v} — risk ${val}`}
                  style={{
                    aspectRatio: "1", borderRadius: 6, background: color,
                    border: "1px solid rgba(255,255,255,.06)", cursor: "pointer",
                    transition: "transform .15s",
                    animation: hot ? "hotPulse 1.8s ease-in-out infinite" : undefined,
                  }}
                />
              );
            })}
          </>
        ))}
      </div>
    </div>
  );
}
