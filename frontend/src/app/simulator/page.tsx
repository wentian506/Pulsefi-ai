"use client";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";

interface SimResult { current_score: number; predicted_score: number; improvement_pct: number; loan_probability: number }

export default function SimulatorPage() {
  const { business } = useAuth();
  const [form, setForm] = useState({
    gst_filing_on_time: true, monthly_revenue: 2450000, monthly_expenses: 1680000,
    digital_payment_pct: 71, inventory_turnover_days: 30,
  });
  const [result, setResult] = useState<SimResult | null>(null);
  const [busy, setBusy] = useState(false);

  async function run() {
    if (!business) return;
    setBusy(true);
    try {
      const r = await api.post<SimResult>(`/api/simulator/${business.id}`, form);
      setResult(r);
    } finally { setBusy(false); }
  }

  return (
    <AppShell title="What-If Simulator">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold mb-4">Adjust the levers</h3>

          <label className="flex items-center justify-between text-[13px] mb-4">
            <span>File GST on time</span>
            <input type="checkbox" checked={form.gst_filing_on_time}
              onChange={e => setForm(f => ({ ...f, gst_filing_on_time: e.target.checked }))} />
          </label>

          {[
            ["Monthly Revenue (₹)", "monthly_revenue", 100000, 10000000, 50000],
            ["Monthly Expenses (₹)", "monthly_expenses", 50000, 8000000, 50000],
            ["Digital Payment %", "digital_payment_pct", 0, 100, 1],
            ["Inventory Turnover (days)", "inventory_turnover_days", 5, 90, 1],
          ].map(([label, key, min, max, step]) => (
            <div key={key as string} className="mb-4">
              <div className="flex justify-between text-[12.5px] mb-1.5">
                <span>{label as string}</span>
                <span className="font-mono text-secondary">{(form as any)[key as string]}</span>
              </div>
              <input type="range" min={min as number} max={max as number} step={step as number}
                value={(form as any)[key as string]}
                onChange={e => setForm(f => ({ ...f, [key as string]: Number(e.target.value) }))}
                className="w-full accent-secondary" />
            </div>
          ))}

          <button onClick={run} disabled={busy}
            className="w-full py-3 rounded-xl font-bold text-[13.5px] text-[#04120C] disabled:opacity-50"
            style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>
            {busy ? "Running through the model…" : "Run Simulation"}
          </button>
        </div>

        <div className="glass p-5">
          <h3 className="text-sm font-semibold mb-4">Result</h3>
          {!result && <p className="text-inkDim text-sm">Adjust the levers and run the simulation to see a real model prediction.</p>}
          {result && (
            <div className="grid grid-cols-2 gap-3.5">
              <Stat label="Current Score" value={result.current_score} />
              <Stat label="Predicted Score" value={result.predicted_score} highlight />
              <Stat label="Improvement" value={`${result.improvement_pct > 0 ? "+" : ""}${result.improvement_pct}%`} />
              <Stat label="Loan Probability" value={`${result.loan_probability}%`} highlight />
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}

function Stat({ label, value, highlight }: { label: string; value: string | number; highlight?: boolean }) {
  return (
    <div className="glass p-4">
      <div className="text-xs text-inkDim">{label}</div>
      <div className={`font-display text-2xl mt-1 ${highlight ? "text-secondary" : ""}`}>{value}</div>
    </div>
  );
}
