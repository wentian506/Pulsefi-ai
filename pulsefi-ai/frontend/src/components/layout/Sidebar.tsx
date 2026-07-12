"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV: { section: string; items: { href: string; label: string }[] }[] = [
  { section: "Overview", items: [{ href: "/dashboard", label: "Dashboard" }] },
  { section: "Financial Identity", items: [
    { href: "/identity", label: "Living Identity" },
    { href: "/momentum", label: "Momentum" },
    { href: "/dna", label: "Financial DNA" },
    { href: "/radar", label: "Health Radar" },
  ]},
  { section: "Risk & Lending", items: [
    { href: "/loan", label: "Loan Readiness" },
    { href: "/simulator", label: "What-If Simulator" },
    { href: "/fraud", label: "Fraud Detection" },
    { href: "/cashflow", label: "Cash Flow River" },
  ]},
  { section: "Action", items: [
    { href: "/coach", label: "AI Coach" },
    { href: "/upload", label: "Upload Documents" },
    { href: "/reports", label: "Reports" },
    { href: "/settings", label: "Settings" },
  ]},
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="w-[230px] shrink-0 p-3.5 flex flex-col gap-1 border-r border-white/10 sticky top-0 h-screen overflow-y-auto">
      <div className="flex items-center gap-2.5 px-2.5 pb-5 pt-1.5">
        <div className="w-8 h-8 rounded-[9px] flex items-center justify-center shrink-0"
          style={{ background: "linear-gradient(145deg,#1ABC9C,#0B6E4F)" }}>
          <svg viewBox="0 0 24 24" width={17} height={17} fill="none">
            <path d="M2 12h5l2-7 4 14 2-7h7" stroke="#04120C" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <div>
          <b className="font-display text-[15.5px] block leading-tight">PulseFi AI</b>
          <span className="text-[9.5px] text-inkDim tracking-wider">MSME INTELLIGENCE</span>
        </div>
      </div>
      {NAV.map(group => (
        <div key={group.section}>
          <div className="text-[10px] uppercase tracking-wider text-[#54635F] font-bold px-3 pt-4 pb-1.5">{group.section}</div>
          {group.items.map(item => {
            const active = pathname === item.href;
            return (
              <Link key={item.href} href={item.href}
                className={`flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-[13.5px] font-medium transition-colors ${
                  active ? "bg-secondary/10 text-secondary" : "text-inkDim hover:bg-white/5 hover:text-ink"
                }`}>
                {item.label}
              </Link>
            );
          })}
        </div>
      ))}
    </aside>
  );
}
