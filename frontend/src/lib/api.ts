"use client";

import { supabase } from "./supabase";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function authHeader(): Promise<Record<string, string>> {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  if (!token) return {};
  return { Authorization: `Bearer ${token}` };
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = {
    "Content-Type": "application/json",
    ...(await authHeader()),
    ...(options.headers || {}),
  };
  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  const contentType = res.headers.get("content-type") || "";
  return (contentType.includes("application/json") ? res.json() : res.blob()) as Promise<T>;
}

export const api = {
  get: <T,>(path: string) => request<T>(path, { method: "GET" }),
  post: <T,>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined }),

  // File upload uses FormData, so it skips the JSON content-type header.
  uploadDocument: async (businessId: string, docType: string, file: File) => {
    const form = new FormData();
    form.append("doc_type", docType);
    form.append("file", file);
    const headers = await authHeader();
    const res = await fetch(`${API_URL}/api/documents/${businessId}`, {
      method: "POST", body: form, headers,
    });
    if (!res.ok) throw new Error(`Upload failed: ${await res.text()}`);
    return res.json();
  },

  downloadReportUrl: async (businessId: string) => {
    const headers = await authHeader();
    const res = await fetch(`${API_URL}/api/reports/${businessId}/pdf`, { headers });
    if (!res.ok) throw new Error("Report generation failed");
    const blob = await res.blob();
    return URL.createObjectURL(blob);
  },
};

export { API_URL };
