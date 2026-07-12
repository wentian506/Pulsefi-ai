"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { registerWithEmail } from "@/lib/firebase";
import { api } from "@/lib/api";

export default function RegisterPage() {
  const [form, setForm] = useState({ email: "", password: "", businessName: "", gstin: "", sector: "", location: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const router = useRouter();

  function update<K extends keyof typeof form>(key: K, value: string) {
    setForm(f => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await registerWithEmail(form.email, form.password);
      // The freshly-signed-in Firebase user now has a valid ID token,
      // so we can immediately create their business profile in Postgres.
      await api.post("/api/business", {
        name: form.businessName, gstin: form.gstin || null,
        sector: form.sector || null, location: form.location || null,
      });
      router.replace("/dashboard");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Registration failed.");
    } finally { setBusy(false); }
  }

  return (
    <div className="min-h-screen flex items-center justify-center py-10"
      style={{ background: "radial-gradient(ellipse 1000px 600px at 20% 0%, rgba(11,110,79,.4), transparent 60%), #070B0D" }}>
      <form onSubmit={handleSubmit} className="glass w-[min(440px,92vw)] p-8">
        <h1 className="font-display text-xl mb-1">Create your PulseFi account</h1>
        <p className="text-inkDim text-[13px] mb-6">Takes under a minute — no paperwork.</p>

        {[
          ["Owner email", "email", "email"],
          ["Password", "password", "password"],
          ["Business name", "businessName", "text"],
          ["GSTIN (optional)", "gstin", "text"],
          ["Sector (optional)", "sector", "text"],
          ["Location (optional)", "location", "text"],
        ].map(([label, key, type]) => (
          <div key={key} className="mb-3.5">
            <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">{label}</label>
            <input
              type={type}
              required={!label.includes("optional")}
              value={form[key as keyof typeof form]}
              onChange={e => update(key as keyof typeof form, e.target.value)}
              className="w-full px-3.5 py-3 rounded-xl bg-white/[.03] border border-white/10 text-ink text-sm outline-none focus:border-secondary"
            />
          </div>
        ))}

        {error && <p className="text-danger text-xs mb-2">{error}</p>}

        <button type="submit" disabled={busy}
          className="w-full py-3.5 rounded-xl font-bold text-[14.5px] mt-2 text-[#04120C] disabled:opacity-50"
          style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>
          {busy ? "Creating account…" : "Create Account"}
        </button>
        <p className="text-inkDim text-xs mt-4 text-center">
          Already have an account? <a href="/login" className="text-secondary font-semibold">Sign in</a>
        </p>
      </form>
    </div>
  );
}
