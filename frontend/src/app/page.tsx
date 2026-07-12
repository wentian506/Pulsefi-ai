"use client";
import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

/** Splash screen — routes to /dashboard if already signed in, else /login. */
export default function SplashPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (loading) return;
    router.replace(user ? "/dashboard" : "/login");
  }, [loading, user, router]);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-4"
      style={{ background: "radial-gradient(ellipse 1000px 600px at 20% 0%, rgba(11,110,79,.4), transparent 60%), #070B0D" }}>
      <div className="w-14 h-14 rounded-2xl flex items-center justify-center animate-pulse"
        style={{ background: "linear-gradient(145deg,#1ABC9C,#0B6E4F)", boxShadow: "0 0 40px rgba(26,188,156,.4)" }}>
        <svg viewBox="0 0 24 24" width={28} height={28} fill="none">
          <path d="M2 12h5l2-7 4 14 2-7h7" stroke="#04120C" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      <h1 className="font-display text-2xl">PulseFi AI</h1>
      <p className="text-inkDim text-sm">Living Financial Identity Platform for MSMEs</p>
    </div>
  );
}
