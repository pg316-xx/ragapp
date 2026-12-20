"use client";
import { useState, useEffect } from "react";
import { apiRequest } from "@/lib/api";

export default he he he function hi hello  NotesPage() {
  const [files, setFiles] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchFiles = async () => {
      try {
        const data = await apiRequest("/notes/");
        setFiles(data.files || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchFiles();
  }, []);

  return (
    <div className="pt-32 px-6 max-w-6xl mx-auto">
      <div className="flex justify-between items-end mb-12">
        <div>
          <h1 className="text-4xl font-bold gradient-text">Knowledge Base</h1>
          <p className="opacity-50 mt-2">Manage all the data your AI can access.</p>
        </div>
        <div className="text-sm opacity-50">
          Total Documents: {files.length}
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3].map(i => (
            <div key={i} className="glass h-40 animate-pulse" />
          ))}
        </div>
      ) : files.length === 0 ? (
        <div className="glass p-20 text-center opacity-50">
          No documents found. Start by uploading one!
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {files.map((file, i) => (
            <div key={i} className="glass p-6 hover:border-indigo-500/30 transition-all group">
              <div className="w-12 h-12 bg-indigo-600/10 rounded-xl flex items-center justify-center mb-4 group-hover:bg-indigo-600/20 transition-colors">
                <svg className="w-6 h-6 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <h3 className="font-semibold text-white/90 truncate">{file}</h3>
              <p className="text-xs opacity-40 mt-1 uppercase tracking-wider">Processed & Ready</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
