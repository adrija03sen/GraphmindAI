"""
GraphEngine: A thin, well-documented wrapper around NetworkX that implements
the memory graph used by GraphMind AI.

Design notes
------------
- Nodes are keyed by a stable string id: f"{type}:{normalized_name}"
  e.g. "Device:dell laptop". This gives natural de-duplication: mentioning
  "Dell laptop" twice reuses the same node instead of creating duplicates.
- Every node stores: id, type, name, created_at, last_mentioned, mention_count.
- Every edge stores: relation, created_at, confidence.
- The engine is persisted to a JSON file (node-link format) after every
  mutation so state survives restarts. A Neo4j adapter can later implement
  the same public interface (add_node/add_edge/...) as a drop-in swap -
  see graph/neo4j_adapter_stub.py.
"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Optional

import networkx as nx


def _normalize(name: str) -> str:
    return " ".join(name.strip().lower().split())


def make_node_id(node_type: str, name: str) -> str:
    return f"{node_type}:{_normalize(name)}"


class GraphEngine:
    def __init__(self, storage_path: str = "./data/graph.json"):
        self.storage_path = storage_path
        self.graph = nx.MultiDiGraph()
        self._edge_counter = 0
        os.makedirs(os.path.dirname(storage_path) or ".", exist_ok=True)
        self.load_graph()

    # ------------------------------------------------------------------ #
    # Core CRUD
    # ------------------------------------------------------------------ #
    def add_node(self, node_type: str, name: str, extra: Optional[dict] = None) -> str:
        node_id = make_node_id(node_type, name)
        now = time.time()
        if self.graph.has_node(node_id):
            data = self.graph.nodes[node_id]
            data["mention_count"] = data.get("mention_count", 1) + 1
            data["last_mentioned"] = now
        else:
            self.graph.add_node(
                node_id,
                type=node_type,
                name=name.strip(),
                created_at=now,
                last_mentioned=now,
                mention_count=1,
                **(extra or {}),
            )
        self.save_graph()
        return node_id

    def add_edge(self, source_id: str, target_id: str, relation: str, confidence: float = 0.8) -> int:
        if not self.graph.has_node(source_id) or not self.graph.has_node(target_id):
            raise ValueError("Both nodes must exist before creating an edge")
        edge_key = self._edge_counter
        self._edge_counter += 1
        self.graph.add_edge(
            source_id,
            target_id,
            key=edge_key,
            relation=relation,
            created_at=time.time(),
            confidence=confidence,
        )
        self.save_graph()
        return edge_key

    def remove_node(self, node_id: str) -> bool:
        if self.graph.has_node(node_id):
            self.graph.remove_node(node_id)
            self.save_graph()
            return True
        return False

    def remove_edge(self, source_id: str, target_id: str, key: int) -> bool:
        if self.graph.has_edge(source_id, target_id, key=key):
            self.graph.remove_edge(source_id, target_id, key=key)
            self.save_graph()
            return True
        return False

    # ------------------------------------------------------------------ #
    # Search & traversal
    # ------------------------------------------------------------------ #
    def search_node(self, query: str) -> list[dict]:
        q = _normalize(query)
        results = []
        for node_id, data in self.graph.nodes(data=True):
            if q in _normalize(data.get("name", "")) or q in node_id:
                results.append({"id": node_id, **data})
        return results

    def get_neighbors(self, node_id: str, direction: str = "both") -> list[dict]:
        neighbors = []
        if direction in ("out", "both") and self.graph.has_node(node_id):
            for _, target, data in self.graph.out_edges(node_id, data=True):
                neighbors.append({
                    "node": {"id": target, **self.graph.nodes[target]},
                    "relation": data["relation"],
                    "direction": "out",
                })
        if direction in ("in", "both") and self.graph.has_node(node_id):
            for source, _, data in self.graph.in_edges(node_id, data=True):
                neighbors.append({
                    "node": {"id": source, **self.graph.nodes[source]},
                    "relation": data["relation"],
                    "direction": "in",
                })
        return neighbors

    def find_path(self, source_id: str, target_id: str) -> Optional[list[str]]:
        try:
            return nx.shortest_path(self.graph.to_undirected(), source_id, target_id)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def subgraph(self, node_ids: list[str], hops: int = 1) -> "nx.MultiDiGraph":
        frontier = set(node_ids)
        visited = set(node_ids)
        undirected = self.graph.to_undirected(as_view=True)
        for _ in range(hops):
            next_frontier = set()
            for n in frontier:
                if undirected.has_node(n):
                    next_frontier |= set(undirected.neighbors(n))
            frontier = next_frontier - visited
            visited |= frontier
        return self.graph.subgraph(visited)

    def context_for_entities(self, entity_ids: list[str], hops: int = 1) -> str:
        """Builds a short natural-language context string by traversing the
        graph outward from the given entities. This is injected into the
        LLM prompt so answers are grounded in remembered facts."""
        if not entity_ids:
            return ""
        sub = self.subgraph(entity_ids, hops=hops)
        lines = []
        for source, target, data in sub.edges(data=True):
            s_name = self.graph.nodes[source].get("name", source)
            t_name = self.graph.nodes[target].get("name", target)
            lines.append(f"{s_name} --{data['relation']}--> {t_name}")
        return "\n".join(lines)

    # ------------------------------------------------------------------ #
    # Persistence
    # ------------------------------------------------------------------ #
    def save_graph(self) -> None:
        data = nx.node_link_data(self.graph)
        with open(self.storage_path, "w") as f:
            json.dump(data, f, default=str)

    def load_graph(self) -> None:
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path) as f:
                    data = json.load(f)
                self.graph = nx.node_link_graph(data, multigraph=True, directed=True)
                keys = [k for *_, k in self.graph.edges(keys=True)]
                self._edge_counter = (max(keys) + 1) if keys else 0
            except Exception:
                self.graph = nx.MultiDiGraph()

    # ------------------------------------------------------------------ #
    # Stats
    # ------------------------------------------------------------------ #
    def stats(self) -> dict[str, Any]:
        nodes = list(self.graph.nodes(data=True))
        edges = list(self.graph.edges(data=True))
        most_connected = None
        if nodes:
            most_connected_id = max(
                self.graph.nodes,
                key=lambda n: self.graph.in_degree(n) + self.graph.out_degree(n),
            )
            most_connected = {
                "id": most_connected_id,
                **self.graph.nodes[most_connected_id],
                "degree": self.graph.in_degree(most_connected_id) + self.graph.out_degree(most_connected_id),
            }
        relation_counts: dict[str, int] = {}
        for _, _, data in edges:
            relation_counts[data["relation"]] = relation_counts.get(data["relation"], 0) + 1
        recent = sorted(nodes, key=lambda n: n[1].get("created_at", 0), reverse=True)[:5]
        return {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "most_connected_node": most_connected,
            "recent_nodes": [{"id": n[0], **n[1]} for n in recent],
            "top_relationships": sorted(relation_counts.items(), key=lambda x: -x[1])[:10],
        }

    def to_frontend_json(self) -> dict:
        """React Flow friendly node/edge lists."""
        nodes = [
            {
                "id": node_id,
                "data": {"label": data.get("name", node_id), "type": data.get("type", "Unknown")},
                "type": "custom",
                **data,
            }
            for node_id, data in self.graph.nodes(data=True)
        ]
        edges = [
            {
                "id": f"e{source}-{target}-{key}",
                "source": source,
                "target": target,
                "label": data["relation"],
                "key": key,
            }
            for source, target, key, data in self.graph.edges(keys=True, data=True)
        ]
        return {"nodes": nodes, "edges": edges}
