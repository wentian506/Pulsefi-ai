"use client";
import { useAuth } from "@/context/AuthContext";
import { logout } from "@/lib/firebase";
import { useRouter } from "next/navigation";

export default function Topbar({ title }: { title: string }) {
  const { business } = useAuth();
  const router = useRouter();
  return (
    <div className="h-[66px] flex items-center justify-between px-7 border-b border-white/10 sticky top-0 z-10 backdrop-blur-md bg-bg/75">
      <div>
        <b className="font-display text-[15.5px]">{title}</b>
        <div className="text-[11.5px] text-inkDim">
          {business ? `${business.name}${business.gstin ? " · " + business.gstin : ""}` : "No business linked yet"}
        </div>
      </div>
      <div className="flex items-center gap-3.5">
        <button
          onClick={async () => { await logout(); router.replace("/login"); }}
          className="text-[12.5px] px-3.5 py-2 rounded-lg border border-white/10 hover:bg-white/5 transition-colors"
        >
          Sign out
        </button>
      </div>
    </div>
  );
}
