"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import type { User } from "@supabase/supabase-js";
import { watchAuthState } from "@/lib/supabase";
import { api } from "@/lib/api";

export interface Business {
  id: string;
  name: string;
  gstin?: string;
  sector?: string;
  location?: string;
}

interface AuthContextValue {
  user: User | null;
  business: Business | null;
  loading: boolean;
  refreshBusiness: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue>({
  user: null, business: null, loading: true, refreshBusiness: async () => {},
});

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [business, setBusiness] = useState<Business | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  async function refreshBusiness() {
    try {
      const list = await api.get<Business[]>("/api/business");
      setBusiness(list[0] ?? null);
    } catch {
      setBusiness(null);
    }
  }

  useEffect(() => {
    const unsub = watchAuthState(async (u) => {
      setUser(u);
      if (u) {
        await refreshBusiness();
      } else {
        setBusiness(null);
        router.replace("/login");
      }
      setLoading(false);
    });
    return () => unsub();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <AuthContext.Provider value={{ user, business, loading, refreshBusiness }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
