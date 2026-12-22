import { useEffect, useState } from "react";
import { Database, Layers, Cpu, Brain, Activity } from "lucide-react";
import { api } from "../lib/api";

function StatCard({ icon: Icon, label, value }) {
  return (
    <div className="bg-surface2 rounded p-4 flex flex-col gap-2">
      <div className="flex items-center gap-2 text-muted text-xs">
        <Icon size={14} strokeWidth={1.75} />
        <span>{label}</span>
      </div>
      <span className="text-2xl font-medium">{value}</span>
    </div>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [s, h] = await Promise.all([api.stats(), api.health()]);
        if (!cancelled) {
          setStats(s);
          setHealth(h);
        }
      } catch (e) {
        if (!cancelled) setError(e.message);
      }
    }
    load();
    const interval = setInterval(load, 10000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  if (error) {
    return (
      <div className="p-6 text-danger text-sm">
        Couldn't reach the backend: {error}. Is it running at the configured API URL?
      </div>
    );
  }

  if (!stats || !health) {
    return <div className="p-6 text-muted text-sm">Loading dashboard…</div>;
  }

  return (
    <div className="w-full h-full overflow-y-auto p-6 sm:p-8 lg:p-12">
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-voice text-xl">Dashboard</h1>
        <span className="flex items-center gap-1.5 text-xs text-success">
          <Activity size={14} />
          {health.status === "ok" ? "System online" : "Degraded"}
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5 mb-8">
        <StatCard icon={Database} label="Documents" value={stats.document_count} />
        <StatCard icon={Layers} label="Chunks indexed" value={stats.total_chunks} />
        <StatCard
          icon={Brain}
          label="LLM"
          value={stats.llm_configured ? stats.llm_model : "not configured"}
        />
        <StatCard icon={Cpu} label="Embedding model" value={stats.embedding_model} />
      </div>

      <div className="bg-surface2 rounded p-4 text-sm space-y-2">
        <p className="flex justify-between">
          <span className="text-muted">Vector store</span>
          <span>{stats.vector_store_status}</span>
        </p>
        <p className="flex justify-between">
          <span className="text-muted">Indexed vectors</span>
          <span>{health.indexed_vectors}</span>
        </p>
      </div>
    </div>
  );
}
