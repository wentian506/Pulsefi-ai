"use client";
import { useEffect, useState } from "react";
import AppShell from "@/components/layout/AppShell";
import FraudHeatmap from "@/components/charts/FraudHeatmap";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import type { FraudAlert } from "@/lib/types";
import { SEV_TO_STATUS } from "@/lib/types";

// Demo matrix — in production this comes from aggregating parsed invoice/UPI
// documents per vendor per week (see app/ml/fraud_detection.py on the backend).
const VENDORS = ["Om Traders", "Sunrise Textiles", "Kumar & Sons", "Balaji Fabrics", "Deepak Yarns", "New Age Dyes"];
const WEEKS = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8"];
const MATRIX = [
  [8, 12, 10, 55, 15, 9, 7, 11], [10, 9, 88, 92, 20, 14, 8, 10], [6, 8, 5, 9, 7, 6, 80, 10],
  [12, 15, 10, 8, 9, 11, 14, 60], [5, 6, 7, 6, 5, 8, 6, 7], [9, 10, 8, 7, 9, 68, 72, 15],
];

export default function FraudPage() {
  const { business } = useAuth();
  const [alerts, setAlerts] = useState<FraudAlert[]>([]);

  useEffect(() => {
    if (!business) return;
    api.get<FraudAlert[]>(`/api/fraud/${business.id}`).then(setAlerts).catch(() => {});
  }, [business]);

  return (
    <AppShell title="Fraud Detection">
      <div className="glass p-5">
        <h3 className="text-sm font-semibold">Vendor Risk Heatmap</h3>
        <p className="text-inkDim text-[11.5px] mt-0.5">Anomaly intensity per vendor, across the last 8 weeks</p>
        <div className="mt-3.5"><FraudHeatmap vendors={VENDORS} weeks={WEEKS} matrix={MATRIX} /></div>
      </div>

      <h3 className="text-[15px] font-semibold my-5">Flagged Alerts</h3>
      {alerts.length === 0 && (
        <p className="text-inkDim text-sm">No alerts yet — run a scan via <code className="font-mono">POST /api/fraud/{"{business_id}"}/scan</code> with your invoices/vendors/transactions once documents are uploaded.</p>
      )}
      <div className="grid grid-cols-2 gap-4 max-[1100px]:grid-cols-1">
        {alerts.map(a => (
          <div key={a.id} className="glass pulse-card p-4 flex gap-3.5 items-start" style={{ ["--glow" as any]: { risk: "240,67,90", moderate: "243,156,18", strong: "26,188,156" }[SEV_TO_STATUS[a.severity]] }}>
            <div>
              <div className="flex gap-2 items-center">
                <h4 className="text-[13.5px] font-semibold">{a.title}</h4>
                <span className={`badge ${SEV_TO_STATUS[a.severity]}`}>{a.severity}</span>
              </div>
              <p className="text-[12.5px] text-inkDim mt-1 leading-relaxed"><b className="text-ink">{a.vendor}</b> — {a.reason}</p>
              <div className="text-xs text-secondary font-semibold mt-1.5">→ {a.recommended_action}</div>
            </div>
          </div>
        ))}
      </div>
    </AppShell>
  );
}
