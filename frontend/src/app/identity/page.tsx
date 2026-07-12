"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import OrganismChart from "@/components/charts/OrganismChart";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import { SCORE_ORDER, STATUS_COLOR, type LivingIdentity } from "@/lib/types";

export default function IdentityPage() {
  const { business } = useAuth();
  const [identity, setIdentity] = useState<LivingIdentity | null>(null);
  const [selected, setSelected] = useState<string>("stability");

  useEffect(() => {
    if (!business) return;
    api.get<LivingIdentity>(`/api/identity/${business.id}`).then(setIdentity).catch(() => {});
  }, [business]);

  if (!business) return <AppShell title="Living Financial Identity"><p className="text-inkDim text-sm">Create a business profile first.</p></AppShell>;
  if (!identity) return <AppShell title="Living Financial Identity"><p className="text-inkDim text-sm">Computing your Living Financial Identity…</p></AppShell>;

  const s = identity[selected as keyof Omit<LivingIdentity, "momentum_score">];

  return (
    <AppShell title="Living Financial Identity">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
        <div className="glass p-5 flex flex-col items-center">
          <div className="w-full max-w-[560px]">
            <OrganismChart identity={identity} onSelect={setSelected} />
          </div>
          <div className="flex gap-4 text-xs text-inkDim mt-1.5">
            <span><span className="dot strong mr-1.5" />Strong</span>
            <span><span className="dot moderate mr-1.5" />Moderate</span>
            <span><span className="dot risk mr-1.5" />Needs attention</span>
          </div>
        </div>
        <div className="glass p-5 min-h-[260px]">
          <div className="flex justify-between items-start">
            <div>
              <div className="eyebrow text-[11px] tracking-wider uppercase text-inkDim font-semibold">{s.label}</div>
            </div>
            <span className={`badge ${s.status}`}><span className={`dot ${s.status}`} />{s.status}</span>
          </div>
          <div className="font-display text-4xl mt-1.5" style={{ color: STATUS_COLOR[s.status] }}>
            {Math.round(s.value)}<span className="text-base text-[#54635F]">/100</span>
          </div>
          <p className="text-[13px] text-inkDim leading-relaxed mt-1.5">{s.reason}</p>

          <div className="flex justify-between text-[11.5px] text-inkDim mt-3.5 mb-1">
            <span>AI Confidence</span><span className="font-mono">{s.confidence}%</span>
          </div>
          <div className="h-1.5 rounded bg-white/[.06] overflow-hidden">
            <div className="h-full rounded" style={{ width: `${s.confidence}%`, background: STATUS_COLOR[s.status] }} />
          </div>

          {s.top_factors?.length > 0 && (
            <div className="mt-4">
              <div className="text-[11px] text-inkDim font-semibold uppercase tracking-wide mb-2">Top SHAP factors</div>
              {s.top_factors.map(f => (
                <div key={f.feature} className="flex justify-between text-xs py-1 border-b border-dashed border-white/10">
                  <span className="capitalize">{f.feature}</span>
                  <span className={f.impact >= 0 ? "text-secondary" : "text-danger"}>{f.impact >= 0 ? "+" : ""}{f.impact}</span>
                </div>
              ))}
            </div>
          )}

          <div className="mt-4 p-3.5 rounded-xl" style={{ background: "rgba(26,188,156,.06)", border: "1px solid rgba(26,188,156,.18)" }}>
            <div className="text-[11px] text-secondary font-bold uppercase tracking-wide mb-1">Suggested Action</div>
            <div className="text-[13px] leading-relaxed">{s.suggestion}</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4 mt-4 max-[1100px]:grid-cols-2">
        {SCORE_ORDER.map(k => {
          const sc = identity[k];
          return (
            <div key={k} onClick={() => setSelected(k)}
              className="glass p-3.5 cursor-pointer hover:border-white/20 hover:-translate-y-0.5 transition-transform">
              <div className="flex justify-between items-center">
                <span className="text-xs text-inkDim">{sc.label.split(" ")[0]}</span>
                <span className={`dot ${sc.status}`} />
              </div>
              <div className="font-display text-xl mt-1" style={{ color: STATUS_COLOR[sc.status] }}>{Math.round(sc.value)}</div>
            </div>
          );
        })}
      </div>
    </AppShell>
  );
}
