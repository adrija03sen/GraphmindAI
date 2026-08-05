import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Search, Trash2, Boxes, GitBranch, Star } from "lucide-react";
import { api } from "../services/api";
import StatsCard from "../components/StatsCard";
import type { MemoryStats } from "../types";

export default function MemoryPage() {
  const [stats, setStats] = useState<MemoryStats | null>(null);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.getMemoryStats();
      setStats(data);
    } catch {
      // ignore - shown via empty state
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return setResults([]);
    const res = await api.searchMemory(query);
    setResults(res);
  };

  const handleDelete = async (nodeId: string) => {
    await api.deleteNode(nodeId);
    setResults((prev) => prev.filter((r) => r.id !== nodeId));
    load();
  };

  return (
    <div className="min-h-screen">
      <header className="px-6 py-4 border-b border-surface-border flex items-center gap-3">
        <Link to="/" className="text-slate-400 hover:text-slate-200">
          <ArrowLeft size={18} />
        </Link>
        <h1 className="text-sm font-medium text-slate-300">Memory</h1>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-6">
        {loading ? (
          <div className="grid grid-cols-3 gap-4">
            {[0, 1, 2].map((i) => (
              <div key={i} className="h-20 rounded-xl skeleton" />
            ))}
          </div>
        ) : stats ? (
          <div className="grid grid-cols-3 gap-4">
            <StatsCard label="Total Nodes" value={stats.total_nodes} icon={Boxes} />
            <StatsCard label="Total Edges" value={stats.total_edges} icon={GitBranch} accent="text-emerald-400" />
            <StatsCard
              label="Most Connected"
              value={stats.most_connected_node?.name ?? "-"}
              icon={Star}
              accent="text-amber-400"
            />
          </div>
        ) : (
          <p className="text-sm text-slate-500">Couldn't reach the backend.</p>
        )}

        <form onSubmit={handleSearch} className="flex items-center gap-2 bg-surface-raised border border-surface-border rounded-lg px-3 py-2">
          <Search size={14} className="text-slate-500" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search nodes by name..."
            className="flex-1 bg-transparent outline-none text-sm placeholder:text-slate-500"
          />
          <button type="submit" className="text-xs px-3 py-1 rounded-md bg-indigo-600 hover:bg-indigo-500">
            Search
          </button>
        </form>

        {results.length > 0 && (
          <div className="space-y-2">
            {results.map((r) => (
              <div
                key={r.id}
                className="flex items-center justify-between bg-surface-raised border border-surface-border rounded-lg px-4 py-3"
              >
                <div>
                  <p className="text-sm text-slate-200">{r.name}</p>
                  <p className="text-xs text-slate-500">{r.type} · mentioned {r.mention_count}x</p>
                </div>
                <button
                  onClick={() => handleDelete(r.id)}
                  className="text-slate-500 hover:text-red-400 transition-colors"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))}
          </div>
        )}

        {stats && (
          <div>
            <h2 className="text-sm font-medium text-slate-300 mb-3">Recently Added Nodes</h2>
            <div className="space-y-2">
              {stats.recent_nodes.length === 0 && (
                <p className="text-sm text-slate-500">Nothing remembered yet.</p>
              )}
              {stats.recent_nodes.map((n) => (
                <div
                  key={n.id}
                  className="flex items-center justify-between bg-surface-raised border border-surface-border rounded-lg px-4 py-3"
                >
                  <div>
                    <p className="text-sm text-slate-200">{n.name}</p>
                    <p className="text-xs text-slate-500">{n.type}</p>
                  </div>
                  <button
                    onClick={() => handleDelete(n.id)}
                    className="text-slate-500 hover:text-red-400 transition-colors"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {stats && stats.top_relationships.length > 0 && (
          <div>
            <h2 className="text-sm font-medium text-slate-300 mb-3">Top Relationships</h2>
            <div className="flex flex-wrap gap-2">
              {stats.top_relationships.map(([rel, count]) => (
                <span
                  key={rel}
                  className="text-xs px-3 py-1 rounded-full bg-surface-border text-slate-300"
                >
                  {rel} · {count}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
