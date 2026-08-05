import { useCallback, useEffect, useMemo, useState } from "react";
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  type Edge,
  type Node,
  useEdgesState,
  useNodesState,
} from "reactflow";
import "reactflow/dist/style.css";
import { Search } from "lucide-react";
import type { GraphData } from "../types";

const TYPE_COLORS: Record<string, string> = {
  User: "#6366f1",
  Device: "#22c55e",
  Issue: "#ef4444",
  Technology: "#0ea5e9",
  Project: "#f59e0b",
  Skill: "#a855f7",
  Company: "#14b8a6",
  Location: "#eab308",
  Subscription: "#ec4899",
  Order: "#84cc16",
  Preference: "#f97316",
  Language: "#38bdf8",
  Person: "#c084fc",
  Product: "#34d399",
  Date: "#94a3b8",
};

function layout(nodes: any[]): Node[] {
  // Simple radial layout grouped by type ring - no external layout lib needed
  const byType: Record<string, any[]> = {};
  nodes.forEach((n) => {
    byType[n.type] = byType[n.type] || [];
    byType[n.type].push(n);
  });
  const types = Object.keys(byType);
  const positioned: Node[] = [];
  types.forEach((type, ringIdx) => {
    const items = byType[type];
    const radius = 150 + ringIdx * 180;
    items.forEach((n, i) => {
      const angle = (2 * Math.PI * i) / Math.max(items.length, 1);
      positioned.push({
        id: n.id,
        position: {
          x: 500 + radius * Math.cos(angle),
          y: 400 + radius * Math.sin(angle),
        },
        data: { label: n.data.label, type: n.type },
        style: {
          background: TYPE_COLORS[n.type] || "#64748b",
          color: "white",
          border: "none",
          borderRadius: 10,
          padding: "8px 12px",
          fontSize: 12,
          fontWeight: 500,
        },
      });
    });
  });
  return positioned;
}

export default function GraphView({ graph }: { graph: GraphData }) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState<string | null>(null);

  useEffect(() => {
    setNodes(layout(graph.nodes));
    setEdges(
      graph.edges.map(
        (e): Edge => ({
          id: e.id,
          source: e.source,
          target: e.target,
          label: e.label,
          animated: false,
          style: { stroke: "#3f4658" },
          labelStyle: { fill: "#94a3b8", fontSize: 10 },
        })
      )
    );
  }, [graph, setNodes, setEdges]);

  const matchedIds = useMemo(() => {
    if (!query.trim()) return new Set<string>();
    const q = query.toLowerCase();
    return new Set(
      graph.nodes.filter((n) => n.name.toLowerCase().includes(q)).map((n) => n.id)
    );
  }, [query, graph.nodes]);

  const highlightSet = useMemo(() => {
    if (selected) {
      const connected = new Set<string>([selected]);
      graph.edges.forEach((e) => {
        if (e.source === selected) connected.add(e.target);
        if (e.target === selected) connected.add(e.source);
      });
      return connected;
    }
    return matchedIds;
  }, [selected, matchedIds, graph.edges]);

  const styledNodes = useMemo(
    () =>
      nodes.map((n) => ({
        ...n,
        style: {
          ...n.style,
          opacity: highlightSet.size === 0 || highlightSet.has(n.id) ? 1 : 0.25,
          boxShadow: selected === n.id ? "0 0 0 2px white" : undefined,
        },
      })),
    [nodes, highlightSet, selected]
  );

  const onNodeClick = useCallback((_: any, node: Node) => {
    setSelected((prev) => (prev === node.id ? null : node.id));
  }, []);

  return (
    <div className="w-full h-full relative">
      <div className="absolute z-10 top-3 left-3 flex items-center gap-2 bg-surface-raised border border-surface-border rounded-lg px-3 py-2">
        <Search size={14} className="text-slate-500" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search node..."
          className="bg-transparent outline-none text-sm placeholder:text-slate-500 w-40"
        />
      </div>
      <ReactFlow
        nodes={styledNodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        fitView
      >
        <Background color="#1f2430" gap={20} />
        <Controls />
        <MiniMap
          nodeColor={(n) => (n.style?.background as string) || "#64748b"}
          maskColor="rgba(15,17,21,0.8)"
          style={{ background: "#161923" }}
        />
      </ReactFlow>
    </div>
  );
}
