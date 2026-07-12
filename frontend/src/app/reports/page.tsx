"use client";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";

export default function ReportsPage() {
  const { business } = useAuth();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function download() {
    if (!business) return;
    setBusy(true); setError("");
    try {
      const url = await api.downloadReportUrl(business.id);
      const a = document.createElement("a");
      a.href = url; a.download = `pulsefi-report-${business.name}.pdf`;
      a.click();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Report generation failed.");
    } finally { setBusy(false); }
  }

  return (
    <AppShell title="Reports">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1.6fr 1fr" }}>
        <div className="glass overflow-hidden">
          <div className="p-6" style={{ background: "linear-gradient(120deg,rgba(11,110,79,.25),rgba(26,188,156,.06))", borderBottom: "1px solid rgba(255,255,255,.09)" }}>
            <div className="text-[11px] uppercase tracking-wider text-inkDim font-semibold">PulseFi AI · Lender-Ready Summary</div>
            <h3 className="text-lg mt-1.5 font-display">{business?.name ?? "Your Business"}</h3>
          </div>
          <div className="p-6">
            <p className="text-[13px] text-inkDim leading-relaxed">
              Generates a real PDF via ReportLab on the backend — Business Summary, Financial Identity,
              Momentum Score, Loan Readiness, AI Coach Recommendations, and open Fraud Alerts, all pulled
              live from the same models powering the rest of the app.
            </p>
            <button onClick={download} disabled={busy || !business}
              className="w-full py-3 rounded-xl font-bold text-[13.5px] text-[#04120C] mt-5 disabled:opacity-50"
              style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>
              {busy ? "Generating…" : "Generate & Download PDF Report"}
            </button>
            {error && <p className="text-danger text-xs mt-3">{error}</p>}
          </div>
        </div>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Included Sections</h3>
          <div className="flex flex-col gap-2.5 mt-3.5 text-[13px]">
            {["Business Summary", "Living Financial Identity", "Momentum Score & Trend", "Loan Readiness Breakdown", "AI Coach Recommendations", "Fraud Detection Report"].map(t => (
              <div key={t} className="flex items-center gap-2.5"><span className="dot strong" />{t}</div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
