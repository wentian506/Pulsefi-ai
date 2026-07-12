"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { loginWithGoogle, loginWithEmail } from "@/lib/supabase";

export default function LoginPage() {
  const [email, setEmail] = useState("owner@sharmatextiles.in");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const router = useRouter();

  async function handleGoogle() {
    setBusy(true); setError("");
    try {
      await loginWithGoogle();
      router.replace("/dashboard");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Google sign-in failed.");
    } finally { setBusy(false); }
  }

  async function handleEmail(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await loginWithEmail(email, password);
      router.replace("/dashboard");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Sign-in failed. Check your credentials.");
    } finally { setBusy(false); }
  }

  return (
    <div className="min-h-screen flex items-center justify-center"
      style={{ background: "radial-gradient(ellipse 1000px 600px at 20% 0%, rgba(11,110,79,.4), transparent 60%), radial-gradient(ellipse 800px 600px at 100% 100%, rgba(26,188,156,.16), transparent 55%), #070B0D" }}>
      <div className="glass w-[min(400px,90vw)] p-9 text-center">
        <div className="w-14 h-14 mx-auto mb-4 rounded-2xl flex items-center justify-center"
          style={{ background: "linear-gradient(145deg,#1ABC9C,#0B6E4F)", boxShadow: "0 0 40px rgba(26,188,156,.4)" }}>
          <svg viewBox="0 0 24 24" width={28} height={28} fill="none">
            <path d="M2 12h5l2-7 4 14 2-7h7" stroke="#04120C" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <h1 className="font-display text-2xl mb-1">PulseFi AI</h1>
        <p className="text-inkDim text-[13.5px] mb-7">Living Financial Identity Platform for MSMEs</p>

        <button onClick={handleGoogle} disabled={busy}
          className="w-full py-3 rounded-xl border border-white/10 flex gap-2.5 items-center justify-center font-semibold text-[13.5px] mb-2.5 hover:bg-white/5 transition-colors disabled:opacity-50">
          Continue with Google
        </button>

        <div className="flex items-center gap-2.5 my-4 text-[11.5px] text-[#54635F]">
          <div className="flex-1 h-px bg-white/10" />or<div className="flex-1 h-px bg-white/10" />
        </div>

        <form onSubmit={handleEmail} className="text-left">
          <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">Email</label>
          <input value={email} onChange={e => setEmail(e.target.value)} type="email"
            className="w-full px-3.5 py-3 rounded-xl bg-white/[.03] border border-white/10 text-ink text-sm outline-none focus:border-secondary mb-3.5" />

          <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">Password</label>
          <input value={password} onChange={e => setPassword(e.target.value)} type="password"
            className="w-full px-3.5 py-3 rounded-xl bg-white/[.03] border border-white/10 text-ink text-sm outline-none focus:border-secondary" />

          {error && <p className="text-danger text-xs mt-3">{error}</p>}

          <button type="submit" disabled={busy}
            className="w-full py-3.5 rounded-xl font-bold text-[14.5px] mt-3 text-[#04120C] disabled:opacity-50"
            style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>
            Sign in to Dashboard
          </button>
        </form>

        <p className="text-inkDim text-xs mt-4">
          New here? <a href="/register" className="text-secondary font-semibold">Register</a>
        </p>
      </div>
    </div>
  );
}
