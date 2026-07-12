"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import type { CoachItem } from "@/lib/types";

export default function CoachPage() {
  const { business } = useAuth();
  const [items, setItems] = useState<CoachItem[]>([]);

  useEffect(() => {
    if (!business) return;
    api.get<CoachItem[]>(`/api/coach/${business.id}`).then(setItems).catch(() => {});
  }, [business]);

  async function complete(id: string) {
    if (!business) return;
    setItems(prev => prev.map(i => (i.id === id ? { ...i, status: "done" } : i)));
    await api.post(`/api/coach/${business.id}/items/${id}/complete`);
  }

  return (
    <AppShell title="AI Financial Coach">
      <div className="grid grid-cols-2 gap-4 max-[1100px]:grid-cols-1">
        {items.map(c => (
          <div key={c.id} className={`glass p-4.5 flex gap-3.5 ${c.status === "done" ? "opacity-50" : ""}`}>
            <div className="flex-1">
              <h4 className={`text-[14px] font-semibold ${c.status === "done" ? "line-through" : ""}`}>{c.title}</h4>
              <p className={`text-[12.5px] text-inkDim mt-1 leading-relaxed ${c.status === "done" ? "line-through" : ""}`}>{c.why}</p>
              <div className="flex justify-between items-center mt-3">
                <span className="text-[11.5px] font-bold text-secondary font-mono">{c.impact_label}</span>
                <button
                  onClick={() => complete(c.id)}
                  disabled={c.status === "done"}
                  className={`w-6 h-6 rounded-lg border flex items-center justify-center transition-colors ${
                    c.status === "done" ? "bg-secondary border-secondary" : "border-white/20 hover:border-secondary"
                  }`}
                >
                  {c.status === "done" && (
                    <svg viewBox="0 0 24 24" width={13} height={13} fill="none">
                      <path d="M4 12l5 5L20 6" stroke="#04120C" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  )}
                </button>
              </div>
            </div>
          </div>
        ))}
        {items.length === 0 && <p className="text-inkDim text-sm">No recommendations yet — visit the Identity page first so the coach has scores to work from.</p>}
      </div>
    </AppShell>
  );
}
