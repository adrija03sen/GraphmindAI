"""
MemoryManager glues the entity extractor to the GraphEngine and provides
the retrieval context used before every LLM call.

Flow per user message:
  1. Ensure a `User` node exists.
  2. Extract (entity_type, name, relation) triples from the message.
  3. For each triple: add_node(entity) + add_edge(User -> entity, relation).
  4. Add any direct entity-to-entity links found (e.g. Device HAS_ISSUE Issue).
  5. Return the list of touched node ids + a graph-context string for the
     prompt.
"""

from graph.graph_engine import GraphEngine, make_node_id
from memory.entity_extractor import extract_entities

USER_NODE_NAME = "User"


class MemoryManager:
    def __init__(self, graph_engine: GraphEngine):
        self.graph = graph_engine

    def process_message(self, message: str, use_llm: bool = False, llm_service=None) -> dict:
        user_id = self.graph.add_node("User", USER_NODE_NAME)

        triples, links = extract_entities(message, use_llm=use_llm, llm_service=llm_service)

        touched_ids = [user_id]
        created = []
        for triple in triples:
            entity_id = self.graph.add_node(triple["entity_type"], triple["name"])
            self.graph.add_edge(user_id, entity_id, triple["relation"])
            touched_ids.append(entity_id)
            created.append({**triple, "node_id": entity_id})

        for link in links:
            src_id = make_node_id(link["source_type"], link["source_name"])
            tgt_id = make_node_id(link["target_type"], link["target_name"])
            if self.graph.graph.has_node(src_id) and self.graph.graph.has_node(tgt_id):
                self.graph.add_edge(src_id, tgt_id, link["relation"])

        context = self.graph.context_for_entities(touched_ids, hops=1)
        return {
            "touched_node_ids": touched_ids,
            "created_entities": created,
            "context": context,
            "memory_hit": bool(context),
        }

    def retrieve_context_for_query(self, query: str) -> dict:
        """Used for a plain question (no new entities) - search the graph
        for anything relevant to the query text and traverse outward."""
        matches = self.graph.search_node(query)
        user_id = make_node_id("User", USER_NODE_NAME)
        seed_ids = [m["id"] for m in matches] or [user_id]
        context = self.graph.context_for_entities(seed_ids, hops=2)
        return {"matched_nodes": matches, "context": context, "memory_hit": bool(context)}
