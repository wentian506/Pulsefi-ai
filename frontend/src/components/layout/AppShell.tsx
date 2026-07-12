"use client";
import type { ReactNode } from "react";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";
import { useAuth } from "@/context/AuthContext";

export default function AppShell({ title, children }: { title: string; children: ReactNode }) {
  const { loading, user } = useAuth();

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-inkDim text-sm">Loading your financial identity…</div>;
  }
  if (!user) return null; // AuthContext redirects to /login

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 min-w-0">
        <Topbar title={title} />
        <div className="p-7 max-w-[1360px]">{children}</div>
      </main>
    </div>
  );
}
