"use client";
import { useState } from "react";
import { apiUpload } from "@/lib/api";
import { useRouter } from "next/navigation";

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const router = useRouter();

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    setStatus("Uploading and analyzing your document...");

    try {
      await apiUpload(file);
      setStatus("Success! Knowledge ingested.");
      setTimeout(() => router.push("/chat"), 2000);
    } catch (err: any) {
      setStatus(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-height-screen pt-24 px-4">
      <div className="glass w-full max-w-xl p-10 text-center">
        <div className="w-20 h-20 bg-indigo-600/20 rounded-full flex items-center justify-center mx-auto mb-6">
          <svg className="w-10 h-10 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>
        </div>
        
        <h1 className="text-3xl font-bold mb-2 gradient-text">Feed the Brain</h1>
        <p className="text-white/50 mb-8">Upload PDFs, TXT, or DOCX files to expand your AI's context.</p>

        <form onSubmit={handleUpload} className="space-y-6">
          <label className="block w-full cursor-pointer">
            <div className="border-2 border-dashed border-white/10 hover:border-indigo-500/50 rounded-2xl p-12 transition-all bg-white/5">
              {file ? (
                <span className="text-indigo-400 font-medium">{file.name}</span>
              ) : (
                <span className="opacity-50">Click to select or drag and drop</span>
              )}
            </div>
            <input 
              type="file" 
              className="hidden" 
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              accept=".pdf,.txt,.docx"
            />
          </label>

          <button 
            type="submit" 
            className="btn-primary w-full py-4" 
            disabled={!file || loading}
          >
            {loading ? "Processing..." : "Ingest Document"}
          </button>
        </form>

        {status && (
          <p className={`mt-6 text-sm ${status.includes("Error") ? "text-red-400" : "text-indigo-400"}`}>
            {status}
          </p>
        )}
      </div>
    </div>
  );
}
