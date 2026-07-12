"use client";
import AppShell from "@/components/layout/AppShell";
import { useAuth } from "@/context/AuthContext";

export default function SettingsPage() {
  const { user, business } = useAuth();

  return (
    <AppShell title="Settings">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Profile</h3>
          <Field label="Email" value={user?.email ?? ""} />
          <Field label="Display name" value={user?.displayName ?? "—"} />
        </div>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold">Company Details</h3>
          <Field label="Business name" value={business?.name ?? "—"} />
          <Field label="GSTIN" value={business?.gstin ?? "—"} />
          <Field label="Sector" value={business?.sector ?? "—"} />
        </div>
      </div>
      <div className="glass p-5 mt-4">
        <h3 className="text-sm font-semibold">Preferences</h3>
        <p className="text-inkDim text-[12.5px] mt-2">
          Notification, language, and dark-mode toggles hook into the same design tokens used across
          the app (see <code className="font-mono">src/styles/globals.css</code>) — wire them to a
          `preferences` field on the Business model when you're ready to persist them.
        </p>
      </div>
    </AppShell>
  );
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="mt-4">
      <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">{label}</label>
      <div className="px-3.5 py-3 rounded-xl bg-white/[.03] border border-white/10 text-sm">{value}</div>
    </div>
  );
}
