"use client";
import { useState } from "react";
import AppShell from "@/components/layout/AppShell";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";

const DOC_TYPES = [
  ["gst_pdf", "GST PDF"], ["invoice_pdf", "Invoice PDF"], ["invoice_image", "Invoice Image"],
  ["upi_screenshot", "UPI Screenshot"], ["bank_statement", "Bank Statement"],
  ["aa_data", "Account Aggregator Data"], ["epfo_statement", "EPFO Statement"],
] as const;

export default function UploadPage() {
  const { business } = useAuth();
  const [docType, setDocType] = useState<string>("invoice_pdf");
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<"idle" | "processing" | "done" | "error">("idle");
  const [result, setResult] = useState<any>(null);

  async function handleUpload() {
    if (!business || !file) return;
    setStatus("processing");
    try {
      const doc = await api.uploadDocument(business.id, docType, file);
      setResult(doc);
      setStatus("done");
    } catch {
      setStatus("error");
    }
  }

  return (
    <AppShell title="Upload Documents">
      <div className="grid gap-4" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <div className="glass p-5">
          <h3 className="text-sm font-semibold mb-4">Upload a document</h3>
          <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">Document type</label>
          <select value={docType} onChange={e => setDocType(e.target.value)}
            className="w-full px-3.5 py-3 rounded-xl bg-white/[.03] border border-white/10 text-ink text-sm mb-4">
            {DOC_TYPES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>

          <label className="text-[11.5px] text-inkDim font-semibold block mb-1.5">File (PDF or image)</label>
          <input type="file" accept="application/pdf,image/*" onChange={e => setFile(e.target.files?.[0] ?? null)}
            className="w-full text-sm mb-5 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-secondary/20 file:text-secondary" />

          <button onClick={handleUpload} disabled={!file || status === "processing"}
            className="w-full py-3 rounded-xl font-bold text-[13.5px] text-[#04120C] disabled:opacity-50"
            style={{ background: "linear-gradient(120deg,#1ABC9C,#0B6E4F)" }}>
            {status === "processing" ? "Running OCR…" : "Upload & Extract"}
          </button>
          {status === "error" && <p className="text-danger text-xs mt-3">Upload failed — check the backend logs and that Tesseract is installed.</p>}
        </div>

        <div className="glass p-5">
          <h3 className="text-sm font-semibold mb-4">OCR Result</h3>
          {!result && <p className="text-inkDim text-sm">Extracted fields (GST number, invoice number, date, amount, vendor, customer, payment status, tax, total) will appear here as real JSON from the OCR pipeline.</p>}
          {result && (
            <pre className="text-xs font-mono bg-black/30 rounded-xl p-3.5 overflow-auto max-h-[420px]">
              {JSON.stringify(result.ocr_data, null, 2)}
            </pre>
          )}
        </div>
      </div>
    </AppShell>
  );
}
