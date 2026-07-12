"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import GaugeChart from "@/components/charts/GaugeChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import type { LoanData } from "@/lib/types";

export default function LoanPage() {
  const { business } = useAuth();
  const [data, setData] = useState<LoanData | null>(null);

  useEffect(() => {
    if (!business) return;
    api.get<LoanData>(`/api/loan/${business.id}`).then(setData).catch(() => {});
  }, [business]);

  if (!business || !data) return <AppShell title="Loan Readiness"><p className="text-inkDim text-sm">Loading…</p></AppShell>;

  return (
    <AppShell title="Loan Readiness">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
        <div className="glass pulse-card p-5 flex flex-col items-center" style={{ ["--glow" as any]: "26,188,156" }}>
          <div className="max-w-[420px] w-full"><GaugeChart percent={data.probability} width={420} height={300} /></div>
          <p className="text-[13px] text-inkDim text-center max-w-[360px] mt-1.5">
            Live XGBoost classifier output, explained with real SHAP values below.
          </p>
        </div>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Key Drivers</h3>
          <p className="text-inkDim text-[11.5px] mt-0.5">SHAP-derived contribution to the {data.probability}% score</p>
          <div className="flex flex-col gap-3.5 mt-3.5">
            {data.drivers.map(d => (
              <div key={d.label}>
                <div className="flex justify-between text-[13px] mb-1.5"><span>{d.label}</span><span className="font-mono text-secondary">{d.weight}%</span></div>
                <div className="h-1.5 rounded bg-white/[.06] overflow-hidden">
                  <div className="h-full rounded" style={{ width: `${d.weight * 2}%`, background: "linear-gradient(90deg,#1ABC9C,#0B6E4F)" }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
