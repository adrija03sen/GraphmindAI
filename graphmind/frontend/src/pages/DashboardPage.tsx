import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, MessagesSquare, Boxes, GitBranch, Target, CircleSlash } from "lucide-react";
import { api } from "../services/api";
import StatsCard from "../components/StatsCard";
import type { Analytics } from "../types";

export default function DashboardPage() {
  const [data, setData] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getAnalytics()
      .then(setData)
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="min-h-screen">
      <header className="px-6 py-4 border-b border-surface-border flex items-center gap-3">
        <Link to="/" className="text-slate-400 hover:text-slate-200">
          <ArrowLeft size={18} />
        </Link>
        <h1 className="text-sm font-medium text-slate-300">Dashboard</h1>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-6">
        {loading && (
          <div className="grid grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="h-20 rounded-xl skeleton" />
            ))}
          </div>
        )}

        {!loading && !data && (
          <p className="text-sm text-slate-500">Couldn't reach the backend for analytics.</p>
        )}

        {data && (
          <>
            <div className="grid grid-cols-3 gap-4">
              <StatsCard label="Total Conversations" value={data.total_conversations} icon={MessagesSquare} />
              <StatsCard label="Graph Nodes" value={data.graph_nodes} icon={Boxes} accent="text-emerald-400" />
              <StatsCard label="Graph Edges" value={data.graph_edges} icon={GitBranch} accent="text-sky-400" />
              <StatsCard label="Memory Hits" value={data.memory_hits} icon={Target} accent="text-amber-400" />
              <StatsCard label="Memory Misses" value={data.memory_misses} icon={CircleSlash} accent="text-red-400" />
              <StatsCard label="Total Messages" value={data.total_messages} icon={MessagesSquare} accent="text-purple-400" />
            </div>

            <div>
              <h2 className="text-sm font-medium text-slate-300 mb-3">Top Relationships</h2>
              {data.top_relationships.length === 0 ? (
                <p className="text-sm text-slate-500">No relationships recorded yet.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {data.top_relationships.map(([rel, count]) => (
                    <span key={rel} className="text-xs px-3 py-1 rounded-full bg-surface-border text-slate-300">
                      {rel} · {count}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
