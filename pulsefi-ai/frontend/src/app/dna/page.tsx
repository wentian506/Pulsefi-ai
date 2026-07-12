"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import DNAChart from "@/components/charts/DNAChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import { STATUS_COLOR, type LivingIdentity } from "@/lib/types";

const PAIRS: [keyof Omit<LivingIdentity, "momentum_score">, keyof Omit<LivingIdentity, "momentum_score">][] = [
  ["stability", "growth"], ["digital", "compliance"], ["liquidity", "cashflow"], ["fraud_risk", "loan_readiness"],
];

export default function DNAPage() {
  const { business } = useAuth();
  const [identity, setIdentity] = useState<LivingIdentity | null>(null);

  useEffect(() => {
    if (!business) return;
    api.get<LivingIdentity>(`/api/identity/${business.id}`).then(setIdentity).catch(() => {});
  }, [business]);

  if (!business || !identity) return <AppShell title="AI Financial DNA"><p className="text-inkDim text-sm">Loading…</p></AppShell>;

  return (
    <AppShell title="AI Financial DNA">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
        <div className="glass pulse-card p-5 flex justify-center" style={{ ["--glow" as any]: "26,188,156" }}>
          <div className="max-w-[320px] w-full"><DNAChart identity={identity} /></div>
        </div>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Reading the Genome</h3>
          <p className="text-inkDim text-[11.5px] mt-1">Each rung pairs two forces from your Living Financial Identity into one strand of business behaviour.</p>
          <div className="flex flex-col gap-3 mt-4">
            {PAIRS.map(([a, b], i) => (
              <div key={i} className="glass p-3.5">
                <div className="text-[11px] text-[#54635F] mb-1.5">RUNG {i + 1}</div>
                <div className="flex justify-between text-[13px]"><span style={{ color: STATUS_COLOR[identity[a].status] }}>● {identity[a].label}</span><b className="font-mono">{Math.round(identity[a].value)}</b></div>
                <div className="flex justify-between text-[13px] mt-1"><span style={{ color: STATUS_COLOR[identity[b].status] }}>● {identity[b].label}</span><b className="font-mono">{Math.round(identity[b].value)}</b></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
