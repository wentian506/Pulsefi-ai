"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import MomentumChart from "@/components/charts/MomentumChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import type { MomentumData } from "@/lib/types";

export default function MomentumPage() {
  const { business } = useAuth();
  const [data, setData] = useState<MomentumData | null>(null);

  useEffect(() => {
    if (!business) return;
    api.get<MomentumData>(`/api/momentum/${business.id}`).then(setData).catch(() => {});
  }, [business]);

  if (!business || !data) return <AppShell title="Momentum Score Timeline"><p className="text-inkDim text-sm">Loading…</p></AppShell>;

  const trendClass = data.trend === "improving" ? "strong" : data.trend === "declining" ? "risk" : "moderate";

  return (
    <AppShell title="Momentum Score Timeline">
      <div className="glass pulse-card p-5" style={{ ["--glow" as any]: "26,188,156" }}>
        <div className="flex justify-between items-center flex-wrap gap-2.5">
          <div>
            <h3 className="text-sm font-semibold">Trajectory</h3>
            <p className="text-inkDim text-[11.5px] mt-0.5">Trend classified from a linear fit over your recent snapshots</p>
          </div>
          <span className={`badge ${trendClass}`}>{data.trend}</span>
        </div>
        <div className="mt-4">
          {data.history.length > 1
            ? <MomentumChart points={data.history} width={1040} height={300} />
            : <p className="text-inkDim text-sm mt-8">Visit this page a few times (or upload documents) to build up a real history — right now you have {data.history.length} snapshot.</p>}
        </div>
      </div>
      <div className="grid grid-cols-3 gap-4 mt-4 max-[1100px]:grid-cols-1">
        <div className="glass p-5"><h3 className="text-sm font-semibold">Current Momentum</h3><div className="font-display text-3xl text-secondary mt-2">{data.current_score}</div></div>
        <div className="glass p-5"><h3 className="text-sm font-semibold">Trend Direction</h3><div className="font-display text-xl text-secondary mt-2 capitalize">{data.trend}</div></div>
        <div className="glass p-5"><h3 className="text-sm font-semibold">Projected Next</h3><div className="font-display text-3xl mt-2">{data.projected_next}<span className="text-base text-[#54635F]">±{data.projected_range}</span></div></div>
      </div>
    </AppShell>
  );
}
