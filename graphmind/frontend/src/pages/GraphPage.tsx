import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowLeft, Download, RefreshCw } from "lucide-react";
import GraphView from "../components/GraphView";
import { api } from "../services/api";
import type { GraphData } from "../types";

export default function GraphPage() {
  const [graph, setGraph] = useState<GraphData>({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.getGraph();
      setGraph(data);
      setError(null);
    } catch {
      setError("Couldn't reach the backend to load the graph.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="h-screen flex flex-col">
      <header className="px-6 py-4 border-b border-surface-border flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link to="/" className="text-slate-400 hover:text-slate-200">
            <ArrowLeft size={18} />
          </Link>
          <h1 className="text-sm font-medium text-slate-300">Memory Graph</h1>
          <span className="text-xs text-slate-500">
            {graph.nodes.length} nodes · {graph.edges.length} edges
          </span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={load}
            className="flex items-center gap-1 text-xs px-3 py-1.5 rounded-lg border border-surface-border text-slate-300 hover:bg-surface-border/50"
          >
            <RefreshCw size={12} /> Refresh
          </button>
          <a
            href={api.exportGraphUrl()}
            className="flex items-center gap-1 text-xs px-3 py-1.5 rounded-lg border border-surface-border text-slate-300 hover:bg-surface-border/50"
          >
            <Download size={12} /> Export JSON
          </a>
        </div>
      </header>
      <div className="flex-1 relative">
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center text-slate-500 text-sm">
            Loading graph...
          </div>
        )}
        {error && (
          <div className="absolute inset-0 flex items-center justify-center text-red-400 text-sm">
            {error}
          </div>
        )}
        {!loading && !error && graph.nodes.length === 0 && (
          <div className="absolute inset-0 flex items-center justify-center text-slate-500 text-sm">
            No memory yet - chat with the assistant to build the graph.
          </div>
        )}
        {!loading && graph.nodes.length > 0 && <GraphView graph={graph} />}
      </div>
    </div>
  );
}
