"use client";
import AppShell from "@/components/layout/AppShell";
import CashFlowRiver from "@/components/charts/CashFlowRiver";

// Demo series — swap for real aggregates once bank-statement ingestion is wired up
// (parsed Document.ocr_data rows grouped by month; see backend/app/routers/dashboard.py).
const MONTHS = ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"];
const INFLOW = [14, 16, 15, 19, 21, 20, 24.5];
const OUTFLOW = [11, 13, 17, 14, 15, 16, 16.8];

export default function CashflowPage() {
  const totalIn = INFLOW.reduce((a, b) => a + b, 0);
  const totalOut = OUTFLOW.reduce((a, b) => a + b, 0);

  return (
    <AppShell title="Cash Flow River">
      <div className="glass pulse-card p-5" style={{ ["--glow" as any]: "26,188,156" }}>
        <h3 className="text-sm font-semibold">Inflow vs Outflow</h3>
        <p className="text-inkDim text-[11.5px] mt-0.5">Widths represent monthly volume — flow direction animates left to right</p>
        <div className="mt-3.5"><CashFlowRiver months={MONTHS} inflow={INFLOW} outflow={OUTFLOW} /></div>
      </div>
      <div className="grid grid-cols-3 gap-4 mt-4 max-[1100px]:grid-cols-1">
        <div className="glass p-5"><h3 className="text-sm font-semibold">Total Inflow</h3><div className="font-display text-2xl text-secondary mt-1.5">₹{totalIn.toFixed(1)}L</div></div>
        <div className="glass p-5"><h3 className="text-sm font-semibold">Total Outflow</h3><div className="font-display text-2xl text-danger mt-1.5">₹{totalOut.toFixed(1)}L</div></div>
        <div className="glass p-5"><h3 className="text-sm font-semibold">Net Position</h3><div className="font-display text-2xl text-accent mt-1.5">+₹{(totalIn - totalOut).toFixed(1)}L</div></div>
      </div>
    </AppShell>
  );
}
