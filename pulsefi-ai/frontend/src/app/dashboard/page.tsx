"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import MomentumChart from "@/components/charts/MomentumChart";
import GaugeChart from "@/components/charts/GaugeChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import type { MomentumData } from "@/lib/types";

interface DashboardData {
  business: { name: string; gstin?: string; sector?: string };
  momentum_score: number;
  trend: string;
  loan_probability: number;
  risk_level: string;
  open_fraud_alerts: number;
  kpis: { revenue_lakh: number; expenses_lakh: number; profit_lakh: number; cashflow_lakh: number };
}

export default function DashboardPage() {
  const { business } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [momentum, setMomentum] = useState<MomentumData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!business) return;
    (async () => {
      try {
        const [d, m] = await Promise.all([
          api.get<DashboardData>(`/api/dashboard/${business.id}`),
          api.get<MomentumData>(`/api/momentum/${business.id}`),
        ]);
        setData(d); setMomentum(m);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load dashboard.");
      }
    })();
  }, [business]);

  return (
    <AppShell title="Dashboard">
      {!business && <EmptyBusinessState />}
      {business && error && <p className="text-danger text-sm">{error}</p>}
      {business && data && (
        <>
          <div className="grid grid-cols-4 gap-4 mb-4 max-[1100px]:grid-cols-2">
            {[
              ["Revenue", data.kpis.revenue_lakh, true],
              ["Expenses", data.kpis.expenses_lakh, false],
              ["Profit", data.kpis.profit_lakh, true],
              ["Cash Flow", data.kpis.cashflow_lakh, true],
            ].map(([label, val, up]) => (
              <div key={label as string} className="glass p-[18px]">
                <div className="text-xs text-inkDim">{label as string}</div>
                <div className="font-display text-2xl mt-0.5">₹{val}L</div>
                <div className={`text-[11.5px] font-semibold mt-1.5 ${up ? "text-secondary" : "text-danger"}`}>
                  {up ? "↑" : "↓"} vs last month
                </div>
              </div>
            ))}
          </div>

          <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
            <div className="glass pulse-card p-5" style={{ ["--glow" as any]: "26,188,156" }}>
              <h3 className="text-sm font-semibold">Momentum Score Timeline</h3>
              <p className="text-inkDim text-[11.5px] mt-0.5">Overall Momentum Score, real snapshots over time</p>
              <div className="mt-2.5">
                {momentum && momentum.history.length > 0
                  ? <MomentumChart points={momentum.history} />
                  : <p className="text-inkDim text-xs mt-6">Upload a document or visit Identity to generate your first snapshot.</p>}
              </div>
            </div>
            <div className="glass pulse-card p-5" style={{ ["--glow" as any]: "26,188,156" }}>
              <h3 className="text-sm font-semibold">Loan Readiness</h3>
              <p className="text-inkDim text-[11.5px] mt-0.5">Live model output</p>
              <div className="mt-1.5"><GaugeChart percent={data.loan_probability} /></div>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-4 mt-4 max-[1100px]:grid-cols-1">
            <div className="glass p-5"><div className="text-xs text-inkDim">Momentum Score</div><div className="font-display text-2xl mt-1 text-secondary">{data.momentum_score}</div></div>
            <div className="glass p-5"><div className="text-xs text-inkDim">Risk Level</div><div className="font-display text-2xl mt-1 capitalize">{data.risk_level}</div></div>
            <div className="glass p-5"><div className="text-xs text-inkDim">Open Fraud Alerts</div><div className="font-display text-2xl mt-1 text-danger">{data.open_fraud_alerts}</div></div>
          </div>
        </>
      )}
    </AppShell>
  );
}

function EmptyBusinessState() {
  return (
    <div className="glass p-10 text-center">
      <p className="text-inkDim text-sm">No business profile found on this account.</p>
      <a href="/register" className="inline-block mt-4 px-5 py-2.5 rounded-xl font-semibold text-[13px] text-[#04120C]"
        style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>Create Business Profile</a>
    </div>
  );
}
