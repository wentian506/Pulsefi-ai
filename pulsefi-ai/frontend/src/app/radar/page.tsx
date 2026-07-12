"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import RadarChart from "@/components/charts/RadarChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import { SCORE_ORDER, STATUS_COLOR, type LivingIdentity } from "@/lib/types";

export default function RadarPage() {
  const { business } = useAuth();
  const [identity, setIdentity] = useState<LivingIdentity | null>(null);

  useEffect(() => {
    if (!business) return;
    api.get<LivingIdentity>(`/api/identity/${business.id}`).then(setIdentity).catch(() => {});
  }, [business]);

  if (!business || !identity) return <AppShell title="Financial Health Radar"><p className="text-inkDim text-sm">Loading…</p></AppShell>;

  const sorted = [...SCORE_ORDER].sort((a, b) => identity[b].value - identity[a].value);

  return (
    <AppShell title="Financial Health Radar">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
        <div className="glass pulse-card p-5 flex justify-center" style={{ ["--glow" as any]: "26,188,156" }}>
          <div className="max-w-[480px] w-full"><RadarChart identity={identity} /></div>
        </div>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Dimension Breakdown</h3>
          <div className="flex flex-col gap-2.5 mt-3.5">
            {sorted.map(k => (
              <div key={k}>
                <div className="flex justify-between text-[12.5px] mb-1"><span>{identity[k].label}</span><span className="font-mono" style={{ color: STATUS_COLOR[identity[k].status] }}>{Math.round(identity[k].value)}</span></div>
                <div className="h-1.5 rounded bg-white/[.06] overflow-hidden"><div className="h-full rounded" style={{ width: `${identity[k].value}%`, background: STATUS_COLOR[identity[k].status] }} /></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
