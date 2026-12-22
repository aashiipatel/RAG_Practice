import { useEffect, useState } from "react";
import { api } from "../lib/api";

function Row({ label, value }) {
  return (
    <div className="flex items-center justify-between py-2.5 border-b border-border last:border-0">
      <span className="text-sm text-muted">{label}</span>
      <span className="text-sm">{value}</span>
    </div>
  );
}

export default function Settings() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.stats().then(setStats).catch(() => {});
  }, []);

  if (!stats) return <div className="p-6 text-sm text-muted">Loading…</div>;

  return (
    <div className="w-full h-full overflow-y-auto p-6 sm:p-8 lg:p-12">
      <h1 className="font-voice text-xl mb-1">Settings</h1>
      <p className="text-sm text-muted mb-6">
        These reflect the backend's current configuration. Changing the model or chunk size
        requires updating the backend's <code className="text-xs">.env</code> and restarting it —
        there's no live model swap, so this page is read-only rather than pretending otherwise.
      </p>

      <div className="bg-surface2 rounded p-4">
        <Row label="Embedding model" value={stats.embedding_model} />
        <Row label="LLM model" value={stats.llm_model} />
        <Row label="LLM configured" value={stats.llm_configured ? "Yes" : "No"} />
        <Row label="Vector store" value={stats.vector_store_status} />
        <Row label="Documents indexed" value={stats.document_count} />
        <Row label="Total chunks" value={stats.total_chunks} />
      </div>
    </div>
  );
}
