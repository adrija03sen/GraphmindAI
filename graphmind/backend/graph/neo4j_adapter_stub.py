"""
Future-ready Neo4j adapter stub.

GraphEngine (NetworkX-based) and Neo4jGraphEngine (to be implemented) should
expose the same public interface: add_node, add_edge, remove_node,
remove_edge, search_node, get_neighbors, find_path, subgraph,
context_for_entities, stats, to_frontend_json.

Swapping backends is then just:
    from graph.neo4j_adapter_stub import Neo4jGraphEngine
    engine = Neo4jGraphEngine(uri=..., user=..., password=...)
instead of:
    from graph.graph_engine import GraphEngine
    engine = GraphEngine(storage_path=...)

Everywhere else in the codebase (memory_manager, routes) only depends on
the interface, not the implementation, so this swap requires no other
code changes.
"""


class Neo4jGraphEngine:
    def __init__(self, uri: str, user: str, password: str):
        raise NotImplementedError(
            "Neo4j adapter is a planned future integration. "
            "Install the `neo4j` driver and implement the methods listed "
            "above using Cypher MERGE/MATCH queries that mirror the "
            "NetworkX GraphEngine behavior."
        )
